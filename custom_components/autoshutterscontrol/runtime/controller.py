"""One controller per cover: life cycle, helpers and the parts from the mixins."""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from datetime import date, datetime, timedelta
import time as monotonic_time
from typing import TYPE_CHECKING, Any

from homeassistant.const import STATE_OFF, STATE_ON
from homeassistant.core import CALLBACK_TYPE, Context, Event, HomeAssistant, callback
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import async_call_later, async_track_state_change_event
from homeassistant.helpers.start import async_at_started
from homeassistant.util import dt as dt_util

from ..const import (
    CONF_PROFILE_SWITCH,
    COVER_SWITCHES,
    DECISION_HISTORY,
    DOMAIN,
    SIGNAL_CONFIG_UPDATE,
    SIGNAL_COVER_UPDATE,
    SWITCH_GUEST,
    SWITCH_PAUSE,
    SWITCH_WEEKEND_TIMES,
)
from ..engine.arbiter import TRIGGER_PROFILE, TRIGGER_RECOVERY, TRIGGER_RESUME, Decision
from ..engine.checks import check as check_settings
from ..engine.daynight import DOWN, UP, DayMarks, is_day as daynight_is_day, privacy_phase
from ..engine.resolve import ResolvedConfig
from ..engine.schedule import DaySchedule, day_schedule, default_workday
from ..engine.settings import (
    ENTITIES,
    ENTITY,
    MODE_SCHEDULE,
    RECOVERY_ALWAYS,
    RECOVERY_OFF,
    SETTINGS,
    WINDOWS_CALENDAR,
)
from .common import (
    _LOGGER,
    RECOVERY_WAIT,
    STARTUP_GRACE,
    _entities,
    _iso,
    _parse,
    entity_time,
    schedule_time,
)

if TYPE_CHECKING:
    from .manager import AscManager
from .cover_decision import DecisionMixin
from .cover_drive import DriveMixin
from .cover_overview import OverviewMixin
from .cover_protection import ProtectionMixin
from .cover_schedule import ScheduleMixin
from .cover_shading import ShadingMixin
from .cover_special import SpecialMixin
from .cover_window import WindowMixin


class CoverController(
    ScheduleMixin,
    ProtectionMixin,
    SpecialMixin,
    ShadingMixin,
    DecisionMixin,
    DriveMixin,
    WindowMixin,
    OverviewMixin,
):
    """Controls one cover."""

    def __init__(
        self,
        manager: AscManager,
        subentry_id: str,
        cover_entity: str,
        name: str,
        state: dict[str, Any],
    ) -> None:
        self.manager = manager
        self.hass = manager.hass
        self.subentry_id = subentry_id
        self.cover_entity = cover_entity
        self.name = name
        self.state = state
        state.setdefault("switches", dict(COVER_SWITCHES))
        for key, value in COVER_SWITCHES.items():
            state["switches"].setdefault(key, value)
        self._profile: str | None = manager.active_profile(subentry_id)
        self._sub_data: Mapping[str, Any] = manager.entry.subentries[subentry_id].data
        self.cfg: ResolvedConfig = manager.resolve_cover(subentry_id)
        self.next_up: datetime | None = None
        self.next_down: datetime | None = None
        self.next_privacy: datetime | None = None
        self.last_decision: Decision | None = None
        self.decisions: deque[dict[str, Any]] = deque(maxlen=DECISION_HISTORY)
        self._own_contexts: deque[str] = deque(maxlen=20)
        self._active_drive: tuple[int, float] | None = None
        # Position when our last drive started, and the last position seen
        self._drive_start: float | None = None
        self._seen_position: float | None = None
        self._unsub_listeners: list[CALLBACK_TYPE] = []
        self._unsub_up: CALLBACK_TYPE | None = None
        self._unsub_down: CALLBACK_TYPE | None = None
        self._unsub_override: CALLBACK_TYPE | None = None
        self._unsub_delay: CALLBACK_TYPE | None = None
        self._unsub_started: CALLBACK_TYPE | None = None
        # Manual drives are only detected some time after Home Assistant started,
        # because many covers report their restored state again during startup.
        self._detect_from: float | None = None
        self.window_state: str | None = None
        # Last change of the position (overview)
        self._position_changed: datetime | None = None
        self._unsub_window_delay: CALLBACK_TYPE | None = None
        self._unsub_privacy: CALLBACK_TYPE | None = None
        self._light_since: dict[str, datetime | None] = {UP: None, DOWN: None}
        self._calendar: dict[date, dict[str, tuple]] = {}
        self._calendar_task: Any = None
        # Days with a holiday event (drive like the weekend)
        self._holidays: set[date] = set()
        self._holiday_task: Any = None
        self._schedule_task: Any = None
        # Last drive sent by ASC (for the minimum interval between automatic drives)
        self._last_drive_at: datetime | None = None
        self._res_key: tuple | None = None
        self._brightness: deque[tuple[datetime, float]] = deque(maxlen=120)
        self._tilt_wait: tuple[int, int, Context] | None = None
        self._unsub_tilt: CALLBACK_TYPE | None = None
        self._unsub_position: CALLBACK_TYPE | None = None
        self._unsub_wiggle: CALLBACK_TYPE | None = None
        # Last usable state of force / pause / trigger entities
        self._last_states: dict[str, str] = {}
        # TV privacy: since when each TV entity is on
        self._tv_since: dict[str, datetime] = {}
        self._force: str | None = None
        self._trigger_pos: int | None = None
        self._frost_effect: tuple[bool, bool] = (False, False)
        self._rain_window_notified = False
        self._base: list[Any] | None = None
        self._conditions: dict[str, list[Any]] = {}
        self._actions: dict[str, Any] = {}
        self._unsub_recovery: CALLBACK_TYPE | None = None
        self._inputs: dict[str, Any] = {}
        # Wake-up light: share of the way open (0..1) and until when it stays open after the alarm
        self.wake: float | None = None
        # Presence simulation on holiday: position now, and the plan of the day
        self.presence: int | None = None
        self._presence_plan: tuple[date, list[tuple[datetime, datetime, int]]] | None = None
        # A message about rain at the open window is shown (removed when the rain protection ends)
        self._rain_notice = False
        self._wake_hold: datetime | None = None
        self._last_logged: tuple | None = None
        self._issues: set[str] = set()
        self._hot = False
        self._smart: bool | None = None
        self._unsub_stop: CALLBACK_TYPE | None = None
        self._gain = False
        self._shade_own: int | None = None
        self._quiet: bool | None = None
        self._sun_cache: tuple[Any, bool] | None = None
        self._guest = False
        # Shading by the depth of the sun: (since, position)
        self._depth: tuple[datetime, int | None] | None = None
        self._unsub_check: CALLBACK_TYPE | None = None
        self._unsub_lock: CALLBACK_TYPE | None = None
        self._unsub_later: CALLBACK_TYPE | None = None
        # Window contacts that report nothing (unavailable, unknown, missing)
        self.contacts_missing: list[str] = []
        self._unsub_contact_issue: CALLBACK_TYPE | None = None
        self._night: bool | None = None

    # --- life cycle ---------------------------------------------------------

    @callback
    def async_start(self) -> None:
        """Subscribe and schedule."""
        self._subscribe()
        self._restore_override()
        self.window_state = self._read_window()
        self.recalculate()
        self._res_key = self._residents_key(dt_util.utcnow())
        self._force = self.force_kind()
        self._trigger_pos = self.trigger_pos()
        self._guest = self.guest_present()
        self._protection_tick(dt_util.utcnow(), evaluate=False)
        self._restore_lock()
        # TV privacy stored before the restart: still a TV on?
        self.check_tv()
        self.check_wake()
        self.debug(
            "start",
            window=self.window_state,
            position=self.current_position(),
            protect=self.state.get("protect"),
            override=self.state.get("override"),
        )
        self._unsub_started = async_at_started(self.hass, self._on_started)

    @callback
    def async_stop(self) -> None:
        """Cancel everything."""
        self._unsubscribe()
        self.stop_actions()
        for name in (
            "_unsub_up",
            "_unsub_down",
            "_unsub_override",
            "_unsub_delay",
            "_unsub_started",
            "_unsub_window_delay",
            "_unsub_privacy",
            "_unsub_tilt",
            "_unsub_position",
            "_unsub_wiggle",
            "_unsub_recovery",
            "_unsub_check",
            "_unsub_lock",
            "_unsub_later",
            "_unsub_contact_issue",
            "_unsub_stop",
        ):
            unsub = getattr(self, name)
            if unsub:
                unsub()
                setattr(self, name, None)

    @callback
    def _on_profile_switch(self, _event: Event) -> None:
        self.check_profile()

    @callback
    def check_profile(self) -> None:
        """Switch to the profile that applies now (entity or period)."""
        profile = self.manager.active_profile(self.subentry_id)
        if profile == self.profile:
            return
        _LOGGER.debug("%s: profile switched to %s", self.cover_entity, profile)
        self.async_reconfigure(self.cover_entity)
        self.manager.entry.async_create_background_task(
            self.hass, self._after_profile_switch(), f"{DOMAIN} profile {self.cover_entity}"
        )

    async def _after_profile_switch(self) -> None:
        await self.async_compile()
        self.evaluate(TRIGGER_PROFILE)

    @property
    def profile(self) -> str | None:
        """Profile in use (subentry id)."""
        return self._profile

    @property
    def profile_name(self) -> str | None:
        """Title of the profile in use."""
        sub = self.manager.entry.subentries.get(self._profile or "")
        return sub.title if sub is not None else None

    @property
    def sub_data(self) -> Mapping[str, Any]:
        """The subentry data the controller was set up with."""
        return self._sub_data

    def profile_unchanged(self) -> bool:
        """The active profile is still the one the settings were made with."""
        return self._profile == self.manager.active_profile(self.subentry_id)

    @callback
    def async_reconfigure(self, cover_entity: str) -> None:
        """Settings changed."""
        self._profile = self.manager.active_profile(self.subentry_id)
        self._sub_data = self.manager.entry.subentries[self.subentry_id].data
        self.cover_entity = cover_entity
        self.cfg = self.manager.resolve_cover(self.subentry_id)
        self._unsubscribe()
        self._subscribe()
        self._check_cover_exists(None)
        self._calendar.clear()
        self._presence_plan = None
        self._holidays = set()
        self.window_state = self._read_window()
        self._refresh_holidays(force=True)
        self._refresh_schedule(force=True)
        self.recalculate()
        self._res_key = self._residents_key(dt_util.utcnow())
        self._force = self.force_kind()
        self._trigger_pos = self.trigger_pos()
        self.apply_hardware_lock()
        self.check_tv()
        self.check_wake()
        if self._detect_from is not None:
            self.check_config()
        async_dispatcher_send(self.hass, SIGNAL_CONFIG_UPDATE.format(self.subentry_id))

    def _subscribe(self) -> None:
        self._unsub_listeners.append(
            async_track_state_change_event(self.hass, [self.cover_entity], self._on_cover_change)
        )
        sensors = [
            e for e in (self.cfg["workday_sensor"], self.cfg["workday_tomorrow_sensor"]) if e
        ]
        if sensors:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, sensors, self._on_workday_change)
            )
        if self.cfg["position_entity"]:
            self._unsub_listeners.append(
                async_track_state_change_event(
                    self.hass, [self.cfg["position_entity"]], self._on_position_entity_change
                )
            )
        windows = [
            *self.cfg["window_open_sensor"],
            *self.cfg["window_tilted_sensor"],
            *self.cfg["window_state_sensor"],
        ]
        if windows:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, windows, self._on_window_change)
            )
        light = [*self.cfg["brightness_sensor"]]
        if self.cfg["elevation_sensor"]:
            light.append(self.cfg["elevation_sensor"])
        if light:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, light, self._on_light_change)
            )
        residents = [*self.cfg["residents_house"], *self.cfg["residents_room"]]
        if residents:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, residents, self._on_residents_change)
            )
        special = [
            e
            for e in (
                self.cfg["force_close"],
                self.cfg["force_open"],
                self.cfg["force_ventilate"],
                self.cfg["force_shading"],
                self.cfg["pause_entity"],
                self.cfg["trigger_entity"],
                *self.cfg["tv_entities"],
                self.cfg["wake_entity"],
            )
            if e
        ]
        if special:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, special, self._on_special_change)
            )
        weather = [
            e
            for e in (
                self.cfg["rain_sensor"],
                self.cfg["wind_sensor"],
                self.cfg["outdoor_temperature_sensor"],
            )
            if e
        ]
        if weather:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, weather, self._on_weather_change)
            )
        switch = self.manager.entry.subentries[self.subentry_id].data.get(CONF_PROFILE_SWITCH)
        if switch:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, [switch], self._on_profile_switch)
            )
        if self.cfg["shading_alt_entity"]:
            self._unsub_listeners.append(
                async_track_state_change_event(
                    self.hass, [self.cfg["shading_alt_entity"]], self._on_shading_alt_change
                )
            )
        times = [
            e
            for e in (
                self.cfg["up_time_entity"],
                self.cfg["down_time_entity"],
                self.cfg["quiet_start_entity"],
                self.cfg["quiet_end_entity"],
            )
            if e
        ]
        if times:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, times, self._on_time_entity_change)
            )
        if self.cfg["guest_entities"]:
            self._unsub_listeners.append(
                async_track_state_change_event(
                    self.hass, list(self.cfg["guest_entities"]), self._on_guest_change
                )
            )
        stage_entities = [e for e in (self.cfg["close_entity"], self.cfg["night_entity"]) if e]
        if stage_entities:
            self._unsub_listeners.append(
                async_track_state_change_event(self.hass, stage_entities, self._on_light_change)
            )
        if self.cfg["holiday_calendar"]:
            self._unsub_listeners.append(
                async_track_state_change_event(
                    self.hass, list(self.cfg["holiday_calendar"]), self._on_holiday_change
                )
            )
        if self.cfg["schedule_entity"] and MODE_SCHEDULE in (
            self.cfg["up_mode"],
            self.cfg["down_mode"],
        ):
            self._unsub_listeners.append(
                async_track_state_change_event(
                    self.hass, [self.cfg["schedule_entity"]], self._on_schedule_change
                )
            )
        if self.cfg["calendar"] and self.cfg["time_source"] == WINDOWS_CALENDAR:
            self._unsub_listeners.append(
                async_track_state_change_event(
                    self.hass, [self.cfg["calendar"]], self._on_calendar_change
                )
            )

    @callback
    def _on_guest_change(self, _event: Event) -> None:
        self.guest_changed()

    @callback
    def guest_changed(self) -> None:
        """A guest came or left: when the guest is gone the morning opening is caught up."""
        present = self.guest_present()
        if present == self._guest:
            return
        self._guest = present
        self.notify()
        if not present:
            self.evaluate(TRIGGER_RESUME)

    def guest_present(self) -> bool:
        """A guest is in the room (switch "Guest present" or one of the guest entities)."""
        if self.switches[SWITCH_GUEST]:
            return True
        for entity_id in self.cfg["guest_entities"]:
            value = self._entity_state(entity_id)
            if value is None:
                continue
            domain = entity_id.split(".", 1)[0]
            if domain in ("person", "device_tracker"):
                if value == "home":
                    return True
            elif domain == "zone":
                try:
                    if float(value) >= 1:
                        return True
                except ValueError:
                    continue
            elif value == STATE_ON:
                return True
        return False

    @callback
    def _on_time_entity_change(self, _event: Event) -> None:
        self.recalculate(fetch=False)
        self._check_quiet(dt_util.now(self.tz))

    def _unsubscribe(self) -> None:
        for unsub in self._unsub_listeners:
            unsub()
        self._unsub_listeners.clear()

    @callback
    def _on_started(self, hass: HomeAssistant) -> None:
        self._unsub_started = None
        self._detect_from = monotonic_time.monotonic() + STARTUP_GRACE
        self._check_cover_exists(hass)
        self.check_config()
        if self.cfg["recovery"] != RECOVERY_OFF:
            self._unsub_recovery = async_call_later(
                self.hass, RECOVERY_WAIT, self._recover_after_start
            )

    @callback
    def _recover_after_start(self, _now: datetime) -> None:
        """Catch up a drive missed while Home Assistant was down (or always)."""
        self._unsub_recovery = None
        mode = self.cfg["recovery"]
        if mode == RECOVERY_OFF:
            return
        if mode == RECOVERY_ALWAYS or self.missed_while_down(dt_util.utcnow()):
            self.evaluate(TRIGGER_RECOVERY)

    def missed_while_down(self, now: datetime) -> bool:
        """Was a morning or evening drive due while Home Assistant was not running?"""
        since = self.manager.previous_alive
        if since is None:
            return False
        if now - since >= timedelta(days=1):
            return True
        return self.is_day(since.astimezone(self.tz)) != self.is_day(now.astimezone(self.tz))

    # --- plausibility check -----------------------------------------------------

    @callback
    def check_config(self) -> None:
        """Report implausible settings and missing entities as repair issues."""
        findings = dict(check_settings(self.cfg))
        missing = sorted(
            {
                entity
                for setting in SETTINGS
                if setting.active and setting.kind in (ENTITY, ENTITIES)
                for entity in _entities(self.cfg[setting.key])
                if self.hass.states.get(entity) is None
                and er.async_get(self.hass).async_get(entity) is None
            }
        )
        if missing:
            findings["entity_missing"] = {"entities": ", ".join(missing)}
        issues = set()
        for code, values in findings.items():
            issue_id = f"check_{code}_{self.subentry_id}"
            issues.add(issue_id)
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key=f"check_{code}",
                translation_placeholders={"name": self.name, **values},
            )
        # Also issues of an earlier run (before a reload) that no longer apply
        earlier = {
            issue_id
            for domain, issue_id in ir.async_get(self.hass).issues
            if domain == DOMAIN
            and issue_id.startswith("check_")
            and issue_id.endswith(f"_{self.subentry_id}")
        }
        for issue_id in (self._issues | earlier) - issues:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        self._issues = issues

    def clear_issues(self) -> None:
        """Remove the issues of this cover (cover removed)."""
        for issue_id in self._issues:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        self._issues = set()

    @callback
    def _check_cover_exists(self, _hass: HomeAssistant | None) -> None:
        issue_id = f"cover_missing_{self.subentry_id}"
        if self.hass.states.get(self.cover_entity) is None:
            ir.async_create_issue(
                self.hass,
                DOMAIN,
                issue_id,
                is_fixable=False,
                severity=ir.IssueSeverity.WARNING,
                translation_key="cover_missing",
                translation_placeholders={"name": self.name, "entity_id": self.cover_entity},
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, issue_id)

    # --- helpers ------------------------------------------------------------

    @property
    def switches(self) -> dict[str, bool]:
        """Per cover switches."""
        return self.state["switches"]

    @property
    def pause_until(self) -> datetime | None:
        """End of the pause of this cover (only with a pause duration)."""
        if not self.switches[SWITCH_PAUSE]:
            return None
        return _parse(self.state.get("pause_until"))

    @callback
    def pause_changed(self, on: bool) -> None:
        """Pause switch of this cover changed: start or clear its end time."""
        minutes = self.cfg["pause_duration"]
        if on and minutes:
            self.state["pause_until"] = _iso(dt_util.utcnow() + timedelta(minutes=minutes))
        else:
            self.state.pop("pause_until", None)

    @callback
    def pause_tick(self, now: datetime) -> None:
        """End the pause of this cover when its time is over."""
        until = self.pause_until
        if until is None or now < until:
            return
        self.state.pop("pause_until", None)
        self.switches[SWITCH_PAUSE] = False
        self.manager.save()
        self.notify()
        self.evaluate(TRIGGER_RESUME)

    @callback
    def debug(self, event: str, **data: Any) -> None:
        """One line of the optional debug log (nothing while it is off)."""
        self.manager.debug.log(self.cover_entity, event, **data)

    def notify(self) -> None:
        """Tell the entities to update."""
        async_dispatcher_send(self.hass, SIGNAL_COVER_UPDATE.format(self.subentry_id))

    def _save(self) -> None:
        self.manager.save()

    @property
    def tz(self):
        """Local time zone."""
        return self.manager.tz

    def is_holiday(self, day: date) -> bool:
        """A holiday calendar has an event on the day."""
        return bool(self.cfg["holiday_calendar"]) and day in self._holidays

    def is_workday(self, day: date) -> bool:
        """Workday from the sensors, otherwise Monday to Friday; never on holidays."""
        if self.is_holiday(day):
            return False
        today = dt_util.now(self.tz).date()
        entity = None
        if day == today:
            entity = self.cfg["workday_sensor"]
        elif day == today + timedelta(days=1):
            entity = self.cfg["workday_tomorrow_sensor"]
        if entity:
            state = self.hass.states.get(entity)
            if state is not None and state.state in (STATE_ON, STATE_OFF):
                return state.state == STATE_ON
        return default_workday(day)

    def schedule_for(self, day: date) -> DaySchedule:
        """Schedule of a day."""
        return day_schedule(
            self.cfg,
            day,
            self.manager.sun,
            self.tz,
            self.is_workday,
            self.manager.switches[SWITCH_WEEKEND_TIMES],
            self._windows,
            self._entity_time,
            self._shift,
        )

    def _shift(self, direction: str, day: date) -> int:
        """Holiday shift of the morning or evening drive in minutes."""
        return self.manager.holiday_shift(
            self.subentry_id, self.cfg["holiday_shift"], direction, day
        )

    def _entity_time(self, direction: str, day: date) -> datetime | None:
        """Morning or evening time from an entity or from the schedule helper."""
        if self.cfg[f"{direction}_mode"] == MODE_SCHEDULE:
            if not self.cfg["schedule_entity"]:
                return None
            plan = self.manager.schedule_plan_cached(self.cfg["schedule_entity"])
            return schedule_time(plan, direction, day, self.tz)
        return entity_time(self.hass, self.cfg[f"{direction}_time_entity"], day, self.tz)

    def _refresh_schedule(self, *, force: bool = False) -> None:
        if not self.cfg["schedule_entity"] or MODE_SCHEDULE not in (
            self.cfg["up_mode"],
            self.cfg["down_mode"],
        ):
            return
        if self._schedule_task is not None and not self._schedule_task.done():
            return
        self._schedule_task = self.hass.async_create_background_task(
            self._async_fetch_schedule(force), f"{DOMAIN} schedule {self.cover_entity}"
        )

    async def _async_fetch_schedule(self, force: bool) -> None:
        entity = self.cfg["schedule_entity"]
        before = self.manager.schedule_plan_cached(entity)
        plan = await self.manager.async_schedule_plan(entity, force=force)
        if plan != before or force:
            self.recalculate(fetch=False)

    @callback
    def _on_schedule_change(self, _event: Event) -> None:
        self._refresh_schedule(force=True)

    def marks_for(self, day: date) -> DayMarks:
        """What already happened on a day (dynamic drives, privacy by brightness)."""
        marks = self.state.get("marks")
        if not marks or marks.get("date") != day.isoformat():
            return DayMarks()
        return DayMarks(
            up=_parse(marks.get("up")),
            down=_parse(marks.get("down")),
            privacy_down=_parse(marks.get("privacy_down")),
            privacy_up=_parse(marks.get("privacy_up")),
        )

    def _set_mark(self, now: datetime, key: str) -> None:
        today = now.astimezone(self.tz).date().isoformat()
        marks = self.state.get("marks")
        if not marks or marks.get("date") != today:
            marks = {"date": today}
        marks[key] = _iso(now)
        self.state["marks"] = marks
        self._save()

    def is_day(self, now: datetime | None = None) -> bool:
        """True between morning and evening drive."""
        now = now or dt_util.now(self.tz)
        day = now.astimezone(self.tz).date()
        return daynight_is_day(self.schedule_for(day), self.marks_for(day), now)

    def privacy_phase(self, now: datetime | None = None) -> str | None:
        """Current privacy phase or None."""
        now = now or dt_util.now(self.tz)
        day = now.astimezone(self.tz).date()
        return privacy_phase(self.cfg, self.schedule_for(day), self.marks_for(day), now)
