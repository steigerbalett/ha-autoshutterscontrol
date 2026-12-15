"""Override, rain, wind, frost, temperature limits and lock. Part of CoverController."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import Event, callback
from homeassistant.helpers.event import async_track_point_in_time
from homeassistant.util import dt as dt_util

from ..const import EVENT_MANUAL
from ..engine.arbiter import (
    REASON_MANUAL,
    TRIGGER_LOCK,
    TRIGGER_OVERRIDE_END,
    TRIGGER_PROTECTION,
    TRIGGER_RESUME,
)
from ..engine.override import manual_counts_as_scheduled, override_until
from ..engine.protection import (
    FROST,
    HAIL,
    PROTECTIONS,
    RAIN,
    RAIN_WINDOW,
    WIND,
    Protection,
    as_value,
    frost_effect,
    step as protection_step,
)
from ..engine.settings import (
    FROST_OFF,
    LOCK_HOLD,
    LOCK_MODES,
    LOCK_NONE,
    RAIN_WINDOW_ALWAYS,
    TILTED_CLOSED,
    TILTED_HALF,
    WINDOW_OPEN,
    WINDOW_TILTED,
)
from .common import (
    TEMP_LIMIT_HYSTERESIS,
    _iso,
    _number,
    _parse,
    _state_value,
    protection_delays,
    protection_raw,
)

if TYPE_CHECKING:
    pass


class ProtectionMixin:
    """Override, rain, wind, frost, temperature limits and lock."""

    # --- override -----------------------------------------------------------

    @property
    def override(self) -> dict[str, Any] | None:
        """Active manual override or None."""
        return self.state.get("override")

    @property
    def override_active(self) -> bool:
        """True while a manual override is active."""
        return self.override is not None

    @property
    def override_until(self) -> datetime | None:
        """End of the manual override."""
        return _parse(self.override["until"]) if self.override else None

    def _restore_override(self) -> None:
        if not self.override:
            return
        until = self.override_until
        if until is not None and until <= dt_util.utcnow():
            self.state["override"] = None
            self._save()
            return
        self._schedule_override_end(until)

    def _schedule_override_end(self, until: datetime | None) -> None:
        if self._unsub_override:
            self._unsub_override()
            self._unsub_override = None
        if until is not None:
            self._unsub_override = async_track_point_in_time(
                self.hass, self._on_override_end, until
            )

    @callback
    def _on_override_end(self, _now: datetime) -> None:
        self._unsub_override = None
        self.clear_override()

    @callback
    def set_override(self, now: datetime, detail: dict[str, Any] | None = None) -> None:
        """A manual drive was detected (``detail``: why, for the diagnosis)."""
        self._cancel_drive_check()
        if self.state.pop("lock", None) is not None:
            # A manual drive ends a lock
            self._cancel_lock_timer()
        until = override_until(self.cfg, now, self.tz)
        self.debug("manual_override", until=until, position=self.current_position(), detail=detail)
        self.state["override"] = {"since": _iso(now), "until": _iso(until)}
        self._schedule_override_end(until)
        position = self.current_position()
        kind = manual_counts_as_scheduled(
            self.cfg, self.schedule_for(now.astimezone(self.tz).date()), now, position
        )
        if kind:
            self._mark_done(now, kind)
        self.state["last"] = {
            "reason": REASON_MANUAL,
            "trigger": None,
            "position": position,
            "time": _iso(now),
            "detail": detail,
        }
        self._save()
        self.hass.bus.async_fire(
            EVENT_MANUAL,
            {"entity_id": self.cover_entity, "name": self.name, "position": position},
        )
        self._logbook(
            "logbook_manual", position=int(round(position)) if position is not None else "?"
        )
        self.run_action("manual", {"position": position})
        self.notify()

    @callback
    def clear_override(self, *, apply: bool | None = None) -> None:
        """End the manual override (timer, schedule, service or button)."""
        if self._unsub_override:
            self._unsub_override()
            self._unsub_override = None
        if self.state.get("override") is None:
            if self.state.get("lock") is not None:
                # Resume automatic control also ends a lock
                self.set_lock(LOCK_NONE)
            return
        if self.state.pop("lock", None) is not None:
            self._cancel_lock_timer()
        self.state["override"] = None
        self._save()
        self.notify()
        self.run_action("override_end", {})
        if apply if apply is not None else self.cfg["override_return"]:
            self.evaluate(TRIGGER_OVERRIDE_END)

    def _mark_done(self, now: datetime, kind: str) -> None:
        today = now.astimezone(self.tz).date().isoformat()
        done = self.state.get("done")
        if not done or done.get("date") != today:
            done = {"date": today, "kinds": []}
        if kind not in done["kinds"]:
            done["kinds"].append(kind)
        self.state["done"] = done

    def done_today(self, now: datetime) -> frozenset[str]:
        """Drive kinds already done by hand today."""
        done = self.state.get("done")
        if not done or done.get("date") != now.astimezone(self.tz).date().isoformat():
            return frozenset()
        return frozenset(done.get("kinds", ()))

    # --- rain, wind, frost ------------------------------------------------------

    def protection(self, kind: str) -> bool:
        """Protection active (after hysteresis and waits)."""
        return bool(((self.state.get("protect") or {}).get(kind) or {}).get("active"))

    def window_counts_open(self, state: str | None = None) -> bool:
        """The window counts as open for the water protection (tilted as set)."""
        state = self.window_state if state is None else state
        if state == WINDOW_OPEN:
            return True
        return state == WINDOW_TILTED and self.cfg["rain_window_tilted"] != TILTED_CLOSED

    def rain_window_half(self) -> bool:
        """Tilted window with the setting "50 %": water protection only half way."""
        return self.window_state == WINDOW_TILTED and self.cfg["rain_window_tilted"] == TILTED_HALF

    def _rain_window_armed(self) -> bool:
        """Window open when the rain started (and not closed since)."""
        return bool(((self.state.get("protect") or {}).get(RAIN_WINDOW) or {}).get("armed"))

    def disarm_rain_window(self) -> None:
        """The window was closed while it rains: opening it again is on purpose."""
        data = (self.state.get("protect") or {}).get(RAIN_WINDOW)
        if data and data.get("armed"):
            data["armed"] = False
            self.debug("rain_window_disarmed", window=self.window_state)
            self._save()

    def protections(self) -> dict[str, bool]:
        """Which protections act on this cover now."""
        cfg = self.cfg
        rain_window = (
            cfg["rain_window"]
            and self.protection(RAIN_WINDOW)
            and self.window_counts_open()
            and (cfg["rain_window_trigger"] == RAIN_WINDOW_ALWAYS or self._rain_window_armed())
        )
        return {
            RAIN: bool(cfg["rain_protection"] and self.protection(RAIN)),
            RAIN_WINDOW: bool(rain_window),
            # A storm warning counts as wind (before the first gust)
            WIND: bool(
                cfg["wind_protection"] and (self.protection(WIND) or self.manager.warnings["storm"])
            ),
            FROST: cfg["frost_mode"] != FROST_OFF and self.protection(FROST),
            HAIL: bool(cfg["hail_protection"] and self.manager.warnings["hail"]),
        }

    def _frost_now(self, now: datetime) -> tuple[bool, bool]:
        local = now.astimezone(self.tz).time().replace(tzinfo=None)
        return frost_effect(self.cfg, self.protections()[FROST], local)

    @callback
    def _protection_tick(self, now: datetime, *, evaluate: bool = True) -> None:
        cfg = self.cfg
        stored = self.state.setdefault("protect", {})
        before = self.protections()
        rain = as_value(_state_value(self.hass, cfg["rain_sensor"]))
        wind = _number(self.hass, cfg["wind_sensor"])
        temp = _number(self.hass, cfg["outdoor_temperature_sensor"])
        changed = False
        for kind in PROTECTIONS:
            data = stored.get(kind) or {}
            old = Protection(bool(data.get("active")), _parse(data.get("pending")))
            raw = protection_raw(cfg, kind, rain, wind, temp, old.active)
            new = protection_step(old, raw, now, *protection_delays(cfg, kind))
            if new != old:
                stored[kind] = {"active": new.active, "pending": _iso(new.pending_since)}
                if kind == RAIN_WINDOW:
                    # Start of the rain: was the window open?
                    armed = new.active and (
                        data.get("armed", False) if old.active else self.window_counts_open()
                    )
                    stored[kind]["armed"] = armed
                changed = True
                self.debug(
                    f"protection_{kind}",
                    sensor_rain=rain,
                    sensor_wind=wind,
                    sensor_temp=temp,
                    raw=raw,
                    active_before=old.active,
                    active=new.active,
                    pending_since=new.pending_since,
                    delays=protection_delays(cfg, kind),
                    window=self.window_state,
                    armed=stored[kind].get("armed"),
                )
        if changed:
            self._save()
            self.notify()
        after = self.protections()
        if after != before:
            self.debug(
                "protections_acting",
                before=[k for k, v in before.items() if v],
                now=[k for k, v in after.items() if v],
                window=self.window_state,
                rain_window_trigger=cfg["rain_window_trigger"],
            )
        frost = self._frost_now(now)
        frost_changed = frost != self._frost_effect
        self._frost_effect = frost
        if evaluate and (after != before or frost_changed):
            self.evaluate(TRIGGER_PROTECTION)

    @callback
    def _on_weather_change(self, _event: Event) -> None:
        now = dt_util.now(self.tz)
        self.manager.global_protection(now)
        self._protection_tick(now)
        self._check_temp_limit(now)

    # --- temperature limits -------------------------------------------------------

    @property
    def temp_limit(self) -> str | None:
        """ "high" or "low" while the outdoor temperature is past a limit."""
        return self.state.get("temp_limit")

    @callback
    def _check_temp_limit(self, now: datetime, *, evaluate: bool = True) -> None:
        cfg = self.cfg
        above_limit, below_limit = cfg["close_above_temp"], cfg["close_below_temp"]
        old = self.temp_limit
        new = old
        if above_limit is None and below_limit is None:
            new = None
        else:
            temp = _number(self.hass, cfg["outdoor_temperature_sensor"])
            if temp is not None:
                hyst = TEMP_LIMIT_HYSTERESIS
                if above_limit is not None and temp > above_limit - (hyst if old == "high" else 0):
                    new = "high"
                elif below_limit is not None and temp < below_limit + (hyst if old == "low" else 0):
                    new = "low"
                else:
                    new = None
        if new == old:
            return
        if new is None:
            self.state.pop("temp_limit", None)
        else:
            self.state["temp_limit"] = new
        self._save()
        self.notify()
        if evaluate:
            self.evaluate(TRIGGER_PROTECTION)

    # --- lock (action or select) --------------------------------------------------

    @property
    def lock(self) -> str | None:
        """Lock mode (hold, open, closed) or None."""
        data = self.state.get("lock")
        return data.get("mode") if data else None

    @property
    def lock_until(self) -> datetime | None:
        """End of a lock set with a duration."""
        data = self.state.get("lock")
        return _parse(data.get("until")) if data else None

    def _cancel_lock_timer(self) -> None:
        if self._unsub_lock:
            self._unsub_lock()
            self._unsub_lock = None

    def _restore_lock(self) -> None:
        until = self.lock_until
        if self.lock is None:
            return
        if until is not None and until <= dt_util.utcnow():
            self.state.pop("lock", None)
            self._save()
            return
        if until is not None:
            self._unsub_lock = async_track_point_in_time(self.hass, self._on_lock_end, until)

    @callback
    def _on_lock_end(self, _now: datetime) -> None:
        self._unsub_lock = None
        self.set_lock(LOCK_NONE)

    @callback
    def set_lock(self, mode: str | None, minutes: float | None = None) -> None:
        """Set or end a lock; with ``minutes`` it ends by itself."""
        self._cancel_lock_timer()
        if mode in (None, LOCK_NONE):
            if self.state.pop("lock", None) is None:
                return
            self._save()
            self.notify()
            # Back to what automatic control wants
            self.evaluate(TRIGGER_RESUME)
            return
        if mode not in LOCK_MODES:
            raise ValueError(mode)
        until = dt_util.utcnow() + timedelta(minutes=minutes) if minutes else None
        self.state["lock"] = {"mode": mode, "until": _iso(until)}
        if until is not None:
            self._unsub_lock = async_track_point_in_time(self.hass, self._on_lock_end, until)
        self._save()
        self.notify()
        if mode != LOCK_HOLD:
            self.evaluate(TRIGGER_LOCK)
