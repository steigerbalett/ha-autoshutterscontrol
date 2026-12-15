"""Constants and helper functions shared by the manager and the cover controllers."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, time as dt_time, timedelta
import logging
from typing import TYPE_CHECKING, Any

from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, State
from homeassistant.util import dt as dt_util

from ..const import DOMAIN
from ..engine.arbiter import (
    BLOCK_AT_TARGET,
    BLOCK_DIRECTION,
    BLOCK_DONE_BY_MANUAL,
    BLOCK_LOCKOUT,
    BLOCK_NO_WISH,
    BLOCK_NOT_SHADED,
    BLOCK_OVERRIDE,
    REASON_GLARE,
    REASON_HEAT,
    REASON_HOT_DAY,
    REASON_SHADING,
    TRIGGER_APPLY_TARGET,
    TRIGGER_EMERGENCY,
    TRIGGER_FORCE,
    TRIGGER_LOCK,
    TRIGGER_PANIC,
    TRIGGER_PROTECTION,
    TRIGGER_RELEASE,
    TRIGGER_TV,
    TRIGGER_WINDOW,
    TRIGGER_WINDOW_CLOSED,
)
from ..engine.protection import RAIN, RAIN_SOON, RAIN_WINDOW, WIND, above, at_least, below
from ..engine.settings import BY_KEY, ENTITIES, ENTITY, SETTINGS

if TYPE_CHECKING:
    from .manager import AscManager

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
_URGENT_SOURCES = frozenset(
    {"force", "rain_window", "wind", "rain", "hail", "emergency", "panic", "tv"}
)
# Drives the minimum interval never holds back: protections, window and user commands
_INTERVAL_FREE_TRIGGERS = frozenset(
    {
        TRIGGER_APPLY_TARGET,
        TRIGGER_EMERGENCY,
        TRIGGER_FORCE,
        TRIGGER_LOCK,
        TRIGGER_PANIC,
        TRIGGER_PROTECTION,
        TRIGGER_RELEASE,
        TRIGGER_WINDOW,
        TRIGGER_WINDOW_CLOSED,
        TRIGGER_TV,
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
    rain: float | bool | str | None,
    wind: float | None,
    temp: float | None,
    active: bool,
) -> bool | None:
    """Raw state (threshold + hysteresis) of one protection; None = keep.

    Rain "soon" (DWD rain warning status) counts as rain where set, else it keeps
    the state.
    """
    if rain == RAIN_SOON:
        if kind == RAIN:
            return True if cfg["rain_soon"] else None
        if kind == RAIN_WINDOW:
            return True if cfg["rain_window_soon"] else None
        rain = None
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
