"""Shading by sun, heat and glare, and the slats. Part of CoverController."""

from __future__ import annotations

from collections import ChainMap
from collections.abc import Mapping
from datetime import datetime, timedelta
from functools import partial
import time as monotonic_time
from typing import TYPE_CHECKING, Any

from homeassistant.components.cover import (
    ATTR_CURRENT_TILT_POSITION,
    ATTR_TILT_POSITION,
    CoverEntityFeature,
)
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_SUPPORTED_FEATURES,
    SERVICE_SET_COVER_TILT_POSITION,
    STATE_ON,
)
from homeassistant.core import Context, Event, callback
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from ..const import DOMAIN, SWITCH_HOLIDAY, SWITCH_SHADING, SWITCH_SIMULATION
from ..engine.arbiter import (
    REASON_SHADING,
    TRIGGER_RESUME,
    TRIGGER_SHADING,
    TRIGGER_SHADING_END,
    TRIGGER_SOLAR_GAIN,
    TRIGGER_SOLAR_GAIN_END,
)
from ..engine.daynight import effective_down
from ..engine.horizon import hidden as horizon_hidden, safe_parse
from ..engine.hotday import is_hot, sun_on_window
from ..engine.period import in_quiet
from ..engine.residents import presence_allows
from ..engine.settings import (
    PRESENCE_OFF,
    RES_ABSENT,
    RES_GONE,
    RESET_NEXT_SCHEDULE,
    SEC_TILT,
    STRATEGY_SMART,
    TYPE_BLIND,
)
from ..engine.shading import (
    OUT as SHADING_OUT,
    OUT_RESERVED as SHADING_OUT_RESERVED,
    SHADED,
    Configured,
    Inputs,
    average,
    brightness_limits as limits_now,
    combine as shading_combine,
    conditions as shading_conditions,
    depth_position,
    heat_active,
    in_azimuth,
    in_time_window,
    season_factor,
    smart_heat,
    step as shading_step,
    sun_left,
)
from ..engine.tilt import shading_tilt, tilt_for, window_azimuth
from .common import _LOGGER, _SHADING_REASONS, _UNUSABLE, DEPTH_HOLD, _iso, _parse, entity_clock

if TYPE_CHECKING:
    pass


class ShadingMixin:
    """Shading by sun, heat and glare, and the slats."""

    # --- shading ----------------------------------------------------------------

    def quiet_now(self, now: datetime | None = None) -> bool:
        """Quiet hours: no automatic drives except protection."""
        now = now or dt_util.now(self.tz)
        start = entity_clock(self.hass, self.cfg["quiet_start_entity"], self.tz)
        end = entity_clock(self.hass, self.cfg["quiet_end_entity"], self.tz)
        return in_quiet(
            start or self.cfg["quiet_start"],
            end or self.cfg["quiet_end"],
            now.astimezone(self.tz).time().replace(tzinfo=None),
        )

    @callback
    def _check_quiet(self, now: datetime) -> None:
        """At the end of the quiet hours the cover goes to its target."""
        quiet = self.quiet_now(now)
        if self._quiet is None:
            self._quiet = quiet
            return
        if quiet != self._quiet:
            self._quiet = quiet
            self.notify()
            if not quiet:
                self.evaluate(TRIGGER_RESUME)

    @property
    def simulation(self) -> bool:
        """Simulation: everything is decided and logged, nothing is driven."""
        return self.manager.switches[SWITCH_SIMULATION] or self.switches[SWITCH_SIMULATION]

    def _sun_ahead(self, now: datetime) -> bool:
        """The sun will still shine on the window today (until the evening drive)."""
        cfg = self.cfg
        local = now.astimezone(self.tz)
        key = (
            local.replace(minute=local.minute // 10 * 10, second=0, microsecond=0),
            cfg["shading_azimuth_start"],
            cfg["shading_azimuth_end"],
            cfg["shading_elevation_min"],
            cfg["shading_elevation_max"],
            cfg["horizon"],
        )
        if self._sun_cache is not None and self._sun_cache[0] == key:
            return self._sun_cache[1]
        day = local.date()
        end = effective_down(self.schedule_for(day), self.marks_for(day))
        value = sun_on_window(cfg, self.manager.sun, local, end, self.horizon_points)
        self._sun_cache = (key, value)
        return value

    def hot_day(self, now: datetime | None = None) -> bool:
        """Hot day: shading position instead of open until the sun has passed the window.

        Only by day (no closing at night, the flat may cool down), only while
        the sun will still shine on the window today, and not again after the
        normal shading of today has ended.
        """
        cfg = self.cfg
        if not cfg["hot_day"] or not self.manager.switches[SWITCH_SHADING]:
            return False
        now = now or dt_util.now(self.tz)
        if self.state.get("hot_day_done") == now.astimezone(self.tz).date().isoformat():
            return False
        if not self.is_day(now):
            return False
        if not is_hot(cfg, *self.manager.forecast_today(cfg)):
            return False
        return self._sun_ahead(now)

    @property
    def shading_state(self) -> str:
        """State of the shading state machine."""
        return (self.state.get("shading") or {}).get("state", SHADING_OUT)

    def heat_latched(self, now: datetime | None = None) -> bool:
        """Heat protection started today (kept until the evening)."""
        now = now or dt_util.utcnow()
        return self.state.get("heat") == now.astimezone(self.tz).date().isoformat()

    def shaded(self, now: datetime | None = None) -> tuple[bool, bool]:
        """(shaded by the sun conditions, heat protection) for the arbiter."""
        return self.shading_state in SHADED, self.heat_latched(now)

    def _is_on(self, entity_id: str | None) -> bool | None:
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in _UNUSABLE:
            return None
        return state.state == STATE_ON

    def smart_heat(self, now: datetime, inputs: Inputs, active: bool) -> bool | None:
        """Smart shading: warm enough to shade (None: not smart or no temperature)."""
        if self.cfg["shading_strategy"] != STRATEGY_SMART:
            return None
        high, low = self.manager.forecast_range(self.cfg)
        return smart_heat(self.cfg, inputs.temp_out, high, low, active)

    def shading_inputs(self, now: datetime, *, sample: bool = False) -> tuple[Inputs, Configured]:
        """Measured values of the shading conditions."""
        cfg = self.cfg
        bright_entity = cfg["shading_brightness_sensor"] or cfg["brightness_sensor"]
        brightness = self.brightness(bright_entity)
        if brightness is not None:
            if sample:
                self._brightness.append((now, brightness))
            if self._brightness:
                brightness = average(list(self._brightness), now, cfg["shading_brightness_average"])
        weather_entity = cfg["weather_entity"]
        forecast = None
        if cfg["forecast_sensor"]:
            forecast = self._number(cfg["forecast_sensor"])
        elif weather_entity and cfg["shading_forecast_min"] is not None:
            forecast = self.manager.forecast(weather_entity)
        weather = None
        if weather_entity:
            state = self.hass.states.get(weather_entity)
            if state is not None and state.state not in _UNUSABLE:
                weather = state.state
        azimuth = self.manager.sun.azimuth(now)
        elevation = self.manager.sun.elevation(now)
        inputs = Inputs(
            azimuth=azimuth,
            elevation=elevation,
            brightness=brightness,
            temp_out=self._number(cfg["outdoor_temperature_sensor"]),
            temp_in=self._number(cfg["indoor_temperature_sensor"]),
            forecast=forecast,
            weather=weather,
            sensor=self._is_on(cfg["shading_sensor"]),
            hidden=horizon_hidden(self.horizon_points, azimuth, elevation),
        )
        configured = Configured(
            brightness=bool(bright_entity),
            temp_out=bool(cfg["outdoor_temperature_sensor"]),
            temp_in=bool(cfg["indoor_temperature_sensor"]),
            forecast=bool(cfg["forecast_sensor"] or weather_entity),
            weather=bool(weather_entity),
            sensor=bool(cfg["shading_sensor"]),
        )
        return inputs, configured

    @property
    def horizon_points(self) -> list[tuple[float, float]]:
        """Points of the horizon of the window."""
        return safe_parse(self.cfg["horizon"])

    def away(self, now: datetime | None = None) -> bool:
        """Nobody at home (absent or gone) or holiday."""
        if self.manager.switches[SWITCH_HOLIDAY]:
            return True
        return self.house_status(now) in (RES_ABSENT, RES_GONE)

    def shading_cfg(self, now: datetime) -> Mapping[str, Any]:
        """Settings for the shading: heat limits lower while nobody is at home,
        brightness thresholds by the season and the low sun."""
        changed = self.brightness_limits(now)
        offset = self.cfg["away_heat_offset"]
        if offset and self.away(now):
            changed.update(
                {
                    key: self.cfg[key] - offset
                    for key in (
                        "shading_temp_out_min",
                        "shading_temp_in_min",
                        "heat_protection_temp",
                    )
                    if self.cfg[key] is not None
                }
            )
        if not changed:
            return self.cfg
        return ChainMap(changed, dict(self.cfg))

    def brightness_limits(self, now: datetime) -> dict[str, float]:
        """Brightness thresholds of the moment that differ from the settings."""
        cfg = self.cfg
        if not cfg["shading_brightness_adaptive"] and not cfg["shading_low_sun_elevation"]:
            return {}
        elevation = self.manager.sun.elevation(now)
        adaptive = None
        if cfg["shading_brightness_adaptive"]:
            adaptive = (
                season_factor(now.astimezone(self.tz).date(), self.hass.config.latitude < 0),
                self.manager.day_progress(now),
            )
        out: dict[str, float] = {}
        for prefix, use_adaptive in (("shading", adaptive), ("glare", None)):
            start_key, end_key = f"{prefix}_brightness_start", f"{prefix}_brightness_end"
            start, end = limits_now(
                cfg, cfg[start_key], cfg[end_key], elevation, adaptive=use_adaptive
            )
            if start != cfg[start_key] or end != cfg[end_key]:
                out[start_key], out[end_key] = round(start), round(end)
        return out

    @property
    def glare_state(self) -> str:
        """State of the glare protection (same states as the shading)."""
        return (self.state.get("glare") or {}).get("state", SHADING_OUT)

    @property
    def glare_active(self) -> bool:
        """Glare protection holds the cover at the glare position."""
        return self.glare_state in SHADED

    def _sun_on_window(self, inputs: Inputs) -> bool:
        return self._sun_off_window(inputs) is None

    def _sun_off_window(self, inputs: Inputs) -> str | None:
        """Why the sun is not on the window (None: it is)."""
        cfg = self.cfg
        if inputs.azimuth is None or inputs.elevation is None:
            return "unknown"
        if not in_azimuth(inputs.azimuth, cfg["shading_azimuth_start"], cfg["shading_azimuth_end"]):
            return "direction"
        if inputs.elevation < cfg["shading_elevation_min"]:
            return "low"
        if inputs.elevation > cfg["shading_elevation_max"]:
            return "high"
        if inputs.hidden:
            return "hidden"
        return None

    def _bright(
        self, inputs: Inputs, configured: Configured, active: bool, cfg: Mapping[str, Any]
    ) -> bool:
        if configured.brightness:
            if inputs.brightness is None:
                return active
            limit = cfg["glare_brightness_end"] if active else cfg["glare_brightness_start"]
            return inputs.brightness >= limit
        # Without a brightness sensor the weather decides
        return bool(self.manager.sunny(cfg))

    def _glare_tick(
        self, now: datetime, inputs: Inputs, configured: Configured, allowed: bool
    ) -> bool:
        """Next state of the glare protection; True while it is active."""
        cfg = self.cfg
        old = self.glare_state
        if not cfg["glare"] and old == SHADING_OUT:
            return False
        sun = self._sun_on_window(inputs)
        limits = self.shading_cfg(now)
        stored = self.state.get("glare") or {}
        since = _parse(stored.get("since"))
        glare_cfg = {
            "shading_delay_start": cfg["glare_delay_start"],
            "shading_delay_end": cfg["glare_delay_end"],
            "shading_end_sun_leaves": True,
        }
        new, new_since = shading_step(
            glare_cfg,
            old,
            since,
            now,
            start_ok=sun and self._bright(inputs, configured, False, limits),
            still_ok=sun and self._bright(inputs, configured, True, limits),
            left=not sun,
            allowed=allowed and cfg["glare"] and not self.away(now),
        )
        if new != old or new_since != since:
            self.state["glare"] = {"state": new, "since": _iso(new_since)}
            self._save()
            self.notify()
        return new in SHADED

    def _depth_tick(self, now: datetime, inputs: Inputs) -> int | None:
        """Position by the depth of the sun, changed at most every 15 minutes."""
        position = depth_position(
            self.cfg, inputs.elevation, inputs.azimuth, window_azimuth(self.cfg)
        )
        held = self._depth
        if (
            held is not None
            and held[1] is not None
            and position is not None
            and now - held[0] < DEPTH_HOLD
        ):
            return held[1]
        if held is None or held[1] != position:
            self._depth = (now, position)
        return position

    @property
    def depth(self) -> int | None:
        """Current position by the depth of the sun (None = not used)."""
        return self._depth[1] if self._depth else None

    @callback
    def _shading_tick(self, now: datetime) -> None:
        cfg = self.cfg
        old = self.shading_state
        if (
            cfg["shading_mode"] == PRESENCE_OFF
            and cfg["heat_protection_temp"] is None
            and not cfg["hot_day"]
            and not cfg["glare"]
            and not cfg["solar_gain"]
            and old == SHADING_OUT
            and self.glare_state == SHADING_OUT
            and not self._hot
            and not self._gain
        ):
            return
        scfg = self.shading_cfg(now)
        inputs, configured = self.shading_inputs(now, sample=True)
        switch_on = self.manager.switches[SWITCH_SHADING]
        day = self.is_day(now)
        local = now.astimezone(self.tz)
        allowed = (
            switch_on
            and cfg["shading_mode"] != PRESENCE_OFF
            and presence_allows(cfg["shading_mode"], self.house_status(now))
            and in_time_window(cfg, local.time().replace(tzinfo=None))
            and day
        )
        smart = self.smart_heat(now, inputs, old in SHADED)
        if smart != self._smart:
            self._smart = smart
            self.notify()
        if smart is False:
            allowed = False
        start_ok = shading_combine(cfg, shading_conditions(scfg, inputs, configured, False))
        still = shading_conditions(scfg, inputs, configured, True)
        stored = self.state.get("shading") or {}
        since = _parse(stored.get("since"))
        new, new_since = shading_step(
            cfg,
            old,
            since,
            now,
            start_ok=start_ok,
            still_ok=shading_combine(cfg, still),
            left=sun_left(still),
            allowed=allowed,
        )
        if new != old or new_since != since:
            self.state["shading"] = {"state": new, "since": _iso(new_since)}
            self._save()
            self.notify()
        if old in SHADED and new not in SHADED:
            # Shading of today ended: a hot day does not hold the cover any longer
            self.state["hot_day_done"] = local.date().isoformat()
            self._save()
        hot_before = self._hot
        hot = self.hot_day(now)
        if hot != hot_before:
            self._hot = hot
            self.notify()
        heat_allowed = switch_on and day
        latched = self.heat_latched(now)
        heat = heat_allowed and heat_active(scfg, inputs.temp_out, latched)
        if heat and not latched:
            self.state["heat"] = local.date().isoformat()
            self._save()
        glare_before = self.glare_active
        glare = self._glare_tick(now, inputs, configured, switch_on and day)
        depth_before = self.depth
        depth = self._depth_tick(now, inputs)
        gain = self._solar_gain_tick(now, inputs, configured, scfg)
        if gain != self._gain:
            self._gain = gain
            self.notify()
            self.evaluate(TRIGGER_SOLAR_GAIN if gain else TRIGGER_SOLAR_GAIN_END)
        before = old in SHADED or (latched and heat_allowed) or hot_before or glare_before
        after = new in SHADED or heat or hot or glare
        if after and not before:
            self.evaluate(TRIGGER_SHADING)
        elif before and not after:
            self.evaluate(TRIGGER_SHADING_END)
        elif after and (
            glare != glare_before
            or depth != depth_before
            or self._shading_tilt_now(now, inputs.elevation, inputs.azimuth)
            != self.state.get("shading_tilt")
        ):
            # Glare starts or ends, the sun goes deeper, next slat step by the sun
            self.evaluate(TRIGGER_SHADING)

    @callback
    def _on_shading_alt_change(self, _event: Event) -> None:
        if any(self.shaded()):
            self.evaluate(TRIGGER_SHADING)

    # --- slats ------------------------------------------------------------------

    def shows(self, section: str) -> bool:
        """The settings page has entities: slats only for blinds, none without setting entities."""
        if not self.manager.global_cfg["setting_entities"]:
            return False
        return section != SEC_TILT or self.cfg["cover_type"] == TYPE_BLIND

    @property
    def tilt_entity(self) -> str:
        """Entity that moves the slats."""
        return self.cfg["tilt_entity"] or self.cover_entity

    def tilt_supported(self) -> bool:
        """The cover is a blind and its slat entity can be set to a tilt position."""
        if self.cfg["cover_type"] != TYPE_BLIND:
            return False
        state = self.hass.states.get(self.tilt_entity)
        if state is None or state.state in _UNUSABLE:
            return False
        features = state.attributes.get(ATTR_SUPPORTED_FEATURES, 0)
        return bool(features & CoverEntityFeature.SET_TILT_POSITION)

    def current_tilt(self) -> float | None:
        """Tilt position of the slats."""
        state = self.hass.states.get(self.tilt_entity)
        if state is None:
            return None
        value = state.attributes.get(ATTR_CURRENT_TILT_POSITION)
        try:
            return float(value)
        except (TypeError, ValueError):
            return None

    def look_through(self, now: datetime) -> bool:
        """End of the shading is running long enough: slats horizontal (look through)."""
        minutes = self.cfg["tilt_look_through"]
        if minutes is None or self.shading_state != SHADING_OUT_RESERVED:
            return False
        since = _parse((self.state.get("shading") or {}).get("since"))
        return since is not None and now - since >= timedelta(minutes=minutes)

    def _shading_tilt_now(self, now: datetime, elevation: float | None, azimuth: float | None):
        if self.look_through(now):
            return self.cfg["tilt_horizontal"]
        return shading_tilt(self.cfg, elevation, azimuth)

    def tilt_for_reason(self, reason: str | None) -> int | None:
        """Tilt for a drive reason, None if no tilt is configured or supported."""
        now = dt_util.utcnow()
        tilt = tilt_for(
            self.cfg,
            reason,
            self.manager.sun.elevation(now),
            azimuth=self.manager.sun.azimuth(now),
        )
        if tilt is not None and reason == REASON_SHADING and self.look_through(now):
            tilt = self.cfg["tilt_horizontal"]
        if tilt is None or not self.tilt_supported():
            return None
        return tilt

    def _cancel_tilt(self) -> None:
        self._tilt_wait = None
        for name in ("_unsub_tilt", "_unsub_position"):
            unsub = getattr(self, name)
            if unsub:
                unsub()
                setattr(self, name, None)

    def _call_tilt(self, tilt: int, context: Context) -> None:
        self.manager.send_cover(
            SERVICE_SET_COVER_TILT_POSITION,
            {ATTR_ENTITY_ID: self.tilt_entity, ATTR_TILT_POSITION: tilt},
            context,
            f"{DOMAIN} tilt {self.tilt_entity}",
        )

    @callback
    def _send_tilt(self, tilt: int, context: Context, _now: datetime | None = None) -> None:
        """Set the slats (optionally closed first)."""
        self._unsub_tilt = None
        self._tilt_wait = None
        current = self.current_tilt()
        if (
            self.cfg["tilt_close_first"]
            and tilt != 0
            and (current is None or current > self.cfg["tilt_tolerance"])
        ):
            self._call_tilt(0, context)
            self._unsub_tilt = async_call_later(
                self.hass,
                max(self.cfg["tilt_delay"], 1),
                partial(self._send_tilt_direct, tilt, context),
            )
            return
        self._call_tilt(tilt, context)

    @callback
    def _send_tilt_direct(self, tilt: int, context: Context, _now: datetime | None = None) -> None:
        self._unsub_tilt = None
        self._call_tilt(tilt, context)

    @callback
    def _check_tilt_wait(self) -> None:
        """Mode "standstill": set the slats once the cover reached its position."""
        if self._tilt_wait is None or self.moving:
            return
        position, tilt, context = self._tilt_wait
        current = self.current_position()
        if current is not None and abs(current - position) > self.cfg["tolerance"]:
            return
        self._tilt_wait = None
        if self._unsub_tilt:
            self._unsub_tilt()
        self._unsub_tilt = async_call_later(
            self.hass, self.cfg["tilt_delay"], partial(self._send_tilt, tilt, context)
        )

    def _tilt_only(self, tilt: int, reason: str | None) -> None:
        """Position reached, only the slats differ."""
        if self.simulation:
            return
        current = self.current_tilt()
        if current is not None and abs(current - tilt) <= self.cfg["tilt_tolerance"]:
            return
        self._cancel_tilt()
        context = Context()
        self._own_contexts.append(context.id)
        self._active_drive = (int(self.current_position() or 0), monotonic_time.monotonic())
        if reason in _SHADING_REASONS:
            self.state["shading_tilt"] = tilt
        self._send_tilt(tilt, context)
        _LOGGER.debug("%s: slats to %s (%s)", self.cover_entity, tilt, reason)

    def _schedule_event(self, trigger: str) -> None:
        self.evaluate(trigger, delayed=True)
        if self.override_active and self.cfg["override_reset"] == RESET_NEXT_SCHEDULE:
            self.clear_override(apply=False)
        self.recalculate(fetch=False)
