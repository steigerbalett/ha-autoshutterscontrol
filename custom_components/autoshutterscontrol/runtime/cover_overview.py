"""Logbook, overview page and diagnostics. Part of CoverController."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.const import ATTR_DOMAIN, ATTR_ENTITY_ID, ATTR_NAME, EVENT_LOGBOOK_ENTRY
from homeassistant.core import Context
from homeassistant.helpers import area_registry as ar, device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from ..const import DOMAIN, SWITCH_AUTOMATIC, SWITCH_PAUSE, SWITCH_SHADING
from ..engine.arbiter import BLOCK_LOCK, BLOCK_OVERRIDE, BLOCK_PAUSED, LOGGED_BLOCKS, Decision
from ..engine.daynight import (
    DOWN,
    PRIVACY_DOWN,
    PRIVACY_UP,
    UP,
    effective_down,
    effective_up,
    elevation_threshold,
    privacy_times,
)
from ..engine.residents import presence_allows
from ..engine.settings import (
    MODE_BRIGHTNESS,
    MODE_BRIGHTNESS_ELEVATION,
    MODE_ELEVATION,
    MODE_OFF,
    PRESENCE_OFF,
    WINDOW_CLOSED,
)
from ..engine.shading import SHADED, in_time_window
from ..engine.sunpath import sun_periods
from ..engine.tilt import window_azimuth
from .common import _NOT_BLOCKED, _QUIET_TRIGGERS, _UNUSABLE, ATTR_MESSAGE, _entities, _iso

if TYPE_CHECKING:
    pass


class OverviewMixin:
    """Logbook, overview page and diagnostics."""

    # --- logbook ------------------------------------------------------------

    def _logbook(self, key: str, context: Context | None = None, **values: Any) -> None:
        """Logbook entry at the cover (can be switched off)."""
        if not self.cfg["logbook"]:
            return
        self.hass.bus.async_fire(
            EVENT_LOGBOOK_ENTRY,
            {
                ATTR_NAME: self.name,
                ATTR_MESSAGE: self.manager.text(f"exceptions.{key}.message", **values),
                ATTR_DOMAIN: DOMAIN,
                ATTR_ENTITY_ID: self.cover_entity,
            },
            context=context,
        )

    def _log_skipped(self, decision: Decision) -> None:
        """A drive that was deliberately not done (once per reason and cause)."""
        if (
            decision.drive
            or decision.blocked_by not in LOGGED_BLOCKS
            or decision.reason is None
            or decision.trigger in _QUIET_TRIGGERS
        ):
            return
        key = (decision.reason, decision.blocked_by)
        if key == self._last_logged:
            return
        self._last_logged = key
        self._logbook(
            "logbook_skipped",
            reason=self.manager.text(f"entity.sensor.last_reason.state.{decision.reason}"),
            blocked=self.manager.text(f"entity.sensor.blocked_by.state.{decision.blocked_by}"),
        )

    # --- overview ---------------------------------------------------------

    def summary(self, texts: Mapping[str, str] | None = None) -> dict[str, Any]:
        """One line of the overview page (``texts``: language of the user)."""
        manager = self.manager
        cfg = self.cfg
        now = dt_util.utcnow()
        target = self.target()
        last = self.state.get("last") or {}
        shading = self.state.get("shading") or {}
        override = self.override or {}
        today = now.astimezone(self.tz).date()
        sched = self.schedule_for(today)
        marks = self.marks_for(today)
        return {
            "name": self.name,
            "entity_id": self.cover_entity,
            "profile": self.profile_name,
            "next_up": _iso(self.shown_drive("next_up")),
            "next_down": _iso(self.shown_drive("next_down")),
            "up_today": _iso(effective_up(sched, marks)),
            "down_today": _iso(effective_down(sched, marks)),
            "up_mode": manager.option_text("up_mode", cfg["up_mode"], texts),
            "down_mode": manager.option_text("down_mode", cfg["down_mode"], texts),
            "up_light": self._light_limits(UP),
            "down_light": self._light_limits(DOWN),
            "presence_up": manager.option_text("presence_up", cfg["presence_up"], texts),
            "presence_down": manager.option_text("presence_down", cfg["presence_down"], texts),
            "shading_mode": manager.option_text("shading_mode", cfg["shading_mode"], texts),
            "party": cfg["party"],
            "lockout": manager.option_text("lockout", cfg["lockout"], texts),
            "automatic": self.switches[SWITCH_AUTOMATIC],
            "paused": self.switches[SWITCH_PAUSE] or self.pause_entity_on,
            "simulation": self.simulation,
            "position": self.current_position(),
            "tilt": self.current_tilt(),
            "target": manager.state_text("sensor", "target", target.kind, texts),
            "target_position": target.position,
            "target_reason": manager.state_text("sensor", "last_reason", target.reason, texts),
            "blocked_by": manager.state_text(
                "sensor",
                "blocked_by",
                None if target.blocked_by in _NOT_BLOCKED else target.blocked_by,
                texts,
            ),
            "last_reason": manager.state_text("sensor", "last_reason", last.get("reason"), texts),
            "last_position": last.get("position"),
            "last_time": last.get("time"),
            "shading": manager.state_text("sensor", "shading_state", self.shading_state, texts),
            "shading_since": shading.get("since"),
            "window": manager.state_text("sensor", "window_state", self.window_state, texts),
            "residents": manager.state_text(
                "sensor", "residents", self.resident_status(now), texts
            ),
            "override_until": override.get("until") if self.override_active else None,
            "blocked_until": _iso(self._blocked_until(target.blocked_by)),
            "shading_info": self._shading_info(now),
            "window_direction": {
                "azimuth": round(window_azimuth(cfg)),
                "start": cfg["shading_azimuth_start"],
                "end": cfg["shading_azimuth_end"],
                "elevation_min": cfg["shading_elevation_min"],
                "elevation_max": cfg["shading_elevation_max"],
            },
            "window_since": _iso(self._window_since()),
            "residents_sources": self._resident_sources(),
            "position_changed": _iso(self._last_position_change()),
            "lock_mode": self.lock,
            "protections": [k for k, v in self.protections().items() if v],
            "hot_day": self._hot,
            "holiday_day": self.is_holiday(today),
            "tv": self.tv_active,
            "wake": self.wake is not None,
            "presence_sim": self.presence is not None,
            "maintenance": self.maintenance_due,
            "drives_today": self.drives_today(now),
            "interval_until": _iso(self.interval_until()),
            "guest": self.guest_present(),
            "glare": self.glare_active,
            "lock": manager.state_text("select", "lock", self.lock, texts) if self.lock else None,
            "lock_until": _iso(self.lock_until),
            "stuck": self.stuck is not None,
            "temp_limit": self.temp_limit,
            "quiet": self.quiet_now(),
            "is_day": self.is_day(),
            "subentry_id": self.subentry_id,
            "awning": self.awning,
            "invert": bool(cfg["invert"]),
            "lockout_now": self.lockout_now,
            "pos_open": cfg["pos_open"],
            "pos_closed": cfg["pos_closed"],
            "entities": self._own_entities(),
            "area": self._area(),
            "icons": {
                "target": manager.icon("sensor", "last_reason", target.reason),
                "blocked": None
                if target.blocked_by in _NOT_BLOCKED
                else manager.icon("sensor", "blocked_by", target.blocked_by),
                "window": manager.icon("sensor", "window_state", self.window_state),
                "shading": manager.icon("sensor", "shading_state", self.shading_state),
            },
            "why": self._why(target, texts),
            "timeline": self._timeline(today, sched, marks),
        }

    def _why(self, target: Decision, texts: Mapping[str, str] | None) -> dict[str, Any]:
        """All wishes of the last decision by priority, and what held the cover back."""
        manager = self.manager
        wishes = sorted(self._inputs.get("wishes") or [], key=lambda w: w["priority"])
        winner = next(
            (
                i
                for i, w in enumerate(wishes)
                if w["reason"] == target.reason and w["position"] == target.position
            ),
            None,
        )
        blocked = None if target.blocked_by in _NOT_BLOCKED else target.blocked_by
        return {
            "wishes": [
                {
                    "priority": w["priority"],
                    "source": w["source"],
                    "position": w["position"],
                    "reason": manager.state_text("sensor", "last_reason", w["reason"], texts),
                    "icon": manager.icon("sensor", "last_reason", w["reason"]),
                    "winner": i == winner,
                }
                for i, w in enumerate(wishes)
            ],
            "blocked": manager.state_text("sensor", "blocked_by", blocked, texts),
            "blocked_icon": manager.icon("sensor", "blocked_by", blocked) if blocked else None,
            "blocked_until": _iso(self._blocked_until(target.blocked_by)),
        }

    def _timeline(self, today, sched, marks) -> dict[str, Any]:
        """The day of the cover: drives, privacy phases and when the sun is on the window."""
        cfg = self.cfg
        privacy = privacy_times(cfg, sched, marks)
        sun = []
        if cfg["shading_mode"] != PRESENCE_OFF:
            sun = [
                [_iso(start), _iso(end)]
                for start, end in sun_periods(cfg, self.manager.sun_path(today))
            ]
        return {
            "up": None if cfg["up_mode"] == MODE_OFF else _iso(effective_up(sched, marks)),
            "down": None if cfg["down_mode"] == MODE_OFF else _iso(effective_down(sched, marks)),
            "privacy_up": _iso(privacy.get(PRIVACY_UP)),
            "privacy_down": _iso(privacy.get(PRIVACY_DOWN)),
            "sun": sun,
        }

    def _blocked_until(self, blocked_by: str | None) -> datetime | None:
        """End of what holds the cover back, if it has one."""
        if blocked_by == BLOCK_OVERRIDE:
            return self.override_until
        if blocked_by == BLOCK_LOCK:
            return self.lock_until
        if blocked_by == BLOCK_PAUSED:
            return self.pause_until or self.manager.pause_until
        return None

    def _shading_info(self, now: datetime) -> dict[str, Any] | None:
        """Brightness against the threshold and the sun on the window (overview)."""
        if self.cfg["shading_mode"] == PRESENCE_OFF:
            return {"off": "cover"}
        inputs, configured = self.shading_inputs(now)
        scfg = self.shading_cfg(now)
        shaded = self.shading_state in SHADED
        return {
            # Why shading cannot start now, even with sun and brightness
            "off": self._shading_off(now),
            "brightness": None if inputs.brightness is None else round(inputs.brightness),
            # While shaded the end threshold counts, else the start threshold
            "limit": scfg["shading_brightness_end" if shaded else "shading_brightness_start"]
            if configured.brightness
            else None,
            "shaded": shaded,
            "sun_on_window": self._sun_on_window(inputs),
            # Why not, with the sun and the limits (overview)
            "sun_off": self._sun_off_window(inputs),
            "azimuth": None if inputs.azimuth is None else round(inputs.azimuth),
            "elevation": None if inputs.elevation is None else round(inputs.elevation, 1),
            "elevation_min": self.cfg["shading_elevation_min"],
            "elevation_max": self.cfg["shading_elevation_max"],
        }

    def _shading_off(self, now: datetime) -> str | None:
        """Shading switched off globally, not for the residents status, time or night."""
        if not self.manager.switches[SWITCH_SHADING]:
            return "global"
        if not presence_allows(self.cfg["shading_mode"], self.house_status(now)):
            return "residents"
        if not in_time_window(self.cfg, now.astimezone(self.tz).time().replace(tzinfo=None)):
            return "time"
        if not self.is_day(now):
            return "night"
        return None

    def _window_entities(self) -> list[str]:
        return [
            e
            for key in ("window_open_sensor", "window_tilted_sensor", "window_state_sensor")
            for e in _entities(self.cfg[key])
        ]

    def _window_since(self) -> datetime | None:
        """Since when the window is open or tilted (last change of a contact)."""
        if self.window_state in (None, WINDOW_CLOSED):
            return None
        changed = [
            state.last_changed
            for state in (self.hass.states.get(e) for e in self._window_entities())
            if state is not None and state.state not in _UNUSABLE
        ]
        return max(changed) if changed else None

    def _resident_sources(self) -> list[dict[str, Any]]:
        """Persons or devices that give the residents status of this cover."""
        entities = self.cfg["residents_room"] or self.cfg["residents_house"]
        return [self.manager.entity_info(e) for e in _entities(entities)]

    def _last_position_change(self) -> datetime | None:
        if self.cfg["position_entity"]:
            state = self.hass.states.get(self.cfg["position_entity"])
            return state.last_changed if state else None
        if self._position_changed is not None:
            return self._position_changed
        state = self.hass.states.get(self.cover_entity)
        return state.last_changed if state else None

    def _light_limits(self, direction: str) -> dict[str, float] | None:
        """Thresholds of a brightness / sun elevation mode (small line in the overview)."""
        mode = self.cfg[f"{direction}_mode"]
        out: dict[str, float] = {}
        if mode in (MODE_BRIGHTNESS, MODE_BRIGHTNESS_ELEVATION):
            out["lux"] = self.cfg[f"brightness_{direction}"]
        if mode in (MODE_ELEVATION, MODE_BRIGHTNESS_ELEVATION):
            out["elevation"] = elevation_threshold(
                self.cfg, direction, self._number(self.cfg["elevation_sensor"])
            )
        return out or None

    def _area(self) -> str | None:
        """Room of the cover entity (or of its device) for the tiles of the overview."""
        hass = self.manager.hass
        entry = er.async_get(hass).async_get(self.cover_entity)
        if entry is None:
            return None
        area_id = entry.area_id
        if area_id is None and entry.device_id:
            device = dr.async_get(hass).async_get(entry.device_id)
            area_id = device.area_id if device else None
        area = ar.async_get(hass).async_get_area(area_id) if area_id else None
        return area.name if area else None

    def _own_entities(self) -> dict[str, str | None]:
        """Entity ids of the switches and buttons the dashboard card uses."""
        registry = er.async_get(self.manager.hass)
        keys = {
            "automatic": ("switch", "cover_automatic"),
            "pause": ("switch", "cover_pause"),
            "lock": ("select", "lock"),
            "apply_target": ("button", "apply_target"),
            "clear_override": ("button", "clear_override"),
        }
        return {
            name: registry.async_get_entity_id(platform, DOMAIN, f"{self.subentry_id}_{key}")
            for name, (platform, key) in keys.items()
        }

    # --- diagnostics --------------------------------------------------------

    def diagnostics(self) -> dict[str, Any]:
        """Everything about this cover."""
        return {
            "name": self.name,
            "cover_entity": self.cover_entity,
            "next_up": _iso(self.shown_drive("next_up")),
            "next_down": _iso(self.shown_drive("next_down")),
            "next_privacy": _iso(self.next_privacy),
            "window": self.window_state,
            "privacy_phase": self.privacy_phase(),
            "house_status": self.house_status(),
            "resident_status": self.resident_status(),
            "self_defense": self.self_defense_active(),
            "shading_state": self.shading_state,
            "heat_protection": self.heat_latched(),
            "hot_day": self.hot_day(),
            "tv": {"active": self.tv_active, "on": self.tv_on(), "states": self.tv_states()},
            "wake": {
                "level": self.wake,
                "alarm": _iso(self.next_alarm(dt_util.now(self.tz))),
                "hold_until": _iso(self._wake_hold),
            },
            "warnings": dict(self.manager.warnings),
            "presence": {
                "position": self.presence,
                "plan": [
                    [_iso(a), _iso(b), p] for a, b, p in (self._presence_plan or (None, []))[1]
                ],
            },
            "stats": dict(self.stats),
            "glare": self.glare_state,
            "depth_position": self.depth,
            "horizon": self.horizon_points,
            "lock": self.lock,
            "temp_limit": self.temp_limit,
            "away": self.away(),
            "quiet": self.quiet_now(),
            "simulation": self.simulation,
            "tilt": self.current_tilt(),
            "is_day": self.is_day(),
            "position": self.current_position(),
            "state": self.state,
            "profile": self.profile_name,
            "effective_config": self.cfg.as_dict(),
            "issues": sorted(self._issues),
            "decisions": list(self.decisions),
        }
