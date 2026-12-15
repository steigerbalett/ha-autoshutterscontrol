"""Driving the cover, checking the drive, cover state and manual drives. Part of CoverController."""

from __future__ import annotations

from datetime import datetime, timedelta
from functools import partial
import time as monotonic_time
from typing import TYPE_CHECKING, Any

from homeassistant.components.cover import (
    ATTR_CURRENT_POSITION,
    ATTR_CURRENT_TILT_POSITION,
    ATTR_POSITION as COVER_ATTR_POSITION,
    DOMAIN as COVER_DOMAIN,
    CoverEntityFeature,
    CoverState,
)
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_SUPPORTED_FEATURES,
    SERVICE_CLOSE_COVER,
    SERVICE_OPEN_COVER,
    SERVICE_SET_COVER_POSITION,
    SERVICE_STOP_COVER,
)
from homeassistant.core import Context, Event, State, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from ..const import DOMAIN, EVENT_DRIVE, SWITCH_AUTOMATIC, SWITCH_PAUSE
from ..engine.arbiter import (
    REASON_MANUAL,
    REASON_SERVICE,
    REASON_WIGGLE,
    TRIGGER_PROTECTION,
    TRIGGER_RECOVERY,
    TRIGGER_WINDOW_CLOSED,
)
from ..engine.horizon import add as horizon_add
from ..engine.protection import WIND
from ..engine.settings import RECOVERY_OFF, TILT_AFTER, TILT_FIRST, WIND_POSITION
from .common import (
    _LOGGER,
    _SHADING_REASONS,
    _UNUSABLE,
    DRIVE_CHECK_EXTRA,
    DRIVE_CHECK_WAITS,
    LATE_REPORT_FACTOR,
    LATE_REPORT_TOLERANCE,
    _iso,
    _parse,
)
from .notify import NOTIFY_MAINTENANCE, NOTIFY_STUCK

if TYPE_CHECKING:
    pass


class DriveMixin:
    """Driving the cover, checking the drive, cover state and manual drives."""

    # --- driving ------------------------------------------------------------

    def _own_drive_running(self) -> bool:
        if self._active_drive is None:
            return False
        return monotonic_time.monotonic() - self._active_drive[1] < self.cfg["drive_time"]

    def _own_late_report(self, current: float | None, previous: float | None) -> bool:
        """A late report of our last drive (slow cover or actuator).

        Within three drive times: the cover stands at our target, or it is still
        moving on the way from where it started to the target, closer than before.
        """
        if self._active_drive is None or current is None:
            return False
        if monotonic_time.monotonic() - self._active_drive[1] > LATE_REPORT_FACTOR * max(
            self.cfg["drive_time"], 60
        ):
            return False
        target = self._active_drive[0]
        tol = max(self.cfg["tolerance"], 2)
        if abs(current - target) <= max(tol, LATE_REPORT_TOLERANCE):
            # Arrived (actuators often end a few percent short)
            return True
        start = self._drive_start
        state = self.cover_state
        if start is None or previous is None or state is None:
            return False
        if state.state not in (CoverState.OPENING, CoverState.CLOSING):
            # Stopped on the way (e.g. wall switch): not our drive
            return False
        low, high = sorted((start, target))
        return low - tol <= current <= high + tol and abs(target - current) < abs(target - previous)

    @callback
    def _drive(
        self, position: int, reason: str, trigger: str | None, source: str | None = None
    ) -> None:
        """Send the drive command."""
        state = self.cover_state
        if state is None:
            return
        self.debug(
            "drive",
            position=position,
            reason=reason,
            trigger=trigger,
            source=source,
            current=self.current_position(),
            simulation=bool(self.simulation and reason != REASON_SERVICE),
        )
        if self.simulation and reason != REASON_SERVICE:
            self._simulate(position, reason, trigger)
            return
        if source != "rain_window":
            self.state.pop("rain_return", None)
        if source == "rain_window":
            # Back to the target when the window is closed
            self.state["window_drive"] = {"previous": None}
            if "rain_return" not in self.state:
                # Where the cover was and what applied, for the return after the rain
                self.state["rain_return"] = {
                    "previous": self.current_position(),
                    "base": self._base,
                    "override": self.override_active,
                }
        elif source == "window" and not self.state.get("window_drive"):
            # Remember where the cover was, for "back to the previous position"
            self.state["window_drive"] = {"previous": self.current_position()}
        elif source != "window" and trigger != TRIGGER_WINDOW_CLOSED and reason != REASON_WIGGLE:
            self.state.pop("window_drive", None)
        context = Context()
        self._own_contexts.append(context.id)
        self._last_drive_at = dt_util.utcnow()
        self._drive_start = self.current_position()
        self._seen_position = self._drive_start
        self._active_drive = (position, monotonic_time.monotonic())
        features = state.attributes.get(ATTR_SUPPORTED_FEATURES, 0)
        raw = 100 - position if self.cfg["invert"] else position
        if features & CoverEntityFeature.SET_POSITION:
            service = SERVICE_SET_COVER_POSITION
            data: dict[str, Any] = {ATTR_ENTITY_ID: self.cover_entity, COVER_ATTR_POSITION: raw}
        else:
            current = self.current_position()
            opening = position > (current if current is not None else 50)
            service = SERVICE_OPEN_COVER if opening else SERVICE_CLOSE_COVER
            data = {ATTR_ENTITY_ID: self.cover_entity}
        timed = self._timed_seconds(position, features)
        self._cancel_stop()
        self._cancel_tilt()
        tilt = self.tilt_for_reason(reason) if reason != REASON_SERVICE else None
        if reason in _SHADING_REASONS:
            self.state["shading_tilt"] = tilt
        mode = self.cfg["tilt_mode"]
        wait = 0
        if tilt is not None and mode == TILT_FIRST:
            # Slats first, then the position (e.g. Z-Wave)
            self._send_tilt(tilt, context)
            wait = max(self.cfg["tilt_delay"], 1)
            self._unsub_position = async_call_later(
                self.hass,
                wait,
                partial(self._send_position, service, data, context),
            )
        elif timed is not None:
            # Open or close, stop after the travel time
            self.entry_task(self._timed_drive(service, data, context, timed, position))
        else:
            self._send_position(service, data, context)
            if self.cfg["timed_position"] and service != SERVICE_SET_COVER_POSITION:
                self.state["assumed"] = 100 if service == SERVICE_OPEN_COVER else 0
            if tilt is not None and mode == TILT_AFTER:
                self._unsub_tilt = async_call_later(
                    self.hass, self.cfg["tilt_delay"], partial(self._send_tilt, tilt, context)
                )
            elif tilt is not None:
                # Wait until the cover stands still at its position (with a time limit)
                self._tilt_wait = (position, tilt, context)
                self._unsub_tilt = async_call_later(
                    self.hass, self.cfg["tilt_timeout"], partial(self._send_tilt, tilt, context)
                )
        if service == SERVICE_SET_COVER_POSITION:
            self._start_drive_check(position, data, wait)
        else:
            self._cancel_drive_check()
        now = dt_util.utcnow()
        self.state["last"] = {
            "reason": reason,
            "trigger": trigger,
            "position": position,
            "tilt": tilt,
            "time": _iso(now),
        }
        self._count_drive(position, now)
        self._save()
        self.hass.bus.async_fire(
            EVENT_DRIVE,
            {
                "entity_id": self.cover_entity,
                "name": self.name,
                "position": position,
                "reason": reason,
                "trigger": trigger,
            },
            context=context,
        )
        _LOGGER.debug("%s: drive to %s (%s, %s)", self.cover_entity, position, reason, trigger)
        self._last_logged = None
        self._logbook(
            "logbook_drive",
            context,
            position=position,
            reason=self.manager.text(f"entity.sensor.last_reason.state.{reason}"),
        )
        self.run_action(
            "drive",
            {"position": position, "tilt": tilt, "reason": reason, "trigger": trigger},
            context,
        )
        self.notify()

    # --- statistics and maintenance ---------------------------------------------

    @property
    def stats(self) -> dict[str, Any]:
        """Drives (total, today, since the last service), motor run time, calibration."""
        return self.state.setdefault("stats", {})

    def drives_today(self, now: datetime | None = None) -> int:
        today = (now or dt_util.utcnow()).astimezone(self.tz).date().isoformat()
        return self.stats.get("today", 0) if self.stats.get("day") == today else 0

    @property
    def maintenance_due(self) -> bool:
        limit = self.cfg["maintenance_drives"]
        return bool(limit) and self.stats.get("since_service", 0) >= limit

    def _count_drive(self, position: int, now: datetime) -> None:
        stats = self.stats
        today = now.astimezone(self.tz).date().isoformat()
        if stats.get("day") != today:
            stats["day"] = today
            stats["today"] = 0
        stats["today"] = stats.get("today", 0) + 1
        stats["total"] = stats.get("total", 0) + 1
        due_before = self.maintenance_due
        stats["since_service"] = stats.get("since_service", 0) + 1
        # Motor run time: the way of the drive at the travel time of its direction
        start = self._drive_start
        if start is not None:
            up = position > start
            travel = (
                self.cfg["travel_time_up" if up else "travel_time_down"] or self.cfg["drive_time"]
            )
            stats["motor"] = round(
                stats.get("motor", 0.0) + abs(position - start) / 100 * float(travel), 1
            )
        if position in (0, 100):
            # A drive to an end: the end stop sets a cover without positions right again
            stats["end_run"] = _iso(now)
        if self.maintenance_due and not due_before:
            self._logbook("logbook_maintenance", drives=stats["since_service"])
            self.manager.notifier.send(
                NOTIFY_MAINTENANCE,
                subentry_id=self.subentry_id,
                name=self.name,
                drives=stats["since_service"],
            )

    @callback
    def maintenance_done(self) -> None:
        """Button: the service is done, count again from 0."""
        self.stats["since_service"] = 0
        self.stats["service"] = _iso(dt_util.utcnow())
        self._save()
        self.manager.notifier.dismiss(NOTIFY_MAINTENANCE, self.subentry_id)
        self.notify()

    def check_calibration(self, now: datetime) -> None:
        """Covers without positions (timed): once in a while a stroke to the end stop at night.

        Only while the cover is closed anyway and should stay closed: it moves to the end
        stop, which sets the assumed position right again.
        """
        days = self.cfg["calibrate_days"]
        if not days or not self.cfg["timed_position"] or self.simulation or self.is_day(now):
            return
        state = self.cover_state
        if state is None or state.attributes.get(ATTR_SUPPORTED_FEATURES, 0) & (
            CoverEntityFeature.SET_POSITION
        ):
            return
        last = _parse(self.stats.get("end_run"))
        if last is None:
            # Not known yet (e.g. after the update): count from now
            self.stats["end_run"] = _iso(now)
            self._save()
            return
        if now - last < timedelta(days=days):
            return
        if self.current_position() != 0 or self.lockout_now or self.moving:
            return
        target = self.target()
        if (
            target.position != 0
            or not self.switches[SWITCH_AUTOMATIC]
            or not self.manager.switches[SWITCH_AUTOMATIC]
            or self.switches[SWITCH_PAUSE]
            or self.manager.switches[SWITCH_PAUSE]
        ):
            return
        self.stats["end_run"] = _iso(now)
        self.stats["calibrated"] = _iso(now)
        self._save()
        self.debug("calibration")
        context = Context()
        self._own_contexts.append(context.id)
        self.manager.send_cover(
            SERVICE_CLOSE_COVER,
            {ATTR_ENTITY_ID: self.cover_entity},
            context,
            f"{DOMAIN} calibrate {self.cover_entity}",
        )

    # --- did the drive arrive? -------------------------------------------------

    @property
    def stuck(self) -> dict[str, Any] | None:
        """The last drive did not arrive, also not after a second try."""
        return self.state.get("stuck")

    def _cancel_drive_check(self) -> None:
        if self._unsub_check:
            self._unsub_check()
            self._unsub_check = None

    def _start_drive_check(self, position: int, data: dict[str, Any], wait: float = 0) -> None:
        """Check after the drive time that the cover got there."""
        self._cancel_drive_check()
        if not self.cfg["drive_check"]:
            return
        self._unsub_check = async_call_later(
            self.hass,
            self.cfg["drive_time"] + DRIVE_CHECK_EXTRA + wait,
            partial(self._drive_check, position, data, 1, 0),
        )

    @callback
    def _drive_check(
        self, position: int, data: dict[str, Any], attempt: int, waited: int, _now: datetime
    ) -> None:
        self._unsub_check = None
        if not self.available:
            return
        if self.moving and waited < DRIVE_CHECK_WAITS:
            # Still on its way: look again later
            self._unsub_check = async_call_later(
                self.hass,
                self.cfg["drive_time"],
                partial(self._drive_check, position, data, attempt, waited + 1),
            )
            return
        current = self.current_position()
        if current is None:
            return
        if abs(current - position) <= max(self.cfg["tolerance"], 2):
            self._clear_stuck()
            return
        if attempt == 1:
            # Send the same command once more
            context = Context()
            self._own_contexts.append(context.id)
            self._active_drive = (position, monotonic_time.monotonic())
            self._logbook("logbook_retry", context, position=position)
            self._send_position(SERVICE_SET_COVER_POSITION, data, context)
            self._unsub_check = async_call_later(
                self.hass,
                self.cfg["drive_time"] + DRIVE_CHECK_EXTRA,
                partial(self._drive_check, position, data, 2, 0),
            )
            return
        self.state["stuck"] = {
            "target": position,
            "position": current,
            "time": _iso(dt_util.utcnow()),
        }
        self._save()
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            f"stuck_{self.subentry_id}",
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="stuck",
            translation_placeholders={
                "name": self.name,
                "target": str(position),
                "position": str(int(round(current))),
            },
        )
        self._logbook("logbook_stuck", position=position, current=int(round(current)))
        self.manager.notifier.send(
            NOTIFY_STUCK,
            subentry_id=self.subentry_id,
            name=self.name,
            position=position,
            current=int(round(current)),
        )
        self.notify()

    def _clear_stuck(self) -> None:
        if self.state.pop("stuck", None) is None:
            return
        self._save()
        ir.async_delete_issue(self.hass, DOMAIN, f"stuck_{self.subentry_id}")
        self.manager.notifier.dismiss(NOTIFY_STUCK, self.subentry_id)
        self.notify()

    # --- horizon ------------------------------------------------------------------

    def horizon_with_sun(self) -> list[tuple[float, float]]:
        """The horizon with a point where the sun is now ("sun has left the window")."""
        now = dt_util.utcnow()
        return horizon_add(
            self.horizon_points, self.manager.sun.azimuth(now), self.manager.sun.elevation(now)
        )

    @callback
    def tick_later(self, seconds: float = 2) -> None:
        """Check everything again shortly (after a setting was written)."""
        if self._unsub_later:
            self._unsub_later()
        self._unsub_later = async_call_later(self.hass, seconds, self._tick_later)

    @callback
    def _tick_later(self, _now: datetime) -> None:
        self._unsub_later = None
        self.tick()

    @callback
    def _simulate(self, position: int, reason: str, trigger: str | None) -> None:
        """Simulation: record and log the drive instead of doing it."""
        self._last_drive_at = dt_util.utcnow()
        tilt = self.tilt_for_reason(reason)
        self.state["simulated"] = {
            "reason": reason,
            "trigger": trigger,
            "position": position,
            "tilt": tilt,
            "time": _iso(dt_util.utcnow()),
        }
        self._save()
        self.hass.bus.async_fire(
            EVENT_DRIVE,
            {
                "entity_id": self.cover_entity,
                "name": self.name,
                "position": position,
                "reason": reason,
                "trigger": trigger,
                "simulation": True,
            },
        )
        _LOGGER.debug("%s: simulated drive to %s (%s)", self.cover_entity, position, reason)
        self._last_logged = None
        self._logbook(
            "logbook_simulated",
            position=position,
            reason=self.manager.text(f"entity.sensor.last_reason.state.{reason}"),
        )
        self.notify()

    @callback
    def _timed_seconds(self, position: int, features: int) -> float | None:
        """Travel time to an intermediate position of a cover without positions."""
        cfg = self.cfg
        if (
            not cfg["timed_position"]
            or features & CoverEntityFeature.SET_POSITION
            or not features & CoverEntityFeature.STOP
            or position in (0, 100)
        ):
            return None
        current = self.current_position()
        if current is None or abs(current - position) <= cfg["tolerance"]:
            return None
        up = position > current
        travel = cfg["travel_time_up" if up else "travel_time_down"] or cfg["drive_time"]
        return abs(position - current) / 100 * float(travel)

    def entry_task(self, coro) -> None:
        """Run a coroutine that belongs to this cover."""
        self.manager.entry.async_create_background_task(
            self.hass, coro, f"{DOMAIN} timed {self.cover_entity}"
        )

    async def _timed_drive(
        self, service: str, data: dict[str, Any], context: Context, seconds: float, position: int
    ) -> None:
        await self.manager.send_cover_wait(service, data, context)
        self._unsub_stop = async_call_later(
            self.hass, seconds, partial(self._timed_stop, position, context)
        )

    @callback
    def _timed_stop(self, position: int, context: Context, _now: datetime) -> None:
        self._unsub_stop = None
        self._active_drive = (position, monotonic_time.monotonic())
        self.hass.async_create_task(
            self.hass.services.async_call(
                COVER_DOMAIN,
                SERVICE_STOP_COVER,
                {ATTR_ENTITY_ID: self.cover_entity},
                blocking=False,
                context=context,
            ),
            f"{DOMAIN} stop {self.cover_entity}",
        )
        self.state["assumed"] = position
        self._save()
        self.notify()

    def _cancel_stop(self) -> None:
        if self._unsub_stop:
            self._unsub_stop()
            self._unsub_stop = None

    def _send_position(
        self, service: str, data: dict[str, Any], context: Context, _now: datetime | None = None
    ) -> None:
        self._unsub_position = None
        self.manager.send_cover(service, data, context, f"{DOMAIN} drive {self.cover_entity}")

    @callback
    def drive_to(self, position: int, *, respect_rules: bool) -> bool:
        """Drive from the service; with rules, automatic/pause/availability count."""
        if respect_rules:
            sit = self.situation(REASON_SERVICE, dt_util.now(self.tz))
            if not (sit.automatic and not sit.paused and sit.available):
                return False
        self._drive(position, REASON_SERVICE, None)
        return True

    # --- cover state --------------------------------------------------------

    @callback
    def _on_cover_change(self, event: Event) -> None:
        new: State | None = event.data.get("new_state")
        old: State | None = event.data.get("old_state")
        if new is None or old is None:
            return
        if old.state in _UNUSABLE and new.state not in _UNUSABLE:
            if self.state.pop("missed", False):
                self._save()
                if self.cfg["recovery"] != RECOVERY_OFF:
                    # The actuator is back: catch up what it missed
                    self.evaluate(TRIGGER_RECOVERY)
            return
        if new.state in _UNUSABLE or old.state in _UNUSABLE:
            return
        if self._tilt_wait is not None:
            self._check_tilt_wait()
        if new.state not in (CoverState.OPENING, CoverState.CLOSING):
            self._wind_snap()
        if new.attributes.get(ATTR_CURRENT_POSITION) != old.attributes.get(ATTR_CURRENT_POSITION):
            self._position_changed = new.last_updated
        if not self.cfg["position_entity"]:
            if (
                new.state == old.state
                and new.attributes.get(ATTR_CURRENT_POSITION)
                == old.attributes.get(ATTR_CURRENT_POSITION)
                and new.attributes.get(ATTR_CURRENT_TILT_POSITION)
                == old.attributes.get(ATTR_CURRENT_TILT_POSITION)
            ):
                return
        self._check_manual(new.context)
        if new.state not in (CoverState.OPENING, CoverState.CLOSING):
            self._known_position_check()

    def known_position(self, position: float | None) -> str | None:
        """Name of the configured position the cover stands at (open, closed, shading)."""
        if position is None:
            return None
        tol = max(self.cfg["tolerance"], 2)
        for key in ("pos_open", "pos_closed", "pos_shading", "pos_sleep", "pos_night"):
            value = self.cfg[key]
            if value is not None and abs(position - value) <= tol:
                return key
        return None

    def _known_position_check(self) -> None:
        """A manual drive that ends on a known position keeps the automatic on."""
        if not self.cfg["manual_known"] or self.awning:
            return
        override = self.state.get("override")
        last = self.state.get("last") or {}
        if not override or last.get("reason") != REASON_MANUAL:
            return
        since = _parse(override.get("since"))
        if since is None or dt_util.utcnow() - since > timedelta(seconds=self.cfg["drive_time"]):
            return
        if self.known_position(self.current_position()) is None:
            return
        if self._unsub_override:
            self._unsub_override()
            self._unsub_override = None
        self.state["override"] = None
        self._save()
        self._logbook("logbook_manual_known", position=int(round(self.current_position() or 0)))
        self.notify()

    @callback
    def _wind_snap(self) -> None:
        """In a storm with "only open or closed": a cover left in between goes to an end."""
        if self.cfg["wind_mode"] == WIND_POSITION or not self.protections()[WIND]:
            return
        if self._own_drive_running():
            return
        current = self.current_position()
        tol = self.cfg["tolerance"]
        if current is None or current <= tol or current >= 100 - tol:
            return
        self.manager.entry.async_create_background_task(
            self.hass, self._async_wind_snap(), f"{DOMAIN} wind {self.cover_entity}"
        )

    async def _async_wind_snap(self) -> None:
        # After the manual detection of the same state change
        self.evaluate(TRIGGER_PROTECTION, stagger=False)

    @callback
    def _on_position_entity_change(self, event: Event) -> None:
        new: State | None = event.data.get("new_state")
        old: State | None = event.data.get("old_state")
        if new is None or old is None or new.state in _UNUSABLE or old.state in _UNUSABLE:
            return
        if new.state == old.state:
            return
        self._check_manual(new.context)

    def _check_manual(self, context: Context) -> None:
        """Decide if a change came from us or from someone else."""
        current = self.current_position()
        previous, self._seen_position = self._seen_position, current
        if self._detect_from is None or monotonic_time.monotonic() < self._detect_from:
            if context.user_id is None:
                return
        if context.id in self._own_contexts or (
            context.parent_id is not None and context.parent_id in self._own_contexts
        ):
            return
        if self._own_drive_running() and context.user_id is None:
            # Position reports of our own drive after the context expired
            return
        if context.user_id is None and self._own_late_report(current, previous):
            # Late report of a slow cover or actuator on the way to our target
            return
        detail = {
            "by_user": context.user_id is not None,
            "position": current,
            "previous": previous,
            "own_target": self._active_drive[0] if self._active_drive else None,
            "own_start": self._drive_start,
            "seconds_since_own_drive": (
                round(monotonic_time.monotonic() - self._active_drive[1])
                if self._active_drive
                else None
            ),
        }
        _LOGGER.debug("%s: manual drive detected: %s", self.cover_entity, detail)
        if self.state.pop("assumed", None) is not None:
            # Moved by hand: the position by the travel time is no longer known
            self._save()
        self.set_override(dt_util.now(self.tz), detail)

    @callback
    def _on_workday_change(self, _event: Event) -> None:
        self.recalculate()
