"""Runtime: one manager per config entry, one controller per cover."""

from __future__ import annotations

import asyncio
from collections import ChainMap, deque
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict
from datetime import date, datetime, time as dt_time, timedelta
from functools import partial
import logging
import random
import time as monotonic_time
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.components.cover import (
    ATTR_CURRENT_POSITION,
    ATTR_CURRENT_TILT_POSITION,
    ATTR_POSITION as COVER_ATTR_POSITION,
    ATTR_TILT_POSITION,
    DOMAIN as COVER_DOMAIN,
    CoverEntityFeature,
    CoverState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_DOMAIN,
    ATTR_ENTITY_ID,
    ATTR_NAME,
    ATTR_SUPPORTED_FEATURES,
    EVENT_CORE_CONFIG_UPDATE,
    EVENT_HOMEASSISTANT_STOP,
    EVENT_LOGBOOK_ENTRY,
    SERVICE_CLOSE_COVER,
    SERVICE_OPEN_COVER,
    SERVICE_SET_COVER_POSITION,
    SERVICE_SET_COVER_TILT_POSITION,
    SERVICE_STOP_COVER,
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import CALLBACK_TYPE, Context, Event, HomeAssistant, State, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    condition as ha_condition,
    config_validation as cv,
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
    script as ha_script,
    translation,
)
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_point_in_time,
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util
import voluptuous as vol

from .const import (
    ALIVE_SAVE_SECONDS,
    CONF_COVER_ENTITY,
    CONF_PROFILE,
    CONF_PROFILE_ALT,
    CONF_PROFILE_ALT_FROM,
    CONF_PROFILE_ALT_TO,
    CONF_PROFILE_SWITCH,
    CONF_PROFILE_SWITCH_VALUE,
    CONF_SETTINGS,
    COVER_SWITCHES,
    DECISION_HISTORY,
    DOMAIN,
    EVENT_DRIVE,
    EVENT_MANUAL,
    EVENT_RAIN_WINDOW,
    FORECAST_SECONDS,
    GLOBAL_SWITCHES,
    SIGNAL_CONFIG_UPDATE,
    SIGNAL_COVER_UPDATE,
    SIGNAL_COVERS_CHANGED,
    SIGNAL_GLOBAL_UPDATE,
    STORAGE_KEY,
    STORAGE_VERSION,
    STORE_SAVE_DELAY,
    SUBENTRY_COVER,
    SUBENTRY_PROFILE,
    SWITCH_ADVENT,
    SWITCH_AUTOMATIC,
    SWITCH_COMFORT,
    SWITCH_EVENING,
    SWITCH_GUEST,
    SWITCH_HARDWARE_LOCK,
    SWITCH_HOLIDAY,
    SWITCH_MORNING,
    SWITCH_PARTY,
    SWITCH_PAUSE,
    SWITCH_SELF_DEFENSE,
    SWITCH_SHADING,
    SWITCH_SIMULATION,
    SWITCH_WEEKEND_TIMES,
    TICK_SECONDS,
)
from .engine.arbiter import (
    BLOCK_AT_TARGET,
    BLOCK_DIRECTION,
    BLOCK_DONE_BY_MANUAL,
    BLOCK_GUEST,
    BLOCK_LOCK,
    BLOCK_LOCKOUT,
    BLOCK_NO_WISH,
    BLOCK_NOT_SHADED,
    BLOCK_OVERRIDE,
    BLOCK_PAUSED,
    BLOCK_QUIET,
    BLOCK_UNAVAILABLE,
    LOGGED_BLOCKS,
    REASON_GLARE,
    REASON_HEAT,
    REASON_HOT_DAY,
    REASON_MANUAL,
    REASON_RAIN_RETURN,
    REASON_RAIN_WINDOW,
    REASON_SERVICE,
    REASON_SHADING,
    REASON_WIGGLE,
    REASON_WINDOW_RETURN,
    TEMPORARY_REASONS,
    TRIGGER_APPLY_TARGET,
    TRIGGER_EMERGENCY,
    TRIGGER_EXTERNAL,
    TRIGGER_FORCE,
    TRIGGER_LOCK,
    TRIGGER_NIGHT,
    TRIGGER_OVERRIDE_END,
    TRIGGER_PRIVACY,
    TRIGGER_PROFILE,
    TRIGGER_PROTECTION,
    TRIGGER_RECOVERY,
    TRIGGER_RELEASE,
    TRIGGER_RESIDENTS,
    TRIGGER_RESUME,
    TRIGGER_SCHEDULE_DOWN,
    TRIGGER_SCHEDULE_UP,
    TRIGGER_SHADING,
    TRIGGER_SHADING_END,
    TRIGGER_SOLAR_GAIN,
    TRIGGER_SOLAR_GAIN_END,
    TRIGGER_WINDOW,
    TRIGGER_WINDOW_CLOSED,
    Decision,
    Situation,
    awning_wishes,
    build_wishes,
    decide,
)
from .engine.calendar import calendar_windows, holiday_days
from .engine.checks import check as check_settings
from .engine.daynight import (
    DOWN,
    PRIVACY_DOWN,
    PRIVACY_UP,
    UP,
    DayMarks,
    condition_held,
    effective_down,
    effective_up,
    elevation_threshold,
    in_dynamic_window,
    is_day as daynight_is_day,
    light_condition,
    privacy_by_brightness,
    privacy_phase,
    privacy_times,
    privacy_up_by_brightness,
)
from .engine.horizon import add as horizon_add, hidden as horizon_hidden, safe_parse
from .engine.hotday import is_hot, sun_on_window
from .engine.override import manual_counts_as_scheduled, override_until
from .engine.period import in_period, in_quiet, parse_day
from .engine.protection import (
    FROST,
    PROTECTIONS,
    RAIN,
    RAIN_WINDOW,
    WIND,
    Protection,
    above,
    as_value,
    at_least,
    below,
    frost_effect,
    step as protection_step,
)
from .engine.residents import (
    SLEEPING,
    Source,
    parse_map,
    presence_allows,
    self_defense_due,
    status as residents_status,
)
from .engine.resolve import ResolvedConfig, resolve
from .engine.schedule import DaySchedule, day_schedule, default_workday, next_events
from .engine.settings import (
    ACTION,
    BY_KEY,
    CONDITION,
    ENTITIES,
    ENTITY,
    FROST_OFF,
    GUEST_MANUAL,
    GUEST_NO_SCHEDULE,
    KIND_CLOSE,
    KIND_OPEN,
    KIND_SHADING,
    KIND_VENTILATE,
    LEVEL_GLOBAL,
    LOCK_HOLD,
    LOCK_MODES,
    LOCK_NONE,
    LOCKOUT_HARD,
    LOCKOUT_OFF,
    MODE_BRIGHTNESS,
    MODE_BRIGHTNESS_ELEVATION,
    MODE_ELEVATION,
    MODE_ENTITY,
    MODE_OFF,
    MODE_RESIDENTS,
    MODE_SCHEDULE,
    MULTI,
    PRESENCE_OFF,
    RECOVERY_ALWAYS,
    RECOVERY_OFF,
    RES_ABSENT,
    RES_AWOKEN,
    RES_GONE,
    RES_HOME,
    RESET_NEXT_SCHEDULE,
    RETURN_PREVIOUS,
    SEC_SENSORS,
    SEC_TILT,
    SELECT,
    SETTINGS,
    STRATEGY_SMART,
    TILT_AFTER,
    TILT_FIRST,
    TWILIGHT_REAL,
    TYPE_AWNING,
    TYPE_BLIND,
    WIND_POSITION,
    WINDOW_CLOSED,
    WINDOW_OPEN,
    WINDOW_TILTED,
    WINDOWS_CALENDAR,
    combine,
    hidden as setting_hidden,
    sections_for,
    settings_for,
    text_step,
)
from .engine.shading import (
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
from .engine.special import advent_active, trigger_position, wiggle_target
from .engine.sun import Location, SunCalculator
from .engine.tilt import shading_tilt, tilt_for, window_azimuth
from .engine.window import lockout_active, window_position, window_state_all

_LOGGER = logging.getLogger(__name__)

_UNUSABLE = (None, STATE_UNAVAILABLE, STATE_UNKNOWN)
STARTUP_GRACE = 30  # seconds after start without manual detection
# Holiday calendars are read again after this time (seconds), or when they change
HOLIDAY_CACHE = 900
HOLIDAY_DAYS = 9
SOLAR_GAIN_HYSTERESIS = 0.5  # °C above the room limit before the winter sun ends
ATTR_MESSAGE = "message"
RECOVERY_WAIT = 45  # seconds after start before missed drives are caught up
# Triggers whose blocked decision is not worth a logbook entry
_QUIET_TRIGGERS = frozenset({TRIGGER_APPLY_TARGET})
# Welcome checklist of the overview page
ONBOARDING_OPEN = "open"
ONBOARDING_LATER = "later"
ONBOARDING_HIDDEN = "hidden"
ONBOARDING_VIEWS = (ONBOARDING_OPEN, ONBOARDING_LATER, ONBOARDING_HIDDEN)
# Nothing was held back: the overview shows no reason
_NOT_BLOCKED = frozenset({BLOCK_AT_TARGET, BLOCK_NO_WISH})
# Drives that are never staggered (protection must be fast)
_URGENT_SOURCES = frozenset({"force", "rain_window", "wind", "rain", "emergency"})
# Drives the minimum interval never holds back: protections, window and user commands
_INTERVAL_FREE_TRIGGERS = frozenset(
    {
        TRIGGER_APPLY_TARGET,
        TRIGGER_EMERGENCY,
        TRIGGER_FORCE,
        TRIGGER_LOCK,
        TRIGGER_PROTECTION,
        TRIGGER_RELEASE,
        TRIGGER_WINDOW,
        TRIGGER_WINDOW_CLOSED,
    }
)
_INTERVAL_FREE_SOURCES = _URGENT_SOURCES | {"window", "lockout", "frost", "rain_return"}
# A window contact that reports nothing this long gets a repair issue
CONTACT_ISSUE_DELAY = 120
# Shading drives (slat position by the sun)
_SHADING_REASONS = frozenset({REASON_SHADING, REASON_HEAT, REASON_HOT_DAY, REASON_GLARE})
# Outdoor temperature samples for the 24 hour mean (winter)
WINTER_SAMPLE = timedelta(minutes=10)
WINTER_HYSTERESIS = 1.0
# Temperature limits end this many degrees past the limit
TEMP_LIMIT_HYSTERESIS = 1.0
# Shading by the depth of the sun changes at most this often
DEPTH_HOLD = timedelta(minutes=15)
# Drive check: extra wait after the drive time, and how often to wait for a moving cover
DRIVE_CHECK_EXTRA = 10
DRIVE_CHECK_WAITS = 3


def _never(*_args: Any, **_kwargs: Any) -> bool:
    """Condition that never holds (invalid configuration)."""
    return False


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value else None


def protection_raw(
    cfg: Mapping[str, Any],
    kind: str,
    rain: float | bool | None,
    wind: float | None,
    temp: float | None,
    active: bool,
) -> bool | None:
    """Raw state (threshold + hysteresis) of one protection; None = keep."""
    if kind == RAIN:
        return above(rain, cfg["rain_threshold"], cfg["rain_hysteresis"], active)
    if kind == RAIN_WINDOW:
        threshold = cfg["rain_window_threshold"]
        if threshold is None:
            threshold = cfg["rain_threshold"]
        return above(rain, threshold, cfg["rain_hysteresis"], active)
    if kind == WIND:
        return at_least(wind, cfg["wind_threshold"], cfg["wind_hysteresis"], active)
    return below(temp, cfg["frost_temp"], cfg["frost_hysteresis"], active)


def protection_delays(cfg: Mapping[str, Any], kind: str) -> tuple[int, int]:
    """Waits (minutes) before a protection starts and ends."""
    if kind == RAIN:
        return cfg["rain_delay_start"], cfg["rain_delay_end"]
    if kind == RAIN_WINDOW:
        # Water does not wait
        return 0, cfg["rain_delay_end"]
    if kind == WIND:
        return cfg["wind_delay_start"], cfg["wind_delay_end"]
    return 0, 0


def _parse(value: str | None) -> datetime | None:
    return dt_util.parse_datetime(value) if value else None


def _state_value(hass: HomeAssistant, entity_id: str | None) -> str | None:
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    if state is None or state.state in _UNUSABLE:
        return None
    return state.state


# Reports up to this many drive times after our command still count as our drive
LATE_REPORT_FACTOR = 3
LATE_REPORT_TOLERANCE = 5


def _number(hass: HomeAssistant, entity_id: str | None) -> float | None:
    value = _state_value(hass, entity_id)
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None


_IRRADIANCE_UNITS = frozenset({"W/m²", "W/m2", "W/m^2", "w/m²", "w/m2"})


def is_irradiance(state: State) -> bool:
    """A sensor in W/m² (solar irradiance) instead of lux."""
    return (
        state.attributes.get("unit_of_measurement") in _IRRADIANCE_UNITS
        or state.attributes.get("device_class") == "irradiance"
    )


_WEEKDAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")


def _clock(value: Any) -> dt_time | None:
    if isinstance(value, dt_time):
        return value
    if isinstance(value, str):
        if value.startswith("24:00"):
            return dt_time(23, 59, 59)
        return dt_util.parse_time(value)
    return None


def schedule_plan(raw: Mapping[str, Any]) -> dict[int, list[tuple[dt_time, dt_time]]]:
    """Blocks per weekday from the answer of schedule.get_schedule."""
    plan: dict[int, list[tuple[dt_time, dt_time]]] = {}
    for index, name in enumerate(_WEEKDAYS):
        blocks = []
        for block in raw.get(name) or []:
            start, end = _clock(block.get("from")), _clock(block.get("to"))
            if start is not None and end is not None:
                blocks.append((start, end))
        if blocks:
            plan[index] = sorted(blocks)
    return plan


def schedule_time(
    plan: Mapping[int, list[tuple[dt_time, dt_time]]], direction: str, day: date, tz: Any
) -> datetime | None:
    """Morning: start of the first block of the day; evening: end of the last block."""
    blocks = plan.get(day.weekday())
    if not blocks:
        return None
    clock = blocks[0][0] if direction == "up" else max(end for _start, end in blocks)
    return datetime.combine(day, clock, tzinfo=tz)


def entity_time(hass: HomeAssistant, entity_id: str | None, day: date, tz: Any) -> datetime | None:
    """Time an entity gives for a day.

    A timestamp (sensor, input_datetime with date) counts only on its own day;
    a time of day (time entity, input_datetime without date) on every day.
    """
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    if state is None or state.state in _UNUSABLE:
        return None
    if state.domain == "input_datetime" and not state.attributes.get("has_time", True):
        return None
    when = dt_util.parse_datetime(state.state)
    if when is not None:
        if when.tzinfo is None:
            when = when.replace(tzinfo=tz)
        when = when.astimezone(tz)
        return when if when.date() == day else None
    clock = dt_util.parse_time(state.state)
    if clock is None:
        return None
    return datetime.combine(day, clock, tzinfo=tz)


def entity_clock(hass: HomeAssistant, entity_id: str | None, tz: Any) -> dt_time | None:
    """Time of day an entity gives (time entity, input_datetime, timestamp)."""
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    if state is None or state.state in _UNUSABLE:
        return None
    when = dt_util.parse_datetime(state.state)
    if when is not None:
        if when.tzinfo is not None:
            when = when.astimezone(tz)
        return when.time().replace(tzinfo=None)
    return dt_util.parse_time(state.state)


# The target is not driven only for these reasons, so the return after the rain may drive
RAIN_RETURN_BLOCKS = frozenset(
    {
        None,
        BLOCK_AT_TARGET,
        BLOCK_DIRECTION,
        BLOCK_DONE_BY_MANUAL,
        BLOCK_LOCKOUT,
        BLOCK_NO_WISH,
        BLOCK_NOT_SHADED,
        BLOCK_OVERRIDE,
    }
)


def link_targets(key: str, entity_id: str) -> list[str]:
    """Other fields of the same page that take this entity (to move a link there)."""
    setting = BY_KEY.get(key)
    if setting is None or setting.kind not in (ENTITY, ENTITIES):
        return []
    domain = entity_id.split(".", 1)[0]
    return [
        s.key
        for s in SETTINGS
        if s.key != key
        and s.active
        and s.section == setting.section
        and s.kind in (ENTITY, ENTITIES)
        and (not s.domains or domain in s.domains)
    ]


class AscManager:
    """Everything that belongs to the one config entry."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.data: dict[str, Any] = {"global": {}, "covers": {}}
        self.switches: dict[str, bool] = dict(GLOBAL_SWITCHES)
        self.controllers: dict[str, CoverController] = {}
        # Per platform: adds the entities of one cover (new covers without a reload)
        self.cover_adders: list[Callable[[CoverController], None]] = []
        # Holiday calendars, shared by all covers: entity -> (read at, events)
        self._holiday_events: dict[str, tuple[float, list[dict[str, Any]]]] = {}
        # Weekly plans of schedule helpers: weekday (0 = Monday) -> blocks (from, to)
        self._schedules: dict[str, tuple[float, dict[int, list[tuple[dt_time, dt_time]]]]] = {}
        self._holiday_locks: dict[str, asyncio.Lock] = {}
        self._day_cache: tuple[date, datetime | None, datetime | None] | None = None
        self._groups: dict[str, int | None] = {}
        self.sun = self._make_sun()
        self._unsubs: list[CALLBACK_TYPE] = []
        self._unsub_residents: CALLBACK_TYPE | None = None
        self.central_device_id: str | None = None
        # Last usable state of every resident source ("last known counts")
        self.resident_sources: dict[str, Source] = {}
        # Weather forecast per entity:
        # (monotonic time of fetch, max temperature today, condition today)
        self.forecasts: dict[str, tuple[float, float | None, str | None, float | None]] = {}
        # Planned drive times (monotonic) for staggered drives
        self._slots: list[float] = []
        self._forecast_pending: set[str] = set()
        # Rain / wind / frost of the global sensors (central device)
        self.global_protect: dict[str, Protection] = {k: Protection() for k in PROTECTIONS}
        self.previous_alive: datetime | None = None
        self._alive_saved: float = 0.0
        # Last usable state of the entities that switch profiles
        self.profile_switch_states: dict[str, str] = {}
        self.texts: dict[str, str] = {}
        # Minimum gap between cover commands (radio duty cycle)
        self._cmd_lock = asyncio.Lock()
        self._last_cmd = 0.0
        self._unsub_emergency: CALLBACK_TYPE | None = None
        self._emergency_input = False

    # --- configuration ----------------------------------------------------

    @property
    def global_settings(self) -> Mapping[str, Any]:
        """Settings of the main entry."""
        return self.entry.options.get(CONF_SETTINGS, {})

    def profile_settings(self, profile_id: str | None) -> Mapping[str, Any] | None:
        """Settings of a profile subentry."""
        if not profile_id:
            return None
        sub = self.entry.subentries.get(profile_id)
        if sub is None or sub.subentry_type != SUBENTRY_PROFILE:
            return None
        return sub.data.get(CONF_SETTINGS, {})

    def active_profile(self, subentry_id: str) -> str | None:
        """Profile of a cover now.

        The alternative one while its entity shows the value or while today lies
        in its period (either is enough).
        """
        data = self.entry.subentries[subentry_id].data
        alt = data.get(CONF_PROFILE_ALT)
        entity = data.get(CONF_PROFILE_SWITCH)
        start = parse_day(data.get(CONF_PROFILE_ALT_FROM))
        end = parse_day(data.get(CONF_PROFILE_ALT_TO))
        if alt and start and end and in_period(dt_util.now().date(), start, end):
            return alt
        if alt and entity:
            state = self.hass.states.get(entity)
            if state is not None and state.state not in _UNUSABLE:
                self.profile_switch_states[entity] = state.state
            value = self.profile_switch_states.get(entity)
            wanted = str(data.get(CONF_PROFILE_SWITCH_VALUE) or STATE_ON)
            if value is not None and value.strip().lower() == wanted.strip().lower():
                return alt
        return data.get(CONF_PROFILE)

    def resolve_cover(self, subentry_id: str) -> ResolvedConfig:
        """Resolve the settings of one cover subentry."""
        sub = self.entry.subentries[subentry_id]
        return resolve(
            self.global_settings,
            self.profile_settings(self.active_profile(subentry_id)),
            sub.data.get(CONF_SETTINGS, {}),
        )

    @property
    def global_cfg(self) -> ResolvedConfig:
        """Resolved global settings (with defaults)."""
        return resolve(self.global_settings)

    def resident_source(self, entity_id: str) -> Source | None:
        """State of a resident source; the last known one while unavailable."""
        state = self.hass.states.get(entity_id)
        if state is not None and state.state not in _UNUSABLE:
            source = Source(entity_id, state.state, state.last_changed)
            self.resident_sources[entity_id] = source
            return source
        return self.resident_sources.get(entity_id)

    def residents(self, entities, cfg, now: datetime) -> str | None:
        """Combined status of resident source entities."""
        sources = [s for s in (self.resident_source(e) for e in entities) if s is not None]
        return residents_status(
            sources, parse_map(cfg["residents_map"]), now, cfg["residents_gone_hours"]
        )

    def house_status(self, now: datetime | None = None) -> str | None:
        """House status from the global sources (sensor of the central device)."""
        cfg = self.global_cfg
        return self.residents(cfg["residents_house"], cfg, now or dt_util.utcnow())

    def _subscribe_residents(self) -> None:
        if self._unsub_residents:
            self._unsub_residents()
            self._unsub_residents = None
        entities = list(self.global_cfg["residents_house"])
        if entities:
            self._unsub_residents = async_track_state_change_event(
                self.hass, entities, self._on_global_residents
            )

    @callback
    def _on_global_residents(self, _event: Event) -> None:
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    # --- cover commands -------------------------------------------------------

    @callback
    def send_cover(self, service: str, data: dict[str, Any], context: Context, name: str) -> None:
        """Send a cover command; with a gap set, one after the other."""
        gap = float(self.global_cfg["command_gap"] or 0)
        if gap <= 0:
            self.hass.async_create_task(
                self.hass.services.async_call(
                    COVER_DOMAIN, service, data, blocking=False, context=context
                ),
                name,
            )
            return
        self.entry.async_create_background_task(
            self.hass, self._send_queued(service, data, context, gap), name
        )

    async def send_cover_wait(self, service: str, data: dict[str, Any], context: Context) -> None:
        """Send a cover command and return once it is sent (after the gap)."""
        gap = float(self.global_cfg["command_gap"] or 0)
        if gap <= 0:
            await self.hass.services.async_call(
                COVER_DOMAIN, service, data, blocking=False, context=context
            )
            return
        await self._send_queued(service, data, context, gap)

    async def _send_queued(
        self, service: str, data: dict[str, Any], context: Context, gap: float
    ) -> None:
        async with self._cmd_lock:
            wait = self._last_cmd + gap - monotonic_time.monotonic()
            if wait > 0:
                await asyncio.sleep(wait)
            try:
                await self.hass.services.async_call(
                    COVER_DOMAIN, service, data, blocking=False, context=context
                )
            finally:
                self._last_cmd = monotonic_time.monotonic()

    # --- emergency input --------------------------------------------------------

    def _subscribe_emergency(self) -> None:
        if self._unsub_emergency:
            self._unsub_emergency()
            self._unsub_emergency = None
        entities = list(self.global_cfg["emergency_entities"])
        if entities:
            self._unsub_emergency = async_track_state_change_event(
                self.hass, entities, self._on_emergency_change
            )

    def emergency_input_on(self) -> bool:
        """One of the emergency entities is on."""
        for entity_id in self.global_cfg["emergency_entities"]:
            state = self.hass.states.get(entity_id)
            if state is not None and state.state == STATE_ON:
                return True
        return False

    @property
    def emergency(self) -> bool:
        """Emergency: an input is on, or it was on and is latched until reset."""
        return self._emergency_input or bool(self.data["global"].get("emergency"))

    @callback
    def _on_emergency_change(self, _event: Event) -> None:
        on = self.emergency_input_on()
        if on == self._emergency_input:
            return
        before = self.emergency
        self._emergency_input = on
        if on and self.global_cfg["emergency_latch"]:
            self.data["global"]["emergency"] = True
            self.save()
        if self.emergency != before:
            self._emergency_changed()

    @callback
    def clear_emergency(self) -> None:
        """Reset a latched emergency (button)."""
        if self.data["global"].pop("emergency", None) is None:
            return
        self.save()
        if not self.emergency:
            self._emergency_changed()

    def _emergency_changed(self) -> None:
        _LOGGER.info("Emergency %s", "on" if self.emergency else "off")
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
        for controller in self.controllers.values():
            controller.evaluate(TRIGGER_EMERGENCY, stagger=False)

    def forecast(self, entity_id: str) -> float | None:
        """Forecast maximum temperature of today (refreshed in the background)."""
        entry = self.forecasts.get(entity_id)
        if entry is None or monotonic_time.monotonic() - entry[0] > FORECAST_SECONDS:
            self._refresh_forecast(entity_id)
        return entry[1] if entry else None

    def forecast_low(self, entity_id: str) -> float | None:
        """Forecast lowest temperature of today."""
        self.forecast(entity_id)
        entry = self.forecasts.get(entity_id)
        return entry[3] if entry else None

    def forecast_range(self, cfg: Mapping[str, Any]) -> tuple[float | None, float | None]:
        """Highest and lowest temperature of today (sensors, else the weather entity)."""
        high = _number(self.hass, cfg["forecast_sensor"])
        low = _number(self.hass, cfg["forecast_low_sensor"])
        weather = cfg["weather_entity"]
        if weather:
            if high is None:
                high = self.forecast(weather)
            if low is None:
                low = self.forecast_low(weather)
        return high, low

    def forecast_condition(self, entity_id: str) -> str | None:
        """Forecast condition of today (e.g. sunny)."""
        self.forecast(entity_id)
        entry = self.forecasts.get(entity_id)
        return entry[2] if entry else None

    def forecast_today(self, cfg: Mapping[str, Any]) -> tuple[float | None, str | None]:
        """Maximum temperature and condition of today (forecast sensor, weather entity)."""
        temp = _number(self.hass, cfg["forecast_sensor"])
        condition = None
        if cfg["weather_entity"]:
            if temp is None:
                temp = self.forecast(cfg["weather_entity"])
            condition = self.forecast_condition(cfg["weather_entity"])
        return temp, condition

    def sunny(self, cfg: Mapping[str, Any]) -> bool | None:
        """Weather now is one of the shading weather conditions (None without weather)."""
        weather = _state_value(self.hass, cfg["weather_entity"])
        if weather is None:
            return None
        return weather in cfg["shading_weather_conditions"]

    def group_shading(self, group: str | None) -> int | None:
        """Lowest shading position of the covers of a group (None: nobody shades)."""
        if not group:
            return None
        values = [
            c.shade_own
            for c in self.controllers.values()
            if c.cfg["shading_group"] == group and c.shade_own is not None and not c.awning
        ]
        return min(values) if values else None

    def group_changed(self, group: str, source: CoverController) -> None:
        """The shading position of one cover of a group changed: the others follow."""
        lowest = self.group_shading(group)
        if self._groups.get(group) == lowest:
            return
        self._groups[group] = lowest
        for controller in list(self.controllers.values()):
            if (
                controller is not source
                and controller.cfg["shading_group"] == group
                and controller.shade_own is not None
            ):
                self.hass.loop.call_soon(controller.evaluate, TRIGGER_SHADING)

    def day_progress(self, now: datetime) -> float | None:
        """Share of the day between sunrise (0) and sunset (1); None at night."""
        day = now.astimezone(dt_util.get_default_time_zone()).date()
        if self._day_cache is None or self._day_cache[0] != day:
            self._day_cache = (
                day,
                self.sun.morning(day, TWILIGHT_REAL),
                self.sun.evening(day, TWILIGHT_REAL),
            )
        _day, rise, sunset = self._day_cache
        if rise is None or sunset is None or sunset <= rise or not rise <= now <= sunset:
            return None
        return (now - rise) / (sunset - rise)

    def stagger(self, delay: float) -> float:
        """Extra wait so that drives start at least ``drive_stagger`` seconds apart."""
        gap = self.global_cfg["drive_stagger"]
        if gap <= 0:
            return 0.0
        now = monotonic_time.monotonic()
        self._slots = [slot for slot in self._slots if slot > now - gap]
        at = now + delay
        for slot in sorted(self._slots):
            if abs(at - slot) < gap:
                at = slot + gap
        self._slots.append(at)
        return at - now - delay

    def _refresh_forecast(self, entity_id: str) -> None:
        if entity_id in self._forecast_pending:
            return
        self._forecast_pending.add(entity_id)
        self.entry.async_create_background_task(
            self.hass, self._async_fetch_forecast(entity_id), f"{DOMAIN} forecast {entity_id}"
        )

    async def _async_fetch_forecast(self, entity_id: str) -> None:
        value: float | None = None
        condition: str | None = None
        low: float | None = None
        try:
            response = await self.hass.services.async_call(
                "weather",
                "get_forecasts",
                {ATTR_ENTITY_ID: entity_id, "type": "daily"},
                blocking=True,
                return_response=True,
            )
            forecasts = (response or {}).get(entity_id, {}).get("forecast", [])
            today = dt_util.now(self.tz).date()
            for item in forecasts:
                when = dt_util.parse_datetime(str(item.get("datetime", "")))
                if when is None or dt_util.as_local(when).date() == today:
                    value = item.get("temperature")
                    condition = item.get("condition")
                    low = item.get("templow")
                    break
            if value is None and forecasts:
                value = forecasts[0].get("temperature")
                condition = forecasts[0].get("condition")
                low = forecasts[0].get("templow")
            value = float(value) if value is not None else None
            low = float(low) if low is not None else None
        except Exception as err:  # noqa: BLE001 - weather may be unavailable
            _LOGGER.warning("Forecast of %s not readable: %s", entity_id, err)
        finally:
            self._forecast_pending.discard(entity_id)
        self.forecasts[entity_id] = (monotonic_time.monotonic(), value, condition, low)

    def structure(self) -> set[str]:
        """Return the subentry ids and the blinds; a change needs a reload."""
        blinds = {
            f"{sub_id}:blind"
            for sub_id, sub in self.entry.subentries.items()
            if sub.data.get(CONF_SETTINGS, {}).get("cover_type") == TYPE_BLIND
        }
        return set(self.entry.subentries) | blinds

    def _make_sun(self) -> SunCalculator:
        cfg = self.hass.config
        return SunCalculator(
            Location(cfg.latitude, cfg.longitude, cfg.elevation, dt_util.get_default_time_zone())
        )

    @property
    def tz(self):
        """Local time zone."""
        return dt_util.get_default_time_zone()

    # --- life cycle ---------------------------------------------------------

    async def async_start(self) -> None:
        """Load state and start all controllers."""
        device = dr.async_get(self.hass).async_get_or_create(
            config_entry_id=self.entry.entry_id,
            identifiers={(DOMAIN, self.entry.entry_id)},
            name="AutoShuttersControl",
            manufacturer="AutoShuttersControl for HA (ASC)",
            model="AutoShuttersControl",
            entry_type=dr.DeviceEntryType.SERVICE,
        )
        self.central_device_id = device.id
        stored = await self.store.async_load()
        if stored:
            self.data = stored
        self.data.setdefault("global", {})
        self.data.setdefault("covers", {})
        # Random number for the holiday shifts: the same times after a restart
        self.data["global"].setdefault("seed", random.getrandbits(32))
        # Last time Home Assistant ran (for catching up missed drives)
        self.previous_alive = _parse(self.data["global"].get("alive"))
        self.data["global"]["alive"] = _iso(dt_util.utcnow())
        await self.async_load_texts()
        for key, value in self.data["global"].get("switches", {}).items():
            if key in self.switches:
                self.switches[key] = bool(value)

        for sub_id, sub in self.entry.subentries.items():
            if sub.subentry_type != SUBENTRY_COVER:
                continue
            state = self.data["covers"].setdefault(sub_id, {})
            controller = CoverController(
                self, sub_id, sub.data[CONF_COVER_ENTITY], sub.title, state
            )
            self.controllers[sub_id] = controller
        # Forget state of removed covers
        for sub_id in list(self.data["covers"]):
            if sub_id not in self.controllers:
                self.data["covers"].pop(sub_id)

        # Issues of covers that no longer exist
        registry = ir.async_get(self.hass)
        for domain, issue_id in list(registry.issues):
            if domain == DOMAIN and issue_id.startswith("check_"):
                if not any(issue_id.endswith(f"_{sub_id}") for sub_id in self.controllers):
                    ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        for controller in self.controllers.values():
            await controller.async_compile()
            controller.async_start()
        self._subscribe_residents()
        self._subscribe_emergency()
        self._emergency_input = self.emergency_input_on()
        self.global_protection(dt_util.utcnow())
        self.sample_temperature(dt_util.utcnow())

        self._unsubs.append(
            async_track_time_change(self.hass, self._midnight, hour=0, minute=0, second=5)
        )
        self._unsubs.append(self.hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, self._core_config))
        self._unsubs.append(
            async_track_time_interval(self.hass, self._tick, timedelta(seconds=TICK_SECONDS))
        )
        self._unsubs.append(self.hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, self._ha_stop))
        self._alive_saved = monotonic_time.monotonic()

    @callback
    def _ha_stop(self, _event: Event) -> None:
        """Write the exact alive time at shutdown (the store flushes it at its final write)."""
        self.data["global"]["alive"] = _iso(dt_util.utcnow())
        self.save()

    @callback
    def _tick(self, now: datetime) -> None:
        self.data["global"]["alive"] = _iso(dt_util.utcnow())
        # Every other save writes the current alive time too
        if monotonic_time.monotonic() - self._alive_saved >= ALIVE_SAVE_SECONDS:
            self.save()
        self.global_protection(now)
        self.sample_temperature(now)
        self.pause_tick(now)
        for controller in self.controllers.values():
            controller.pause_tick(now)
            controller.tick()

    @property
    def pause_until(self) -> datetime | None:
        """End of the global pause (only with a pause duration)."""
        if not self.switches[SWITCH_PAUSE]:
            return None
        return _parse(self.data["global"].get("pause_until"))

    @callback
    def pause_tick(self, now: datetime) -> None:
        """End the global pause when its time is over."""
        until = self.pause_until
        if until is not None and now >= until:
            self.set_switch(SWITCH_PAUSE, False)

    @callback
    def global_protection(self, now: datetime) -> None:
        cfg = self.global_cfg
        changed = False
        rain = as_value(_state_value(self.hass, cfg["rain_sensor"]))
        wind = _number(self.hass, cfg["wind_sensor"])
        temp = _number(self.hass, cfg["outdoor_temperature_sensor"])
        for kind in (RAIN, WIND, FROST):
            old = self.global_protect[kind]
            raw = protection_raw(cfg, kind, rain, wind, temp, old.active)
            new = protection_step(old, raw, now, *protection_delays(cfg, kind))
            if new.active != old.active:
                changed = True
            self.global_protect[kind] = new
        if changed:
            async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    # --- winter (24 hour mean of the outdoor temperature) -----------------------

    @callback
    def sample_temperature(self, _now: datetime | None = None) -> None:
        """Keep one outdoor temperature every 10 minutes for the last 24 hours."""
        now = dt_util.utcnow()
        temp = _number(self.hass, self.global_cfg["outdoor_temperature_sensor"])
        samples = self.data["global"].setdefault("temps", [])
        cutoff = now - timedelta(hours=24)
        samples[:] = [s for s in samples if (_parse(s[0]) or now) >= cutoff]
        last = _parse(samples[-1][0]) if samples else None
        if temp is not None and (last is None or now - last >= WINTER_SAMPLE):
            samples.append([_iso(now), temp])
        limit = self.global_cfg["winter_temp"]
        mean = self.winter_mean()
        old = bool(self.data["global"].get("winter"))
        new = old
        if limit is None:
            new = False
        elif mean is not None:
            new = mean < (limit + WINTER_HYSTERESIS if old else limit)
        if new != old:
            self.data["global"]["winter"] = new
            self.save()
            async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    def winter_mean(self) -> float | None:
        """Mean outdoor temperature of the last 24 hours."""
        samples = self.data["global"].get("temps") or []
        if not samples:
            return None
        return round(sum(float(v) for _, v in samples) / len(samples), 1)

    @property
    def winter(self) -> bool:
        """The 24 hour mean is below the winter limit."""
        return bool(self.data["global"].get("winter"))

    def holiday_shift(self, key: str, minutes: int, direction: str, day: date) -> int:
        """Holiday: random shift of a drive, the same for a day after every restart."""
        if not self.switches[SWITCH_HOLIDAY] or minutes <= 0:
            return 0
        seed = self.data["global"].get("seed", 0)
        rng = random.Random(f"{seed}-{key}-{day.isoformat()}-{direction}")  # noqa: S311
        return rng.randint(-minutes, minutes)

    async def async_holiday_events(
        self, entity_id: str, *, force: bool = False
    ) -> list[dict[str, Any]]:
        """Events of a holiday calendar from yesterday on (cached for all covers)."""
        lock = self._holiday_locks.setdefault(entity_id, asyncio.Lock())
        async with lock:
            cached = self._holiday_events.get(entity_id)
            if cached and not force and monotonic_time.monotonic() - cached[0] < HOLIDAY_CACHE:
                return cached[1]
            today = dt_util.now(self.tz).date()
            start = datetime.combine(today - timedelta(days=1), datetime.min.time(), tzinfo=self.tz)
            try:
                response = await self.hass.services.async_call(
                    "calendar",
                    "get_events",
                    {
                        ATTR_ENTITY_ID: entity_id,
                        "start_date_time": start.isoformat(),
                        "end_date_time": (start + timedelta(days=HOLIDAY_DAYS)).isoformat(),
                    },
                    blocking=True,
                    return_response=True,
                )
            except Exception as err:  # noqa: BLE001 - calendar may be unavailable
                _LOGGER.warning("Holiday calendar %s not readable: %s", entity_id, err)
                return cached[1] if cached else []
            events = list((response or {}).get(entity_id, {}).get("events", []))
            self._holiday_events[entity_id] = (monotonic_time.monotonic(), events)
            return events

    async def async_schedule_plan(
        self, entity_id: str, *, force: bool = False
    ) -> dict[int, list[tuple[dt_time, dt_time]]]:
        """Weekly plan of a schedule helper (cached for all covers)."""
        lock = self._holiday_locks.setdefault(entity_id, asyncio.Lock())
        async with lock:
            cached = self._schedules.get(entity_id)
            if cached and not force and monotonic_time.monotonic() - cached[0] < HOLIDAY_CACHE:
                return cached[1]
            try:
                response = await self.hass.services.async_call(
                    "schedule",
                    "get_schedule",
                    {ATTR_ENTITY_ID: entity_id},
                    blocking=True,
                    return_response=True,
                )
            except Exception as err:  # noqa: BLE001 - helper may be missing
                _LOGGER.warning("Schedule helper %s not readable: %s", entity_id, err)
                return cached[1] if cached else {}
            plan = schedule_plan((response or {}).get(entity_id) or {})
            self._schedules[entity_id] = (monotonic_time.monotonic(), plan)
            return plan

    def schedule_plan_cached(self, entity_id: str) -> dict[int, list[tuple[dt_time, dt_time]]]:
        """Plan of a schedule helper as last read (empty until read)."""
        cached = self._schedules.get(entity_id)
        return cached[1] if cached else {}

    @callback
    def release_deferred(self, controllers=None) -> None:
        """Advent: do the deferred evening drives now."""
        for controller in controllers or self.controllers.values():
            controller.release_advent()

    async def async_stop(self) -> None:
        """Stop everything and save."""
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._unsub_residents:
            self._unsub_residents()
            self._unsub_residents = None
        if self._unsub_emergency:
            self._unsub_emergency()
            self._unsub_emergency = None
        for controller in self.controllers.values():
            controller.async_stop()
        await self.store.async_save(self.data)

    async def async_covers_changed(self, added: list[str], removed: list[str]) -> None:
        """Covers were added or removed: only those are set up or stopped.

        Home Assistant removes the entities and devices of a removed subentry
        itself. The other covers keep running (a reload of the whole entry took
        seconds with many covers).
        """
        for sub_id in removed:
            controller = self.controllers.pop(sub_id, None)
            if controller is not None:
                controller.async_stop()
            self.data["covers"].pop(sub_id, None)
            registry = ir.async_get(self.hass)
            for domain, issue_id in list(registry.issues):
                if (
                    domain == DOMAIN
                    and issue_id.startswith("check_")
                    and issue_id.endswith(f"_{sub_id}")
                ):
                    ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        new: list[CoverController] = []
        for sub_id in added:
            sub = self.entry.subentries[sub_id]
            state = self.data["covers"].setdefault(sub_id, {})
            controller = CoverController(
                self, sub_id, sub.data[CONF_COVER_ENTITY], sub.title, state
            )
            self.controllers[sub_id] = controller
            new.append(controller)
        for controller in new:
            await controller.async_compile()
            controller.async_start()
            for add in self.cover_adders:
                add(controller)
        self.save()
        self.async_reconfigure()
        async_dispatcher_send(self.hass, SIGNAL_COVERS_CHANGED)

    @callback
    def async_reconfigure(self) -> None:
        """Settings changed without new or removed subentries.

        Only covers whose settings, profile, name or entity changed are set up
        again: with many covers that keeps saving one value quick.
        """
        for controller in self.controllers.values():
            sub = self.entry.subentries[controller.subentry_id]
            if (
                controller.name == sub.title
                and controller.sub_data == sub.data
                and controller.profile_unchanged()
                and self.resolve_cover(controller.subentry_id).same_as(controller.cfg)
            ):
                continue
            controller.name = sub.title
            controller.async_reconfigure(sub.data[CONF_COVER_ENTITY])
            self.entry.async_create_background_task(
                self.hass, controller.async_compile(), f"{DOMAIN} compile {controller.cover_entity}"
            )
        self._subscribe_residents()
        self._subscribe_emergency()
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    async def async_load_texts(self) -> None:
        """Texts of the logbook entries in the language of Home Assistant."""
        self.texts = await self.async_texts(self.hass.config.language)

    async def async_texts(self, language: str | None) -> dict[str, str]:
        """Texts in one language (the overview uses the language of the user)."""
        if not language or language == self.hass.config.language and self.texts:
            return self.texts
        texts: dict[str, str] = {}
        for category in ("entity", "exceptions", "selector", "options", "config_subentries"):
            texts.update(
                await translation.async_get_translations(self.hass, language, category, [DOMAIN])
            )
        prefix = f"component.{DOMAIN}."
        return {k.removeprefix(prefix): v for k, v in texts.items()}

    def text(self, key: str, **values: Any) -> str:
        """Translated text (falls back to the key)."""
        template = self.texts.get(key)
        if template is None:
            return key.rsplit(".", 1)[-1]
        try:
            return template.format(**values)
        except (KeyError, IndexError, ValueError):
            return template

    @callback
    def _midnight(self, _now: datetime) -> None:
        for controller in list(self.controllers.values()):
            # A period of the alternative profile may begin or end today
            controller.check_profile()
        self.recalculate()

    @callback
    def _core_config(self, _event: Event) -> None:
        self.sun = self._make_sun()
        self.recalculate()

    @callback
    def recalculate(self) -> None:
        """Recalculate all schedules."""
        for controller in self.controllers.values():
            controller.recalculate()

    @callback
    def save(self) -> None:
        """Save the state later."""
        self._alive_saved = monotonic_time.monotonic()
        self.data["global"]["switches"] = dict(self.switches)
        self.store.async_delay_save(lambda: self.data, STORE_SAVE_DELAY)

    # --- summary (overview page) -----------------------------------------------

    def label(self, key: str, texts: Mapping[str, str] | None = None) -> str:
        """Translated label of a setting."""
        texts = self.texts if texts is None else texts
        setting = BY_KEY.get(key)
        if setting is not None:
            step = text_step(key)
            text = texts.get(f"options.step.{step}.data.{key}") or texts.get(
                f"config_subentries.cover.step.{step}.data.{key}"
            )
            if text:
                return text
        return key

    def option_text(self, key: str, value: Any, texts: Mapping[str, str] | None = None) -> Any:
        """Translated option of a select setting."""
        if value is None:
            return None
        return (self.texts if texts is None else texts).get(
            f"selector.{key}.options.{value}", value
        )

    def state_text(
        self, platform: str, key: str, value: Any, texts: Mapping[str, str] | None = None
    ) -> Any:
        """Translated state of one of our entities (e.g. a drive reason)."""
        if value is None:
            return None
        return (self.texts if texts is None else texts).get(
            f"entity.{platform}.{key}.state.{value}", value
        )

    def entity_info(self, entity_id: str) -> dict[str, Any]:
        """Name, state and unit of an entity for the overview."""
        state = self.hass.states.get(entity_id)
        if state is None:
            return {"entity_id": entity_id, "name": None, "state": None, "unit": None}
        return {
            "entity_id": entity_id,
            "name": state.name,
            "state": state.state,
            "unit": state.attributes.get("unit_of_measurement"),
            "changed": _iso(state.last_changed),
        }

    def linked_entities(self, texts: Mapping[str, str] | None = None) -> list[dict[str, Any]]:
        """Every entity a setting refers to, with its value and who uses it (ASC NOTIFYDEV).

        Entities of the global settings come first.
        """
        texts = self.texts if texts is None else texts
        found: dict[tuple[str, str], list[str]] = {}

        def add(cfg: Mapping[str, Any], who: str) -> None:
            for setting in SETTINGS:
                if not setting.active or setting.kind not in (ENTITY, ENTITIES):
                    continue
                if isinstance(cfg, ResolvedConfig) and cfg.derived(setting.key):
                    # Only taken over from the general field: listed there
                    continue
                for entity_id in _entities(cfg[setting.key]):
                    users = found.setdefault((entity_id, setting.key), [])
                    if who not in users:
                        users.append(who)

        add(self.global_cfg, "")  # "" = global settings
        for controller in self.controllers.values():
            add(controller.cfg, controller.name)
            switch = self.entry.subentries[controller.subentry_id].data.get(CONF_PROFILE_SWITCH)
            if switch:
                users = found.setdefault((switch, CONF_PROFILE_SWITCH), [])
                users.append(controller.name)
        # One row per entity; several settings with the same entity are combined
        by_entity: dict[str, list[dict[str, Any]]] = {}
        for (entity_id, key), users in sorted(found.items(), key=lambda item: item[0]):
            users.sort(key=lambda who: (who != "", who))
            by_entity.setdefault(entity_id, []).append(
                {
                    "targets": [
                        {"setting": other, "setting_name": self.label(other, texts)}
                        for other in link_targets(key, entity_id)
                    ],
                    "setting": key,
                    "setting_name": self.label(key, texts)
                    if key != CONF_PROFILE_SWITCH
                    else texts.get(
                        "config_subentries.cover.step.base.data.profile_switch_entity", key
                    ),
                    "used_by": users,
                }
            )
        rows = []
        for entity_id, settings in by_entity.items():
            users = sorted(
                {who for item in settings for who in item["used_by"]},
                key=lambda who: (who != "", who),
            )
            rows.append(
                {
                    **self.entity_info(entity_id),
                    "setting": settings[0]["setting"],
                    "setting_name": ", ".join(item["setting_name"] for item in settings),
                    "settings": settings,
                    "used_by": users,
                }
            )
        rows.sort(key=lambda row: ("" not in row["used_by"], row["entity_id"]))
        return rows

    # --- onboarding (welcome checklist on the overview page) -------------------

    def onboarding(self) -> dict[str, Any]:
        """Steps of the welcome checklist; each one is checked from the configuration."""
        flags = self.data["global"].get("onboarding", {})
        cfg = self.global_cfg
        sensors = any(
            _entities(cfg[s.key])
            for s in SETTINGS
            if s.active and s.section == SEC_SENSORS and s.kind in (ENTITY, ENTITIES)
        )
        windows = any(
            _entities(c.cfg[key])
            for c in self.controllers.values()
            for key in ("window_open_sensor", "window_tilted_sensor", "window_state_sensor")
        )
        drove = any(
            (c.state.get("last") or {}).get("reason") not in (None, REASON_MANUAL)
            or c.state.get("simulated")
            for c in self.controllers.values()
        )
        registry = er.async_get(self.hass)
        steps = {
            "covers": bool(self.controllers),
            "sensors": sensors,
            "first_drive": drove,
            "card": bool(flags.get("card")),
            "windows": windows,
        }
        # open: shown; later: folded to a link; hidden: gone (also when every step is done)
        view = flags.get("view", ONBOARDING_OPEN)
        if all(steps.values()) and not flags.get("restarted"):
            view = ONBOARDING_HIDDEN
        return {
            "view": view,
            "steps": steps,
            "simulation_entity": registry.async_get_entity_id(
                "switch", DOMAIN, f"{self.entry.entry_id}_global_simulation"
            ),
        }

    def onboarding_flag(self, key: str, value: Any = True) -> None:
        """Remember what the configuration does not show (card seen, view of the list)."""
        flags = self.data["global"].setdefault("onboarding", {})
        if key == "view" and value != ONBOARDING_OPEN:
            # Folded or hidden by the user: done steps hide the list again
            flags.pop("restarted", None)
        if flags.get(key) != value:
            flags[key] = value
            self.save()

    def restart_onboarding(self) -> None:
        """Show the welcome checklist again, also when every step is done (button)."""
        flags = self.data["global"].setdefault("onboarding", {})
        flags["view"] = ONBOARDING_OPEN
        flags["restarted"] = True
        self.save()
        persistent_notification.async_create(
            self.hass,
            self.text("exceptions.onboarding_restarted.message"),
            title=self.text("exceptions.onboarding_title.message"),
            notification_id=f"{DOMAIN}_onboarding",
        )

    def globals_summary(self, texts: Mapping[str, str] | None = None) -> list[dict[str, Any]]:
        """The global settings by page, for the tab *Global* of the overview page."""
        texts = self.texts if texts is None else texts
        cfg = self.global_cfg
        own = self.global_settings
        sections = []
        for section in sections_for(LEVEL_GLOBAL):
            rows = []
            for setting in settings_for(LEVEL_GLOBAL, section):
                if setting_hidden(setting, LEVEL_GLOBAL, own, cfg):
                    continue
                rows.append(self._global_row(setting.key, cfg[setting.key], cfg, texts))
            if rows:
                sections.append(
                    {
                        "section": section,
                        "title": texts.get(f"options.step.init.menu_options.{section}", section),
                        "rows": rows,
                    }
                )
        return sections

    def _global_row(
        self, key: str, value: Any, cfg: ResolvedConfig, texts: Mapping[str, str]
    ) -> dict[str, Any]:
        setting = BY_KEY[key]
        kind = setting.kind
        text: Any = None
        if kind == SELECT:
            text = self.option_text(key, value, texts)
        elif kind == MULTI:
            text = [self.option_text(key, v, texts) for v in value or ()]
        elif kind in (ENTITY, ENTITIES):
            ids = [value] if isinstance(value, str) else list(value or ())
            text = [self.entity_info(e) for e in ids if e]
        elif kind in (CONDITION, ACTION):
            value = len(value or ())
        if isinstance(value, dt_time):
            value = value.strftime("%H:%M")
        elif isinstance(value, tuple):
            value = list(value)
        return {
            "key": key,
            "label": self.label(key, texts),
            "kind": kind,
            "unit": setting.unit,
            "value": value,
            "text": text,
            # Set in the global settings, else the default
            "own": cfg.source(key) == LEVEL_GLOBAL,
        }

    def summary(self, texts: Mapping[str, str] | None = None) -> dict[str, Any]:
        """Configuration and information summary of all covers (as ASC in FHEM).

        ``texts``: translations in the language of the user (default: of Home Assistant).
        """
        texts = self.texts if texts is None else texts
        now = dt_util.utcnow()
        cfg = self.global_cfg
        temp, condition = self.forecast_today(cfg)
        return {
            "time": _iso(now),
            "global": {
                "switches": dict(self.switches),
                "switch_entities": self._switch_entities(),
                "lock_options": [
                    {"value": mode, "label": self.state_text("select", "lock", mode, texts)}
                    for mode in LOCK_MODES
                ],
                "house_status": self.state_text(
                    "sensor", "house_status", self.house_status(now), texts
                ),
                "sun_azimuth": round(self.sun.azimuth(now), 1),
                "sun_elevation": round(self.sun.elevation(now), 1),
                "forecast": temp,
                "forecast_condition": condition,
                "protections": {k: v.active for k, v in self.global_protect.items()},
            },
            "covers": [
                c.summary(texts) for c in sorted(self.controllers.values(), key=lambda c: c.name)
            ],
            "entities": self.linked_entities(texts),
            "onboarding": self.onboarding(),
        }

    def _switch_entities(self) -> dict[str, str | None]:
        """Entity ids of the global switches (toggles on the overview page)."""
        registry = er.async_get(self.hass)
        return {
            key: registry.async_get_entity_id(
                "switch", DOMAIN, f"{self.entry.entry_id}_global_{key}"
            )
            for key in self.switches
        }

    def summary_markdown(self) -> dict[str, str]:
        """Rows of the overview tables in the options (markdown, see options.step.summary)."""
        data = self.summary()
        tz = self.tz

        def cell(value: Any) -> str:
            if value is None or value == "":
                return "–"
            return str(value).replace("|", "/").replace("\n", " ")

        def when(iso: str | None, with_date: bool = True) -> str:
            moment = _parse(iso)
            if moment is None:
                return "–"
            local = moment.astimezone(tz)
            return local.strftime("%d.%m. %H:%M" if with_date else "%H:%M")

        def pos(value: Any) -> str:
            return "–" if value is None else f"{round(float(value))} %"

        def name(key: str, platform: str = "binary_sensor") -> str:
            return self.texts.get(f"entity.{platform}.{key}.name", key)

        def row(key: str) -> str:
            return self.texts.get(f"selector.summary_row.options.{key}", key)

        covers = []
        for c in data["covers"]:
            notes = []
            if not c["automatic"]:
                notes.append(f"{name('cover_automatic', 'switch')} –")
            if c["paused"]:
                notes.append(name("cover_pause", "switch"))
            if c["simulation"]:
                notes.append(name("cover_simulation", "switch"))
            if c["guest"]:
                notes.append(name("guest"))
            if c["override_until"]:
                notes.append(f"{name('manual_override')} {when(c['override_until'], False)}")
            if c["quiet"]:
                notes.append(name("quiet"))
            if c["hot_day"]:
                notes.append(name("hot_day"))
            notes.extend(name(f"protection_{p}") for p in c["protections"])
            shading = cell(c["shading"])
            if c["shading_since"]:
                shading += f" {when(c['shading_since'], False)}"
            last = "–"
            if c["last_reason"]:
                last = f"{cell(c['last_reason'])} {pos(c['last_position'])}, {when(c['last_time'])}"
            target = f"{cell(c['target'])} {pos(c['target_position'])}"
            if c["blocked_by"]:
                target += f" ({cell(c['blocked_by'])})"
            title = f"**{cell(c['name'])}**"
            if c["profile"]:
                title += f" · {row('profile')} {cell(c['profile'])}"
            lines = [
                title,
                f"- {row('position')}: {pos(c['position'])} · {row('target')}: {target}",
                f"- {row('next_up')}: {when(c['next_up'])} ({cell(c['up_mode'])}) · "
                f"{row('next_down')}: {when(c['next_down'])} ({cell(c['down_mode'])})",
                f"- {row('last')}: {last}",
                f"- {row('shading')}: {shading} · {row('window')}: {cell(c['window'])}",
            ]
            if notes:
                lines.append(f"- {row('notes')}: {', '.join(notes)}")
            covers.append("\n".join(lines))
        entities = []
        for e in data["entities"]:
            value = "❗" if e["state"] is None else cell(e["state"])
            if e["state"] is not None and e["unit"]:
                value += f" {e['unit']}"
            users = ", ".join(u or row("global") for u in e["used_by"])
            entities.append(
                f"- **{cell(e['name'] or e['entity_id'])}**: {value}  \n"
                f"  {cell(e['setting_name'])} · {cell(users)}"
            )
        panel = row("panel_on") if self.global_cfg["panel"] else row("panel_off")
        g = data["global"]
        return {
            "covers": "\n\n".join(covers) or "–",
            "entities": "\n".join(entities) or "–",
            "panel": panel,
            "azimuth": f"{g['sun_azimuth']:.1f}",
            "elevation": f"{g['sun_elevation']:.1f}",
            "forecast": "–" if g["forecast"] is None else f"{g['forecast']:g}",
            "house": cell(g["house_status"]),
            "time": when(data["time"]),
        }

    # --- global switches ------------------------------------------------------

    @callback
    def set_cover_switch(self, subentry_id: str, key: str, value: bool) -> None:
        """Change a switch of one cover; also before its controller exists (new cover)."""
        controller = self.controllers.get(subentry_id)
        if controller is None:
            state = self.data["covers"].setdefault(subentry_id, {})
            state.setdefault("switches", dict(COVER_SWITCHES))[key] = value
            self.save()
            return
        old = controller.switches[key]
        controller.switches[key] = value
        self.save()
        controller.notify()
        if key == SWITCH_AUTOMATIC and value and not old:
            controller.evaluate(TRIGGER_RESUME)

    def set_switch(self, key: str, value: bool) -> None:
        """Change a global switch."""
        old = self.switches[key]
        self.switches[key] = value
        if key == SWITCH_PAUSE:
            minutes = self.global_cfg["pause_duration"]
            if value and not old and minutes:
                until = dt_util.utcnow() + timedelta(minutes=minutes)
                self.data["global"]["pause_until"] = _iso(until)
            elif not value:
                self.data["global"].pop("pause_until", None)
        self.save()
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
        if key in (SWITCH_WEEKEND_TIMES, SWITCH_MORNING, SWITCH_EVENING, SWITCH_HOLIDAY):
            self.recalculate()
        if key == SWITCH_COMFORT and old != value:
            for controller in self.controllers.values():
                if controller.window_state not in (None, WINDOW_CLOSED):
                    controller.evaluate(TRIGGER_WINDOW)
        if key in (SWITCH_SHADING, SWITCH_SELF_DEFENSE) and old != value:
            for controller in self.controllers.values():
                controller.tick()
        if key == SWITCH_HARDWARE_LOCK and old != value:
            for controller in self.controllers.values():
                controller.apply_hardware_lock()
        if key in (SWITCH_PARTY, SWITCH_ADVENT) and old and not value:
            # Deferred drives are calculated again
            for controller in self.controllers.values():
                controller.evaluate(TRIGGER_RESUME)
        if key == SWITCH_PAUSE and old and not value:
            for controller in self.controllers.values():
                controller.evaluate(TRIGGER_RESUME)
        for controller in self.controllers.values():
            controller.notify()


class CoverController:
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
        self._force: str | None = None
        self._trigger_pos: int | None = None
        self._frost_effect: tuple[bool, bool] = (False, False)
        self._rain_window_notified = False
        self._base: list[Any] | None = None
        self._conditions: dict[str, list[Any]] = {}
        self._actions: dict[str, Any] = {}
        self._unsub_recovery: CALLBACK_TYPE | None = None
        self._inputs: dict[str, Any] = {}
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
        self._unsub_started = async_at_started(self.hass, self._on_started)

    @callback
    def async_stop(self) -> None:
        """Cancel everything."""
        self._unsubscribe()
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
        self._holidays = set()
        self.window_state = self._read_window()
        self._refresh_holidays(force=True)
        self._refresh_schedule(force=True)
        self.recalculate()
        self._res_key = self._residents_key(dt_util.utcnow())
        self._force = self.force_kind()
        self._trigger_pos = self.trigger_pos()
        self.apply_hardware_lock()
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

    # --- rain, wind, frost ------------------------------------------------------

    def protection(self, kind: str) -> bool:
        """Protection active (after hysteresis and waits)."""
        return bool(((self.state.get("protect") or {}).get(kind) or {}).get("active"))

    def protections(self) -> dict[str, bool]:
        """Which protections act on this cover now."""
        cfg = self.cfg
        rain_window = (
            cfg["rain_window"]
            and self.protection(RAIN_WINDOW)
            and self.window_state in cfg["rain_window_states"]
        )
        return {
            RAIN: bool(cfg["rain_protection"] and self.protection(RAIN)),
            RAIN_WINDOW: bool(rain_window),
            WIND: bool(cfg["wind_protection"] and self.protection(WIND)),
            FROST: cfg["frost_mode"] != FROST_OFF and self.protection(FROST),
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
                changed = True
        if changed:
            self._save()
            self.notify()
        after = self.protections()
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
        for name in ("drive", "manual", "override_end", "rain_window"):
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
                script_mode=ha_script.SCRIPT_MODE_PARALLEL,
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

    def run_action(
        self, name: str, variables: dict[str, Any], context: Context | None = None
    ) -> None:
        """Run an extra action in the background."""
        action = self._actions.get(name)
        if action is None:
            return
        variables = {"cover": self.cover_entity, "name": self.name, **variables}
        self.hass.async_create_task(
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
        """The settings page is used: slats only for blinds."""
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
                frost=protections[FROST],
                emergency=self.manager.emergency,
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
            trigger_pos=self.trigger_pos(),
            glare=glare,
            depth=self.depth,
            lock=self.lock,
            temp_limit=self.temp_limit,
            emergency=self.manager.emergency,
            night_stage=self.night_stage(now),
            solar_gain=self.solar_gain,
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
        if decision.blocked_by == BLOCK_UNAVAILABLE and decision.position is not None:
            # Remember for catching up when the cover is back
            if not self.state.get("missed"):
                self.state["missed"] = True
                self._save()
        self._log_skipped(decision)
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
        self.notify()

    def _clear_stuck(self) -> None:
        if self.state.pop("stuck", None) is None:
            return
        self._save()
        ir.async_delete_issue(self.hass, DOMAIN, f"stuck_{self.subentry_id}")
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

    # --- window contacts ------------------------------------------------------

    def _read_window(self) -> str | None:
        missing: list[str] = []

        def values(key: str) -> list[str]:
            out = []
            for entity in self.cfg[key]:
                state = self.hass.states.get(entity)
                if state is None or state.state in _UNUSABLE:
                    missing.append(entity)
                else:
                    out.append(state.state)
            return out

        # Several windows or doors: the most open one counts
        result = window_state_all(
            self.cfg,
            values("window_open_sensor"),
            values("window_tilted_sensor"),
            values("window_state_sensor"),
        )
        self._contacts_changed(missing)
        return result

    def _contacts_changed(self, missing: list[str]) -> None:
        """Window contacts without a state: repair issue after a while."""
        if missing == self.contacts_missing:
            return
        self.contacts_missing = missing
        if self._unsub_contact_issue:
            self._unsub_contact_issue()
            self._unsub_contact_issue = None
        if missing:
            self._unsub_contact_issue = async_call_later(
                self.hass, CONTACT_ISSUE_DELAY, self._contact_issue
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, f"contact_{self.subentry_id}")

    @callback
    def _contact_issue(self, _now: datetime) -> None:
        self._unsub_contact_issue = None
        if not self.contacts_missing:
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            f"contact_{self.subentry_id}",
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="contact_unavailable",
            translation_placeholders={
                "name": self.name,
                "entities": ", ".join(self.contacts_missing),
            },
        )

    def lockout_blocks(self, position: int) -> bool:
        """A command to ``position`` would go down in front of an open door."""
        if not self.lockout_now:
            return False
        current = self.current_position()
        return current is None or position < current - self.cfg["tolerance"]

    def group_blocked(self, position: int) -> None:
        """A group command was held back by the lock-out protection."""
        self._logbook("logbook_group_lockout", position=position)

    @property
    def lockout_now(self) -> bool:
        """Lock-out protection holds: the door is open, or a contact reports nothing."""
        if self.awning:
            return False
        if lockout_active(self.cfg, self.window_state):
            return True
        return self.cfg["lockout"] != LOCKOUT_OFF and bool(self.contacts_missing)

    @callback
    def _on_window_change(self, _event: Event) -> None:
        had_missing = bool(self.contacts_missing)
        new = self._read_window()
        if had_missing and not self.contacts_missing and new == self.window_state:
            # The contact is back with the same state: drive what the lock-out held back
            if self.state.pop("lockout_deferred", False):
                self._save()
                self.evaluate(TRIGGER_WINDOW_CLOSED)
            self.notify()
            return
        if new is None:
            # Contact unavailable: keep the last known state (the lock-out holds)
            self.notify()
            return
        if self._unsub_window_delay:
            self._unsub_window_delay()
            self._unsub_window_delay = None
        if new == self.window_state:
            return
        delay = (
            self.cfg["window_close_delay"]
            if new == WINDOW_CLOSED
            else self.cfg["window_open_delay"]
        )
        if delay:
            self._unsub_window_delay = async_call_later(self.hass, delay, self._window_settled)
        else:
            self._window_settled(None)

    @callback
    def _window_settled(self, _now: datetime | None) -> None:
        self._unsub_window_delay = None
        self._window_changed()
        # Self defense depends on the window
        self._check_residents(dt_util.utcnow())

    def _window_changed(self) -> None:
        new = self._read_window()
        old = self.window_state
        if new is None or new == old:
            return
        self.window_state = new
        self.apply_hardware_lock()
        self.notify()
        if new != WINDOW_CLOSED:
            self.evaluate(TRIGGER_WINDOW)
            return
        window_drive = self.state.pop("window_drive", None)
        deferred = self.state.pop("lockout_deferred", False)
        self._save()
        if not window_drive and not deferred:
            return
        previous = (window_drive or {}).get("previous")
        if (
            window_drive
            and self.cfg["window_close_return"] == RETURN_PREVIOUS
            and previous is not None
        ):
            sit = self.situation(TRIGGER_WINDOW_CLOSED, dt_util.now(self.tz))
            if sit.automatic and not sit.paused and sit.available:
                self._drive(int(previous), REASON_WINDOW_RETURN, TRIGGER_WINDOW_CLOSED)
            return
        self.evaluate(TRIGGER_WINDOW_CLOSED)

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
            },
            "window_since": _iso(self._window_since()),
            "residents_sources": self._resident_sources(),
            "position_changed": _iso(self._last_position_change()),
            "lock_mode": self.lock,
            "protections": [k for k, v in self.protections().items() if v],
            "hot_day": self._hot,
            "holiday_day": self.is_holiday(today),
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


def _entities(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, str):
        return [value]
    return [str(v) for v in value]


def _plain(value: Any) -> Any:
    """Make a value JSON friendly (sets, datetimes) for the diagnostics."""
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        items = [_plain(v) for v in value]
        return sorted(items, key=str) if isinstance(value, (set, frozenset)) else items
    if isinstance(value, datetime):
        return value.isoformat()
    return value


def get_manager(hass: HomeAssistant) -> AscManager | None:
    """Return the manager of the (single) config entry."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        return None
    return entries[0].runtime_data
