"""Drive times: calendar, holidays, schedule, brightness and privacy. Part of CoverController."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.components.cover import ATTR_CURRENT_POSITION, CoverState
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import Event, State, callback
from homeassistant.helpers.event import async_track_point_in_time
from homeassistant.util import dt as dt_util

from ..const import DOMAIN, SWITCH_WEEKEND_TIMES
from ..engine.arbiter import TRIGGER_PRIVACY, TRIGGER_SCHEDULE_DOWN, TRIGGER_SCHEDULE_UP
from ..engine.calendar import calendar_windows, holiday_days
from ..engine.daynight import (
    DOWN,
    PRIVACY_DOWN,
    PRIVACY_UP,
    UP,
    DayMarks,
    condition_held,
    effective_up,
    in_dynamic_window,
    light_condition,
    privacy_by_brightness,
    privacy_times,
    privacy_up_by_brightness,
)
from ..engine.protection import RAIN_WINDOW
from ..engine.residents import SLEEPING
from ..engine.schedule import DaySchedule, next_events
from ..engine.settings import (
    MODE_ENTITY,
    MODE_OFF,
    MODE_RESIDENTS,
    RES_AWOKEN,
    RES_HOME,
    WINDOWS_CALENDAR,
    combine,
)
from .common import _LOGGER, _UNUSABLE, is_irradiance
from .notify import NOTIFY_RAIN

if TYPE_CHECKING:
    pass


class ScheduleMixin:
    """Drive times: calendar, holidays, schedule, brightness and privacy."""

    # --- calendar -------------------------------------------------------------

    def _windows(self, day: date) -> dict[str, tuple] | None:
        if self.cfg["time_source"] != WINDOWS_CALENDAR or not self.cfg["calendar"]:
            return None
        return self._calendar.get(day)

    def _refresh_calendar(self) -> None:
        if self.cfg["time_source"] != WINDOWS_CALENDAR or not self.cfg["calendar"]:
            return
        if self._calendar_task is not None and not self._calendar_task.done():
            return
        self._calendar_task = self.hass.async_create_background_task(
            self._async_fetch_calendar(), f"{DOMAIN} calendar {self.cover_entity}"
        )

    async def _async_fetch_calendar(self) -> None:
        entity = self.cfg["calendar"]
        today = dt_util.now(self.tz).date()
        start = datetime.combine(today, datetime.min.time(), tzinfo=self.tz)
        try:
            response = await self.hass.services.async_call(
                "calendar",
                "get_events",
                {
                    ATTR_ENTITY_ID: entity,
                    "start_date_time": start.isoformat(),
                    "end_date_time": (start + timedelta(days=3)).isoformat(),
                },
                blocking=True,
                return_response=True,
            )
        except Exception as err:  # noqa: BLE001 - calendar may be unavailable
            _LOGGER.warning("%s: calendar %s not readable: %s", self.cover_entity, entity, err)
            return
        events = (response or {}).get(entity, {}).get("events", [])
        windows = calendar_windows(
            events,
            self.cfg["calendar_open_title"],
            self.cfg["calendar_close_title"],
            self.tz,
        )
        if windows != self._calendar:
            self._calendar = windows
            self.recalculate(fetch=False)

    @callback
    def _on_calendar_change(self, _event: Event) -> None:
        self._refresh_calendar()

    # --- holiday calendar -----------------------------------------------------

    def _refresh_holidays(self, *, force: bool = False) -> None:
        if not self.cfg["holiday_calendar"]:
            return
        if self._holiday_task is not None and not self._holiday_task.done():
            return
        self._holiday_task = self.hass.async_create_background_task(
            self._async_fetch_holidays(force), f"{DOMAIN} holidays {self.cover_entity}"
        )

    async def _async_fetch_holidays(self, force: bool) -> None:
        days: set[date] = set()
        for entity in self.cfg["holiday_calendar"]:
            events = await self.manager.async_holiday_events(entity, force=force)
            days |= holiday_days(events, self.cfg["holiday_title"], self.tz)
        if days != self._holidays:
            self._holidays = days
            self.recalculate(fetch=False)

    @callback
    def _on_holiday_change(self, _event: Event) -> None:
        self._refresh_holidays(force=True)

    @property
    def cover_state(self) -> State | None:
        """State of the cover entity."""
        return self.hass.states.get(self.cover_entity)

    def current_position(self) -> float | None:
        """Position 0 (closed) .. 100 (open), from the cover or a sensor."""
        value: Any = None
        if self.cfg["position_entity"]:
            state = self.hass.states.get(self.cfg["position_entity"])
            if state is not None and state.state not in _UNUSABLE:
                value = state.state
        else:
            state = self.cover_state
            if state is None or state.state in _UNUSABLE:
                return None
            value = state.attributes.get(ATTR_CURRENT_POSITION)
            if value is None:
                if state.state == CoverState.OPEN:
                    assumed = self.state.get("assumed") if self.cfg["timed_position"] else None
                    if assumed is not None:
                        # Stopped by the travel time (already in our direction)
                        return float(assumed)
                    value = 100
                elif state.state == CoverState.CLOSED:
                    value = 0
        try:
            position = float(value)
        except (TypeError, ValueError):
            return None
        return 100 - position if self.cfg["invert"] else position

    @property
    def available(self) -> bool:
        """Cover can be driven."""
        state = self.cover_state
        return state is not None and state.state not in _UNUSABLE

    @property
    def moving(self) -> bool:
        """Motor is running."""
        state = self.cover_state
        return state is not None and state.state in (CoverState.OPENING, CoverState.CLOSING)

    # --- schedule -----------------------------------------------------------

    def _next_events(self, now: datetime) -> tuple[datetime, datetime]:
        return next_events(
            self.cfg,
            now,
            self.manager.sun,
            self.tz,
            self.is_workday,
            self.manager.switches[SWITCH_WEEKEND_TIMES],
            self._windows,
            self._entity_time,
            self._shift,
        )

    @callback
    def recalculate(self, *, fetch: bool = True) -> None:
        """Compute the next morning and evening drive and set timers."""
        if fetch:
            self._refresh_calendar()
            self._refresh_holidays()
            self._refresh_schedule()
        now = dt_util.now(self.tz)
        today = now.astimezone(self.tz).date()
        sched = self.schedule_for(today)
        marks = self.marks_for(today)
        self.next_up, self.next_down = self._next_events(now)
        # A dynamic drive that already happened today: the next one is tomorrow
        if marks.up is not None and self.next_up == sched.up:
            self.next_up = self._next_events(sched.up)[0]
        if marks.down is not None and self.next_down == sched.down:
            self.next_down = self._next_events(sched.down)[1]
        for unsub in (self._unsub_up, self._unsub_down, self._unsub_privacy):
            if unsub:
                unsub()
        self._unsub_up = async_track_point_in_time(self.hass, self._on_up, self.next_up)
        self._unsub_down = async_track_point_in_time(self.hass, self._on_down, self.next_down)
        self._unsub_privacy = None
        self.next_privacy = self._next_privacy(now)
        if self.next_privacy is not None:
            self._unsub_privacy = async_track_point_in_time(
                self.hass, self._on_privacy, self.next_privacy
            )
        self.notify()

    def shown_drive(self, key: str) -> datetime | None:
        """Next morning/evening drive to show; none with the mode "not by ASC"."""
        direction = "up" if key == "next_up" else "down"
        if self.cfg[f"{direction}_mode"] == MODE_OFF:
            return None
        return getattr(self, key)

    def _next_privacy(self, now: datetime) -> datetime | None:
        today = now.astimezone(self.tz).date()
        for offset in (0, 1):
            day = today + timedelta(days=offset)
            times = privacy_times(self.cfg, self.schedule_for(day), self.marks_for(day))
            upcoming = sorted(t for t in times.values() if t > now)
            if upcoming:
                return upcoming[0]
        return None

    @callback
    def _on_privacy(self, _now: datetime) -> None:
        self._unsub_privacy = None
        self.evaluate(TRIGGER_PRIVACY, delayed=True)
        self.recalculate(fetch=False)

    @callback
    def _on_up(self, now: datetime) -> None:
        self._unsub_up = None
        if self.marks_for(now.astimezone(self.tz).date()).up is not None:
            # Already opened earlier by brightness / sun elevation
            self.recalculate(fetch=False)
            return
        if self.cfg["up_mode"] == MODE_ENTITY:
            # The entity may move on to the next day (next alarm): done for today
            self._set_mark(now, UP)
        self._schedule_event(TRIGGER_SCHEDULE_UP)

    @callback
    def _on_down(self, now: datetime) -> None:
        self._unsub_down = None
        if self.marks_for(now.astimezone(self.tz).date()).down is not None:
            self.recalculate(fetch=False)
            return
        if self.cfg["down_mode"] == MODE_ENTITY:
            self._set_mark(now, DOWN)
        self._schedule_event(TRIGGER_SCHEDULE_DOWN)

    # --- brightness, sun elevation, privacy by brightness ---------------------

    def brightness(self, entities: Sequence[str]) -> float | None:
        """Brightness of several sensors: highest, lowest or average (setting).

        A sensor in W/m² (solar irradiance) counts as an alternative to lux: its
        value times the factor (lx per W/m²) is compared with the lux thresholds.
        """
        values = [v for v in (self._lux(e) for e in entities) if v is not None]
        return combine(values, self.cfg["brightness_combine"])

    def _lux(self, entity_id: str) -> float | None:
        value = self._number(entity_id)
        if value is None:
            return None
        state = self.hass.states.get(entity_id)
        if state is not None and is_irradiance(state):
            return value * self.cfg["irradiance_factor"]
        return value

    def _number(self, entity_id: str | None) -> float | None:
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in _UNUSABLE:
            return None
        try:
            return float(state.state)
        except ValueError:
            return None

    @callback
    def _on_light_change(self, _event: Event) -> None:
        self.tick()

    @callback
    def tick(self) -> None:
        """Check the dynamic modes and the privacy by brightness."""
        now = dt_util.now(self.tz)
        self._protection_tick(now)
        self._check_temp_limit(now)
        self._check_residents(now)
        self._shading_tick(now)
        self._check_quiet(now)
        self._check_night(now)
        self._check_close_entity(now)
        self.check_tv(now)
        self.check_wake(now)
        self.check_presence(now)
        self.check_calibration(now)
        if self._rain_notice and not self.protections()[RAIN_WINDOW]:
            self._rain_notice = False
            self.manager.notifier.dismiss(NOTIFY_RAIN, self.subentry_id)
        today = now.astimezone(self.tz).date()
        sched = self.schedule_for(today)
        marks = self.marks_for(today)
        brightness = self.brightness(self.cfg["brightness_sensor"])
        for direction, mark, trigger in (
            (UP, marks.up, TRIGGER_SCHEDULE_UP),
            (DOWN, marks.down, TRIGGER_SCHEDULE_DOWN),
        ):
            if mark is not None or not in_dynamic_window(sched, direction, now):
                self._light_since[direction] = None
                continue
            if self._reverse_blocked(direction, sched, marks, now):
                # Not straight back after the opposite drive (thresholds may overlap)
                self._light_since[direction] = None
                continue
            residents_mode = self.cfg[f"{direction}_mode"] == MODE_RESIDENTS
            if residents_mode:
                resident = self.resident_status(now)
                met = resident in ((RES_AWOKEN, RES_HOME) if direction == UP else SLEEPING)
            else:
                met = light_condition(
                    self.cfg,
                    direction,
                    brightness,
                    self.manager.sun.elevation(now),
                    self._number(self.cfg["elevation_sensor"]),
                )
            if not met:
                self._light_since[direction] = None
                continue
            if self._light_since[direction] is None:
                self._light_since[direction] = now
            duration = 0 if residents_mode else self.cfg["brightness_duration"]
            if condition_held(self._light_since[direction], now, duration):
                self._light_since[direction] = None
                self._set_mark(now, direction)
                self._schedule_event(trigger)
                return
        if privacy_up_by_brightness(self.cfg, sched, marks, now, brightness):
            self._set_mark(now, PRIVACY_UP)
            self.evaluate(TRIGGER_PRIVACY, delayed=True)
            self.recalculate(fetch=False)
            return
        if privacy_by_brightness(self.cfg, sched, marks, now, brightness):
            self._set_mark(now, PRIVACY_DOWN)
            self.evaluate(TRIGGER_PRIVACY, delayed=True)
            self.recalculate(fetch=False)

    def _reverse_blocked(
        self, direction: str, sched: DaySchedule, marks: DayMarks, now: datetime
    ) -> bool:
        """The opposite morning/evening drive ran less than the lock time ago."""
        minutes = self.cfg["brightness_reverse_block"]
        if not minutes:
            return False
        if direction == UP:
            last = marks.down
        else:
            up = effective_up(sched, marks)
            last = up if up <= now else None
        return last is not None and now - last < timedelta(minutes=minutes)
