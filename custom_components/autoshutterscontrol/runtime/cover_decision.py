"""Which position the cover should have now, and why. Part of CoverController."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict
from datetime import datetime, timedelta
from functools import partial
import random
from typing import TYPE_CHECKING, Any

from homeassistant.core import callback
from homeassistant.helpers.event import async_track_point_in_time
from homeassistant.util import dt as dt_util

from ..const import (
    EVENT_RAIN_WINDOW,
    SWITCH_AUTOMATIC,
    SWITCH_COMFORT,
    SWITCH_EVENING,
    SWITCH_MORNING,
    SWITCH_PARTY,
    SWITCH_PAUSE,
    SWITCH_SHADING,
)
from ..engine.arbiter import (
    BLOCK_AT_TARGET,
    BLOCK_DIRECTION,
    BLOCK_GUEST,
    BLOCK_LOCKOUT,
    BLOCK_QUIET,
    BLOCK_UNAVAILABLE,
    REASON_RAIN_RETURN,
    REASON_RAIN_WINDOW,
    TEMPORARY_REASONS,
    TRIGGER_APPLY_TARGET,
    TRIGGER_TV,
    Decision,
    Situation,
    awning_wishes,
    build_wishes,
    decide,
)
from ..engine.protection import FROST, HAIL, RAIN, WIND
from ..engine.residents import SLEEPING, presence_allows
from ..engine.settings import (
    GUEST_MANUAL,
    GUEST_NO_SCHEDULE,
    KIND_CLOSE,
    KIND_OPEN,
    KIND_SHADING,
    KIND_VENTILATE,
    LOCK_HOLD,
    LOCKOUT_HARD,
    RETURN_PREVIOUS,
)
from ..engine.shading import Configured, Inputs
from ..engine.window import window_position
from .common import (
    _INTERVAL_FREE_SOURCES,
    _INTERVAL_FREE_TRIGGERS,
    _LOGGER,
    _SHADING_REASONS,
    _URGENT_SOURCES,
    RAIN_RETURN_BLOCKS,
    SOLAR_GAIN_HYSTERESIS,
    _plain,
)
from .notify import NOTIFY_RAIN

if TYPE_CHECKING:
    pass


class DecisionMixin:
    """Which position the cover should have now, and why."""

    # --- decisions ----------------------------------------------------------

    @staticmethod
    def _before(when: datetime | None, minutes: int, now: datetime) -> bool:
        """Within ``minutes`` before a scheduled drive."""
        return (
            bool(minutes) and when is not None and when - timedelta(minutes=minutes) <= now < when
        )

    def situation(self, trigger: str, now: datetime) -> Situation:
        """Collect the inputs of the arbiter."""
        variables = {"cover": self.cover_entity, "trigger": trigger}
        frost = self._frost_now(now)
        return Situation(
            trigger=trigger,
            automatic=self.manager.switches[SWITCH_AUTOMATIC] and self.switches[SWITCH_AUTOMATIC],
            paused=self.manager.switches[SWITCH_PAUSE]
            or self.switches[SWITCH_PAUSE]
            or self.pause_entity_on,
            available=self.available,
            moving=self.moving and not self._own_drive_running(),
            current_position=self.current_position(),
            override_active=self.override_active,
            done_today=self.done_today(now),
            lockout=self.lockout_now,
            lockout_hard=self.cfg["lockout"] == LOCKOUT_HARD,
            frost_block=frost[0],
            frost_soft=frost[1],
            party=self.manager.switches[SWITCH_PARTY] and self.cfg["party"],
            advent=self.advent_now(now),
            condition_all=self.condition_ok("all", variables),
            blocked_kinds=frozenset(
                kind
                for kind, name in (
                    (KIND_OPEN, "open"),
                    (KIND_CLOSE, "close"),
                    (KIND_VENTILATE, "ventilate"),
                    (KIND_SHADING, "shading"),
                )
                if not self.condition_ok(name, variables)
            ),
            after_temporary=(self.state.get("last") or {}).get("reason") in TEMPORARY_REASONS,
            quiet=self.quiet_now(now),
            guest_manual=self.cfg["guest_mode"] == GUEST_MANUAL and self.guest_present(),
            lock_hold=self.lock == LOCK_HOLD,
            shading_from=self._shading_from(),
            summer=self.summer_now(now),
            before_up=self._before(self.next_up, self.cfg["block_before_up"], now),
            before_down=self._before(self.next_down, self.cfg["block_before_down"], now),
            awning=self.awning,
            tv_return=self.tv_return(),
        )

    def _shading_from(self) -> float | None:
        last = self.state.get("last") or {}
        if last.get("reason") in _SHADING_REASONS:
            return last.get("position")
        return None

    def target(self, trigger: str = TRIGGER_APPLY_TARGET) -> Decision:
        """Decide without driving (target state)."""
        now = dt_util.now(self.tz)
        situation = self.situation(trigger, now)
        house = self.house_status(now)
        shaded, heat = self.shaded(now)
        hot = self.hot_day(now)
        guest = self.guest_present()
        guest_mode = self.cfg["guest_mode"] if guest else None
        if (
            guest_mode not in (None, GUEST_MANUAL)
            and (situation.current_position or 0) < self.cfg["pos_shading"]
        ):
            # A guest sleeps: shading does not open the cover either
            shaded = heat = hot = False
        glare = self.glare_active and self.manager.switches[SWITCH_SHADING]
        if (
            guest_mode not in (None, GUEST_MANUAL)
            and (situation.current_position or 0) < self.cfg["pos_glare"]
        ):
            glare = False
        protections = self.protections()
        if self.awning:
            wishes = awning_wishes(
                self.cfg,
                is_day=self.is_day(now),
                shaded=shaded and self.manager.switches[SWITCH_SHADING],
                heat=heat and self.manager.switches[SWITCH_SHADING],
                glare=glare,
                force=self.force_kind(),
                wind=protections[WIND],
                rain=protections[RAIN],
                hail=protections[HAIL],
                frost=protections[FROST],
                emergency=self.manager.emergency,
                panic=self.manager.panic,
                lock=self.lock,
                trigger_pos=self.trigger_pos(),
            )
        else:
            wishes = self._shutter_wishes(trigger, now, situation, shaded, heat, hot, glare, house)
        return self._finish_target(situation, wishes, house, shaded, heat, guest)

    def _shutter_wishes(self, trigger, now, situation, shaded, heat, hot, glare, house):
        guest = self.guest_present()
        guest_mode = self.cfg["guest_mode"] if guest else None
        build = partial(
            build_wishes,
            self.cfg,
            trigger=trigger,
            is_day=self.is_day(now),
            privacy_phase=self.privacy_phase(now),
            window=window_position(
                self.cfg, self.window_state, self.manager.switches[SWITCH_COMFORT]
            ),
            current=situation.current_position,
            morning_enabled=self.manager.switches[SWITCH_MORNING]
            and presence_allows(self.cfg["presence_up"], house)
            and guest_mode in (None, GUEST_MANUAL),
            evening_enabled=self.manager.switches[SWITCH_EVENING]
            and presence_allows(self.cfg["presence_down"], house)
            and guest_mode != GUEST_NO_SCHEDULE,
            sleeping=self.resident_status(now) in SLEEPING,
            self_defense=self.self_defense_active(now),
            shaded=shaded and self.manager.switches[SWITCH_SHADING],
            heat=heat and self.manager.switches[SWITCH_SHADING],
            shading_alt=bool(self._is_on(self.cfg["shading_alt_entity"])),
            hot_day=hot,
            force=self.force_kind(),
            lockout=situation.lockout,
            tv=self.tv_active,
            wake=self.wake,
            presence=self.presence,
            trigger_pos=self.trigger_pos(),
            glare=glare,
            depth=self.depth,
            lock=self.lock,
            temp_limit=self.temp_limit,
            emergency=self.manager.emergency,
            panic=self.manager.panic,
            night_stage=self.night_stage(now),
            solar_gain=self.solar_gain,
            rain_window_half=self.rain_window_half(),
            **{k: v for k, v in self.protections().items() if k != FROST},
        )
        wishes = build()
        own = next((w.position for w in wishes if w.source == "shading"), None)
        self._set_shade_own(own)
        group = self.manager.group_shading(self.cfg["shading_group"])
        if own is not None and group is not None and group < own:
            # Same height as the other covers of the group
            wishes = build(group=group)
        return wishes

    @property
    def solar_gain(self) -> bool:
        """The winter sun warms the room: the cover stays open."""
        return self._gain

    @property
    def shade_own(self) -> int | None:
        """Own shading position (before the group), None while not shading."""
        return self._shade_own

    def _set_shade_own(self, own: int | None) -> None:
        if own == self._shade_own:
            return
        self._shade_own = own
        if self.cfg["shading_group"]:
            self.manager.group_changed(self.cfg["shading_group"], self)

    def _solar_gain_tick(
        self, now: datetime, inputs: Inputs, configured: Configured, scfg: Mapping[str, Any]
    ) -> bool:
        """Winter sun: sun on the window, bright, winter and the room not warm yet."""
        cfg = self.cfg
        active = self._gain
        if not (cfg["solar_gain"] and self.manager.winter and self.is_day(now)):
            return False
        if not self._sun_on_window(inputs):
            return False
        if configured.brightness:
            if inputs.brightness is None:
                return active
            limit = scfg["shading_brightness_end"] if active else scfg["shading_brightness_start"]
            if inputs.brightness < limit:
                return False
        elif not self.manager.sunny(cfg):
            return False
        limit = cfg["solar_gain_temp_in"] + (SOLAR_GAIN_HYSTERESIS if active else 0)
        return inputs.temp_in is None or inputs.temp_in < limit

    def _finish_target(self, situation, wishes, house, shaded, heat, guest) -> Decision:
        now = dt_util.now(self.tz)
        # What would apply without water protection (for the return after the rain)
        base = next(
            (w for w in sorted(wishes, key=lambda w: w.priority) if w.source != "rain_window"),
            None,
        )
        self._base = None if base is None else [base.source, base.kind, base.position]
        self._inputs = {
            "situation": _plain(asdict(situation)),
            "wishes": [_plain(asdict(w)) for w in wishes],
            "house_status": house,
            "resident_status": self.resident_status(now),
            "window": self.window_state,
            "shading_state": self.shading_state,
            "shaded": shaded,
            "heat": heat,
            "hot_day": self._hot,
            "guest": guest,
            "glare": self.glare_active,
            "depth": self.depth,
            "group": self.manager.group_shading(self.cfg["shading_group"]),
            "solar_gain": self._gain,
            "look_through": self.look_through(now),
            "lock": self.lock,
            "temp_limit": self.temp_limit,
            "quiet": situation.quiet,
            "simulation": self.simulation,
            "protections": self.protections(),
            "force": self.force_kind(),
            "trigger_position": self.trigger_pos(),
        }
        return decide(self.cfg, situation, wishes)

    @callback
    def evaluate(self, trigger: str, *, delayed: bool = False, stagger: bool = True) -> Decision:
        """Ask the arbiter and drive if it says so."""
        decision = self._rain_return(self.target(trigger))
        self._record(decision)
        if self.manager.debug.enabled:
            self.debug(
                "decision",
                **decision.as_dict(),
                current=self.current_position(),
                window=self.window_state,
                protections=[k for k, v in self.protections().items() if v],
                override=self.override_active,
            )
        if decision.blocked_by == BLOCK_UNAVAILABLE and decision.position is not None:
            # Remember for catching up when the cover is back
            if not self.state.get("missed"):
                self.state["missed"] = True
                self._save()
        self._log_skipped(decision)
        if (
            decision.source == "tv"
            and trigger != TRIGGER_TV
            and decision.blocked_by in (BLOCK_AT_TARGET, BLOCK_DIRECTION)
        ):
            # Another function would have opened now: made up for when the TV is off
            self.mark_tv_kept()
        if decision.reason == REASON_RAIN_WINDOW:
            if not self._rain_window_notified:
                self._rain_window_notified = True
                data = {
                    "entity_id": self.cover_entity,
                    "name": self.name,
                    "window": self.window_state,
                    "position": decision.position,
                    "driven": decision.drive,
                    "blocked_by": decision.blocked_by,
                }
                self.hass.bus.async_fire(EVENT_RAIN_WINDOW, data)
                self.run_action("rain_window", data)
                self.manager.notifier.send(
                    NOTIFY_RAIN, subentry_id=self.subentry_id, name=self.name
                )
                self._rain_notice = True
        else:
            self._rain_window_notified = False
        if decision.blocked_by == BLOCK_LOCKOUT:
            # Drive again when the door is closed
            self.state["lockout_deferred"] = True
        if not decision.drive:
            _LOGGER.debug("%s: %s not driven (%s)", self.cover_entity, trigger, decision.blocked_by)
            if decision.blocked_by == BLOCK_AT_TARGET:
                tilt = self.tilt_for_reason(decision.reason)
                if tilt is not None:
                    self._tilt_only(tilt, decision.reason)
            self.notify()
            return decision
        wait = self._interval_wait(trigger, decision)
        if wait > 0:
            # Motor protection: not again before the minimum interval has passed
            self._cancel_delay()
            self._unsub_delay = async_track_point_in_time(
                self.hass,
                partial(self._delayed, trigger),
                dt_util.utcnow() + timedelta(seconds=wait),
            )
            self.notify()
            return decision
        delay = 0.0
        if delayed:
            delay = self.cfg["delay_fixed"] + random.uniform(0, self.cfg["delay_random"])
        if stagger and decision.source not in _URGENT_SOURCES:
            # Covers due at the same time start one after the other
            delay += self.manager.stagger(delay)
        if delay > 0:
            self._cancel_delay()
            self._unsub_delay = async_track_point_in_time(
                self.hass,
                partial(self._delayed, trigger),
                dt_util.utcnow() + timedelta(seconds=delay),
            )
            self.notify()
            return decision
        if decision.source == "tv":
            self.mark_tv_kept()
        self._drive(decision.position, decision.reason, trigger, decision.source)  # type: ignore[arg-type]
        return decision

    def _interval_wait(self, trigger: str, decision: Decision) -> float:
        """Seconds until an automatic drive may follow the last drive (0: now)."""
        minutes = self.cfg["drive_min_interval"]
        if (
            not minutes
            or self._last_drive_at is None
            or trigger in _INTERVAL_FREE_TRIGGERS
            or decision.source in _INTERVAL_FREE_SOURCES
        ):
            return 0.0
        due = self._last_drive_at + timedelta(minutes=minutes)
        return max(0.0, (due - dt_util.utcnow()).total_seconds())

    def interval_until(self) -> datetime | None:
        """End of the minimum interval while an automatic drive waits for it."""
        if self._unsub_delay is None or not self.cfg["drive_min_interval"]:
            return None
        if self._last_drive_at is None:
            return None
        due = self._last_drive_at + timedelta(minutes=self.cfg["drive_min_interval"])
        return due if due > dt_util.utcnow() else None

    def _rain_return(self, decision: Decision) -> Decision:
        """Water protection ended: back to the position before it.

        Only while the same target applies as when the rain started (same
        function, same position, same manual override); otherwise the current
        target wins.
        """
        if decision.source == "rain_window" or decision.blocked_by in (BLOCK_QUIET, BLOCK_GUEST):
            # In the quiet hours (or with a guest) the return waits for their end
            return decision
        stored = self.state.pop("rain_return", None)
        if stored is None:
            return decision
        self._save()
        previous = stored.get("previous")
        if (
            self.cfg["rain_window_return"] != RETURN_PREVIOUS
            or previous is None
            or stored.get("base") != self._base
            or stored.get("override") != self.override_active
            or decision.blocked_by not in RAIN_RETURN_BLOCKS
        ):
            return decision
        previous = int(round(previous))
        current = self.current_position()
        tol = self.cfg["tolerance"]
        if current is not None and previous < current - tol and self.lockout_now:
            # Never down while the door is open
            return decision
        at_target = current is not None and abs(current - previous) <= tol
        return Decision(
            trigger=decision.trigger,
            drive=not at_target,
            kind=KIND_OPEN if current is None or previous > current else KIND_CLOSE,
            position=previous,
            reason=REASON_RAIN_RETURN,
            source="rain_return",
            blocked_by=BLOCK_AT_TARGET if at_target else None,
        )

    def _cancel_delay(self) -> None:
        if self._unsub_delay:
            self._unsub_delay()
            self._unsub_delay = None

    @callback
    def _delayed(self, trigger: str, _now: datetime) -> None:
        self._unsub_delay = None
        # Check again: something may have changed while waiting
        self.evaluate(trigger, delayed=False, stagger=False)

    def _record(self, decision: Decision) -> None:
        self.last_decision = decision
        entry = decision.as_dict()
        entry["time"] = dt_util.utcnow().isoformat()
        entry["position_now"] = self.current_position()
        entry["override"] = self.override_active
        entry["inputs"] = self._inputs
        self.decisions.append(entry)
