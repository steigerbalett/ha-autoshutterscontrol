"""Force, pause, external trigger, party, advent, wiggle, conditions, residents. Part of CoverController."""

from __future__ import annotations

from datetime import datetime, time as dt_time, timedelta
from functools import partial
from typing import TYPE_CHECKING, Any

from homeassistant.const import ATTR_ENTITY_ID, STATE_OFF, STATE_ON
from homeassistant.core import Context, Event, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    condition as ha_condition,
    config_validation as cv,
    script as ha_script,
)
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util
import voluptuous as vol

from ..const import (
    DOMAIN,
    SWITCH_ADVENT,
    SWITCH_HARDWARE_LOCK,
    SWITCH_HOLIDAY,
    SWITCH_MORNING,
    SWITCH_SELF_DEFENSE,
)
from ..engine.arbiter import (
    REASON_MANUAL,
    REASON_TV,
    REASON_WIGGLE,
    TRIGGER_EXTERNAL,
    TRIGGER_FORCE,
    TRIGGER_NIGHT,
    TRIGGER_PRESENCE,
    TRIGGER_RELEASE,
    TRIGGER_RESIDENTS,
    TRIGGER_RESUME,
    TRIGGER_SCHEDULE_DOWN,
    TRIGGER_TV,
    TRIGGER_WAKE,
    tv_position,
)
from ..engine.daynight import DOWN, effective_down, effective_up
from ..engine.period import in_period, parse_day
from ..engine.residents import SLEEPING, presence_allows, self_defense_due
from ..engine.settings import LOCKOUT_HARD, RES_ABSENT, TYPE_AWNING, WINDOW_OPEN, WINDOW_TILTED
from ..engine.special import (
    advent_active,
    parse_alarm,
    presence_now,
    presence_plan,
    trigger_position,
    tv_dark,
    tv_entity_on,
    wake_level,
    wiggle_target,
)
from ..engine.window import lockout_active
from .common import _LOGGER, _UNUSABLE, _iso, _never, _parse

# TV privacy: a TV must be on this long before the cover goes down (checked every minute),
# and an unavailable TV counts as off after this long
TV_CONFIRM = timedelta(seconds=60)
TV_LOST = timedelta(minutes=10)

if TYPE_CHECKING:
    pass

# After the alarm the cover stays open this long at most, unless the day starts before
WAKE_HOLD = timedelta(hours=3)
# Presence simulation: not right after the morning or before the evening drive
PRESENCE_MARGIN = timedelta(hours=1)


class SpecialMixin:
    """Force, pause, external trigger, party, advent, wiggle, conditions, residents."""

    # --- force, pause entity, external trigger ---------------------------------

    def _entity_state(self, entity_id: str | None) -> str | None:
        """State of an entity; the last known one while unavailable."""
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is not None and state.state not in _UNUSABLE:
            self._last_states[entity_id] = state.state
            return state.state
        return self._last_states.get(entity_id)

    def force_kind(self) -> str | None:
        """Active force function (close, open, ventilate, shading) or None."""
        for name in ("close", "open", "ventilate", "shading"):
            if self._entity_state(self.cfg[f"force_{name}"]) == STATE_ON:
                return name
        return None

    @property
    def pause_entity_on(self) -> bool:
        """Pause by the entity of this cover."""
        return self._entity_state(self.cfg["pause_entity"]) == STATE_ON

    def trigger_pos(self) -> int | None:
        """Position of the external trigger, None if not active."""
        return trigger_position(self.cfg, self._entity_state(self.cfg["trigger_entity"]))

    # --- TV privacy ----------------------------------------------------------------

    def tv_on(self, start: bool = False, now: datetime | None = None) -> bool:
        """One of the TV entities is on.

        To start the privacy a TV must be on now and already at the check before
        (on for TV_CONFIRM): a TV that reconnects often reports its old "playing"
        for a moment before "off". Unavailable or unknown never starts it.
        While the privacy holds, unavailable or unknown keeps the last known state
        (a TV reports "off" before it drops off the network, a short network loss
        must not end the privacy; after a restart with nothing known yet: on), but at
        most for TV_LOST.
        """
        now = now or dt_util.utcnow()
        return any(self._tv_entity_on(e, start, now) for e in self.cfg["tv_entities"])

    def _tv_entity_on(self, entity_id: str, start: bool, now: datetime) -> bool:
        domain = entity_id.split(".", 1)[0]
        state = self.hass.states.get(entity_id)
        if state is None:
            self._tv_since.pop(entity_id, None)
            return False
        if state.state in _UNUSABLE:
            if start or now - state.last_changed >= TV_LOST:
                return False
            last = self._last_states.get(entity_id)
            if last is None:
                # Nothing known yet (privacy stored before a restart, the TV integration
                # is still starting): keep it until the TV reports, at most TV_LOST
                return True
            return tv_entity_on(domain, last, self.cfg["tv_power"])
        self._last_states[entity_id] = state.state
        if not tv_entity_on(domain, state.state, self.cfg["tv_power"]):
            self._tv_since.pop(entity_id, None)
            return False
        # On since: a power sensor changes its value all the time, so not its last change
        since = self._tv_since.setdefault(
            entity_id, now if domain == "sensor" else min(now, state.last_changed)
        )
        return not start or now - since >= TV_CONFIRM

    def tv_states(self) -> dict[str, str | None]:
        """State of every TV entity (debug log, diagnostics)."""
        out: dict[str, str | None] = {}
        for entity_id in self.cfg["tv_entities"]:
            state = self.hass.states.get(entity_id)
            out[entity_id] = state.state if state else None
        return out

    @property
    def tv_active(self) -> bool:
        """TV privacy holds the cover at the TV position (stays until the TV is off)."""
        return bool(self.state.get("tv"))

    def mark_tv_kept(self) -> None:
        """TV privacy closed the cover or kept it from opening."""
        if not self.state.get("tv_kept"):
            self.state["tv_kept"] = True
            self._save()

    def tv_return(self) -> bool:
        """The end of TV privacy may open the cover again.

        Only if the privacy closed it (or kept it from opening), and not when it was
        closed further by hand meanwhile.
        """
        if self.tv_active or not self.cfg["tv_return"]:
            return False
        last = self.state.get("last") or {}
        if last.get("reason") == REASON_MANUAL:
            current = self.current_position()
            if current is not None and current < tv_position(self.cfg) - self.cfg["tolerance"]:
                return False
        return bool(self.state.get("tv_kept")) or last.get("reason") == REASON_TV

    @callback
    def check_tv(self, now: datetime | None = None) -> None:
        """Start TV privacy when a TV is on in the dark, end it when the TV is off."""
        want = (
            bool(self.cfg["tv_entities"])
            and not self.awning
            and self.tv_on(start=not self.tv_active, now=now)
            and (
                self.tv_active
                or tv_dark(
                    self.cfg,
                    self.brightness(self.cfg["brightness_sensor"]),
                    self.manager.sun.elevation(now or dt_util.utcnow()),
                )
            )
        )
        if want == self.tv_active:
            return
        if want:
            self.state["tv"] = True
            self.state.pop("tv_kept", None)
        else:
            self.state.pop("tv", None)
        self._save()
        self.debug("tv", active=want, states=self.tv_states())
        self.notify()
        self.evaluate(TRIGGER_TV)

    # --- presence simulation on holiday ---------------------------------------------

    def presence_plan(self, now: datetime) -> list[tuple[datetime, datetime, int]]:
        """Random drives of today (from one hour after the morning to one before the evening drive)."""
        today = now.astimezone(self.tz).date()
        cached = self._presence_plan
        if cached is not None and cached[0] == today:
            return cached[1]
        sched = self.schedule_for(today)
        marks = self.marks_for(today)
        start = effective_up(sched, marks) + PRESENCE_MARGIN
        end = effective_down(sched, marks) - PRESENCE_MARGIN
        seed = self.manager.data["global"].get("seed", 0)
        plan = presence_plan(
            f"{seed}-{self.subentry_id}-{today.isoformat()}-presence",
            start,
            end,
            self.cfg["holiday_sim_drives"],
        )
        self._presence_plan = (today, plan)
        return plan

    def check_presence(self, now: datetime | None = None) -> None:
        """Holiday with presence simulation: drive to the random position of the plan."""
        now = now or dt_util.now(self.tz)
        position = None
        if (
            self.cfg["holiday_simulation"]
            and not self.awning
            and self.manager.switches[SWITCH_HOLIDAY]
        ):
            position = presence_now(self.presence_plan(now), now)
        if position == self.presence:
            return
        self.presence = position
        self.debug("presence", position=position)
        self.notify()
        self.evaluate(TRIGGER_PRESENCE)

    # --- wake-up light --------------------------------------------------------------

    def next_alarm(self, now: datetime) -> datetime | None:
        """Next alarm of the wake entity (phone: sensor *Next alarm*, or an input_datetime)."""
        entity_id = self.cfg["wake_entity"]
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        return parse_alarm(state.state if state else None, now, self.tz)

    def _wake_now(self, now: datetime) -> float | None:
        cfg = self.cfg
        if not cfg["wake_entity"] or self.awning or not self.manager.switches[SWITCH_MORNING]:
            self._wake_hold = None
            return None
        alarm = self.next_alarm(now)
        level = wake_level(now, alarm, cfg["wake_minutes"], cfg["wake_steps"])
        if level is not None and level >= 1 and alarm is not None:
            # The alarm rings: stay open until the day starts (the sensor jumps to the next alarm)
            self._wake_hold = alarm + WAKE_HOLD
        if self._wake_hold is not None:
            if now < self._wake_hold and not self.is_day(now):
                return 1.0
            self._wake_hold = None
        return level

    def check_wake(self, now: datetime | None = None) -> None:
        """Open in steps before the alarm; a new step drives the cover."""
        now = now or dt_util.now(self.tz)
        level = self._wake_now(now)
        if level == self.wake:
            return
        self.wake = level
        self.debug("wake", level=level, alarm=_iso(self.next_alarm(now)))
        self.notify()
        if level is not None:
            self.evaluate(TRIGGER_WAKE)

    @callback
    def _on_special_change(self, event: Event) -> None:
        entity_id = event.data.get("entity_id")
        old_state: State | None = event.data.get("old_state")
        new_state: State | None = event.data.get("new_state")
        if entity_id == self.cfg["pause_entity"]:
            self.notify()
            was_on = old_state is not None and old_state.state == STATE_ON
            if was_on and new_state is not None and new_state.state == STATE_OFF:
                self.evaluate(TRIGGER_RESUME)
            return
        if entity_id in self.cfg["tv_entities"]:
            self.check_tv()
            return
        if entity_id == self.cfg["wake_entity"]:
            self.check_wake()
            return
        force = self.force_kind()
        if force != self._force:
            ended = force is None
            self._force = force
            self.notify()
            if not ended or self.cfg["force_return"]:
                self.evaluate(TRIGGER_FORCE)
            return
        position = self.trigger_pos()
        if position != self._trigger_pos:
            ended = position is None
            self._trigger_pos = position
            self.notify()
            if not ended or self.cfg["trigger_return"]:
                self.evaluate(TRIGGER_EXTERNAL)

    # --- party, advent ------------------------------------------------------------

    @property
    def awning(self) -> bool:
        """The cover is an awning."""
        return self.cfg["cover_type"] == TYPE_AWNING

    def summer_now(self, now: datetime | None = None) -> bool:
        """Summer: the evening drive of this cover does not close."""
        if not self.cfg["summer_no_close"]:
            return False
        start = parse_day(self.cfg["summer_start"])
        end = parse_day(self.cfg["summer_end"])
        if start is None or end is None:
            return False
        day = (now or dt_util.now(self.tz)).astimezone(self.tz).date()
        return in_period(day, start, end)

    def night_stage(self, now: datetime | None = None) -> bool:
        """Second closing stage: night time reached or the night entity is on."""
        if self.cfg["pos_night"] is None:
            return False
        now = now or dt_util.now(self.tz)
        if self.is_day(now):
            return False
        if self._is_on(self.cfg["night_entity"]):
            return True
        start = self.cfg["night_time"]
        if start is None:
            return False
        clock = now.astimezone(self.tz).time()
        noon = dt_time(12, 0)
        if start >= noon:
            return clock >= start or clock < noon
        return start <= clock < noon

    def _check_night(self, now: datetime) -> None:
        night = self.night_stage(now)
        if self._night is not None and night and not self._night:
            self.evaluate(TRIGGER_NIGHT, delayed=True)
        self._night = night

    def _check_close_entity(self, now: datetime) -> None:
        """Close in the evening as soon as an entity turns on (e.g. the light)."""
        entity = self.cfg["close_entity"]
        if not entity or self.awning or not self._is_on(entity):
            return
        start = self.cfg["close_entity_from"]
        if start is not None and now.astimezone(self.tz).time() < start:
            return
        today = now.astimezone(self.tz).date()
        if self.marks_for(today).down is not None or not self.is_day(now):
            return
        sched = self.schedule_for(today)
        if now < effective_up(sched, self.marks_for(today)) + timedelta(hours=1):
            # Not right after the morning drive
            return
        self._set_mark(now, DOWN)
        self._schedule_event(TRIGGER_SCHEDULE_DOWN)

    def advent_now(self, now: datetime | None = None) -> bool:
        """Advent defers the closing of this cover now."""
        if not (self.manager.switches[SWITCH_ADVENT] and self.cfg["advent"]):
            return False
        day = (now or dt_util.now(self.tz)).astimezone(self.tz).date()
        if self.state.get("advent_released") == day.isoformat():
            return False
        return advent_active(self.cfg, day)

    @callback
    def release_advent(self) -> None:
        """Do the closing deferred by advent now (for today)."""
        today = dt_util.now(self.tz).date().isoformat()
        self.state["advent_released"] = today
        self._save()
        self.evaluate(TRIGGER_RELEASE)

    # --- wiggle, hardware lock --------------------------------------------------

    @callback
    def wiggle(self) -> bool:
        """Move a little and back (function check)."""
        current = self.current_position()
        if current is None or not self.available or self._unsub_wiggle:
            return False
        self._drive(wiggle_target(self.cfg, current), REASON_WIGGLE, None)
        self._unsub_wiggle = async_call_later(
            self.hass,
            self.cfg["wiggle_wait"],
            partial(self._wiggle_back, int(round(current))),
        )
        return True

    @callback
    def _wiggle_back(self, position: int, _now: datetime) -> None:
        self._unsub_wiggle = None
        self._drive(position, REASON_WIGGLE, None)

    @callback
    def apply_hardware_lock(self) -> None:
        """Hard lock-out: lock the actuator while the door is open."""
        entity = self.cfg["lockout_entity"]
        if self.cfg["lockout"] != LOCKOUT_HARD or not (entity or "lockout" in self._actions):
            return
        want = self.manager.switches[SWITCH_HARDWARE_LOCK] and lockout_active(
            self.cfg, self.window_state
        )
        if self.state.get("hardware_lock", False) == want:
            return
        self.state["hardware_lock"] = want
        self._save()
        # e.g. Homematic inhibit / blocked / protection (ASC_LockOut_Cmd)
        self.run_action("lockout", {"locked": want})
        if not entity:
            return
        domain = entity.split(".", 1)[0]
        if domain == "lock":
            service = "lock" if want else "unlock"
        else:
            service = "turn_on" if want else "turn_off"
        self.hass.async_create_task(
            self.hass.services.async_call(
                domain, service, {ATTR_ENTITY_ID: entity}, blocking=False
            ),
            f"{DOMAIN} hardware lock {entity}",
        )

    # --- extra conditions and actions -------------------------------------------

    async def async_compile(self) -> None:
        """Prepare the extra conditions and actions of this cover."""
        conditions: dict[str, list[Any]] = {}
        actions: dict[str, Any] = {}
        for name in ("all", "open", "close", "ventilate", "shading"):
            config = self.cfg[f"condition_{name}"]
            if not config:
                continue
            try:
                validated = await ha_condition.async_validate_conditions_config(
                    self.hass, cv.CONDITIONS_SCHEMA(list(config))
                )
                conditions[name] = [
                    await ha_condition.async_from_config(self.hass, c) for c in validated
                ]
            except (HomeAssistantError, vol.Invalid) as err:
                _LOGGER.warning("%s: extra condition %s invalid: %s", self.name, name, err)
                conditions[name] = [_never]
        for name in ("drive", "manual", "override_end", "rain_window", "lockout"):
            config = self.cfg[f"action_{name}"]
            if not config:
                continue
            try:
                validated = await ha_script.async_validate_actions_config(
                    self.hass, cv.SCRIPT_SCHEMA(list(config))
                )
            except (HomeAssistantError, vol.Invalid) as err:
                _LOGGER.warning("%s: extra action %s invalid: %s", self.name, name, err)
                continue
            actions[name] = ha_script.Script(
                self.hass,
                validated,
                f"ASC {self.name} {name}",
                DOMAIN,
                # Lock and unlock one after the other: in parallel, a quick door
                # open/close could end with the unlock done before the lock
                script_mode=(
                    ha_script.SCRIPT_MODE_QUEUED
                    if name == "lockout"
                    else ha_script.SCRIPT_MODE_PARALLEL
                ),
                max_runs=10,
            )
        self._conditions = conditions
        self._actions = actions

    def condition_ok(self, name: str, variables: dict[str, Any]) -> bool:
        """Extra condition of a drive kind (True if not set)."""
        checks = self._conditions.get(name)
        if not checks:
            return True
        try:
            return all(bool(check(self.hass, variables)) for check in checks)
        except HomeAssistantError as err:
            _LOGGER.debug("%s: condition %s failed: %s", self.name, name, err)
            return False

    @callback
    def stop_actions(self) -> None:
        """Stop extra actions that still run (unload, Home Assistant stops)."""
        for name, action in self._actions.items():
            if action.is_running:
                self.hass.async_create_task(action.async_stop(), f"{DOMAIN} stop action {name}")

    def run_action(
        self, name: str, variables: dict[str, Any], context: Context | None = None
    ) -> None:
        """Run an extra action in the background."""
        action = self._actions.get(name)
        if action is None:
            return
        variables = {"cover": self.cover_entity, "name": self.name, **variables}
        # Without a context the script logs a warning at every run
        context = context or Context()
        # In the background: an action may wait (delay, wait_for_trigger) and must
        # not hold up the start or the stop of Home Assistant
        self.hass.async_create_background_task(
            action.async_run(variables, context=context), f"{DOMAIN} action {name}"
        )

    # --- residents and self defense -------------------------------------------

    def house_status(self, now: datetime | None = None) -> str | None:
        """House status from the (inherited) house sources."""
        return self.manager.residents(
            self.cfg["residents_house"], self.cfg, now or dt_util.utcnow()
        )

    def room_status(self, now: datetime | None = None) -> str | None:
        """Room status from the room sources of this cover."""
        if not self.cfg["residents_room"]:
            return None
        return self.manager.residents(self.cfg["residents_room"], self.cfg, now or dt_util.utcnow())

    def resident_status(self, now: datetime | None = None) -> str | None:
        """Status for this cover: the room if it has sources, otherwise the house."""
        if self.cfg["residents_room"]:
            return self.room_status(now)
        return self.house_status(now)

    def self_defense_active(self, now: datetime | None = None) -> bool:
        """Close because nobody is at home (with an open window, or always)."""
        if not self.manager.switches[SWITCH_SELF_DEFENSE]:
            return False
        now = now or dt_util.utcnow()
        absent_since = _parse(self.state.get("absent_since"))
        if not self_defense_due(self.cfg, self.house_status(now), absent_since, now):
            return False
        return self.cfg["self_defense_all"] or self.window_state in (WINDOW_OPEN, WINDOW_TILTED)

    def _residents_key(self, now: datetime) -> tuple:
        house = self.house_status(now)
        return (
            self.resident_status(now) in SLEEPING,
            self.self_defense_active(now),
            presence_allows(self.cfg["presence_up"], house),
            presence_allows(self.cfg["presence_down"], house),
        )

    @callback
    def _check_residents(self, now: datetime) -> None:
        """React to a change of sleep, self defense or presence modes."""
        house = self.house_status(now)
        if house == RES_ABSENT:
            if not self.state.get("absent_since"):
                self.state["absent_since"] = _iso(now)
                self._save()
        elif self.state.pop("absent_since", None):
            self._save()
        key = self._residents_key(now)
        old = self._res_key
        self._res_key = key
        if old is None or key == old:
            return
        self.notify()
        woke = old[0] and not key[0]
        if woke and not self.cfg["wake_open"] and key[1] == old[1]:
            return
        self.evaluate(TRIGGER_RESIDENTS)

    @callback
    def _on_residents_change(self, _event: Event) -> None:
        self.tick()
        self.notify()
