"""Registry of all settings.

Every setting exists once here. The config flow forms, the inheritance
(global -> profile -> cover), the config entities and the diagnostics are all
built from this list. Settings with a ``stage`` higher than ``ACTIVE_STAGE``
are already part of the data model but not shown in the user interface yet.

This module has no Home Assistant imports.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import time
import json
from pathlib import Path
from typing import Any

ACTIVE_STAGE = 5


def _prerelease() -> bool:
    """The installed version is a beta (alpha, rc): version with a suffix like -beta.1."""
    try:
        manifest = json.loads((Path(__file__).parent.parent / "manifest.json").read_text("utf-8"))
    except (OSError, ValueError):
        return False
    return "-" in str(manifest.get("version", ""))


# Betas: debug log on by default (to find errors early), releases: off
PRERELEASE = _prerelease()

LEVEL_GLOBAL = "global"
LEVEL_PROFILE = "profile"
LEVEL_COVER = "cover"
ALL_LEVELS = frozenset({LEVEL_GLOBAL, LEVEL_PROFILE, LEVEL_COVER})
COVER_ONLY = frozenset({LEVEL_COVER})
GLOBAL_ONLY = frozenset({LEVEL_GLOBAL})

# Kinds
BOOL = "bool"
INT = "int"
FLOAT = "float"
TIME = "time"
SELECT = "select"
MULTI = "multi"
ENTITY = "entity"
TEXT = "text"
ENTITIES = "entities"
CONDITION = "condition"
ACTION = "action"

# Sections (one options page each)
SEC_SCHEDULE = "schedule"
SEC_SENSORS = "sensors"
SEC_POSITIONS = "positions"
SEC_DRIVE = "drive"
SEC_OVERRIDE = "override"
SEC_LIGHT = "light"
SEC_WINDOW = "window"
SEC_PRIVACY = "privacy"
SEC_RESIDENTS = "residents"
SEC_SHADING = "shading"
SEC_TILT = "tilt"
SEC_PROTECTION = "protection"
SEC_SPECIAL = "special"
SEC_EXTRA = "extra"
# Shown on the overview page of the options only (not one of SECTIONS)
SEC_SUMMARY = "summary"
SECTIONS = (
    SEC_SCHEDULE,
    SEC_LIGHT,
    SEC_SENSORS,
    SEC_RESIDENTS,
    SEC_POSITIONS,
    SEC_WINDOW,
    SEC_SHADING,
    SEC_TILT,
    SEC_PRIVACY,
    SEC_PROTECTION,
    SEC_SPECIAL,
    SEC_DRIVE,
    SEC_OVERRIDE,
    SEC_EXTRA,
)

# Option values
VIEW_EASY = "easy"
VIEW_EXPERT = "expert"
VIEW_MODES = (VIEW_EASY, VIEW_EXPERT)
MODE_TIME = "time"
MODE_ASTRO = "astro"
MODE_BRIGHTNESS = "brightness"
MODE_ELEVATION = "elevation"
MODE_BRIGHTNESS_ELEVATION = "brightness_elevation"
MODE_RESIDENTS = "residents"
MODE_ENTITY = "entity"
MODE_SCHEDULE = "schedule"
# Not by ASC: no morning or evening drive (e.g. an awning only for shading). The
# day still runs from sunrise to sunset for shading, privacy and protections.
MODE_OFF = "off"
UP_DOWN_MODES = (
    MODE_TIME,
    MODE_ASTRO,
    MODE_BRIGHTNESS,
    MODE_ELEVATION,
    MODE_BRIGHTNESS_ELEVATION,
    MODE_RESIDENTS,
    MODE_ENTITY,
    MODE_SCHEDULE,
    MODE_OFF,
)
# Without a time from the entity or the schedule helper on a day
FALLBACK_LIMIT = "limit"
FALLBACK_TIME = "time"
FALLBACK_ASTRO = "astro"
FALLBACKS = (FALLBACK_LIMIT, FALLBACK_TIME, FALLBACK_ASTRO)

# Water protection at the open window: on every rain, or only if the window was
# open when the rain started (opened later on purpose, e.g. for airing: no drive)
RAIN_WINDOW_ALWAYS = "always"
RAIN_WINDOW_RAIN_START = "rain_start"
RAIN_WINDOW_TRIGGERS = (RAIN_WINDOW_RAIN_START, RAIN_WINDOW_ALWAYS)
# Tilted counts as open or as closed for the water protection
TILTED_OPEN = "open"
TILTED_CLOSED = "closed"
# Tilted window: water protection only half way (covers the upper, wider open part)
TILTED_HALF = "half"
TILTED_COUNTS = (TILTED_HALF, TILTED_OPEN, TILTED_CLOSED)
# Lock-out protection wins (no drive) or water protection drives, but not further
# down than a minimum position
RAIN_LOCKOUT_WINS = "lockout"
RAIN_LOCKOUT_LIMITED = "limited"
RAIN_LOCKOUT_MODES = (RAIN_LOCKOUT_WINS, RAIN_LOCKOUT_LIMITED)

# Morning privacy: by the minutes before opening, by brightness, both at once
# (within the minutes and bright enough) or whichever comes first (FHEM)
PRIVACY_BY_TIME = "time"
PRIVACY_BY_BRIGHTNESS = "brightness"
PRIVACY_BY_BOTH = "time_and_brightness"
PRIVACY_BY_EITHER = "time_or_brightness"
PRIVACY_UP_MODES = (PRIVACY_BY_TIME, PRIVACY_BY_BRIGHTNESS, PRIVACY_BY_BOTH, PRIVACY_BY_EITHER)
# Entities that can give a time (input_datetime, time entity, timestamp sensor)
TIME_DOMAINS = ("input_datetime", "time", "sensor")
# Modes where the drive happens when a condition is met (between early and late)
DYNAMIC_MODES = frozenset(
    {MODE_BRIGHTNESS, MODE_ELEVATION, MODE_BRIGHTNESS_ELEVATION, MODE_RESIDENTS}
)

LOGIC_AND = "and"
LOGIC_OR = "or"
LOGICS = (LOGIC_AND, LOGIC_OR)

ELEVATION_FIXED = "fixed"
ELEVATION_SENSOR = "sensor"
ELEVATION_HYBRID = "hybrid"
ELEVATION_SOURCES = (ELEVATION_FIXED, ELEVATION_SENSOR, ELEVATION_HYBRID)

WINDOWS_TIMES = "times"
WINDOWS_CALENDAR = "calendar"
WINDOW_SOURCES = (WINDOWS_TIMES, WINDOWS_CALENDAR)

WINDOW_CLOSED = "closed"
WINDOW_TILTED = "tilted"
WINDOW_OPEN = "open"

RETURN_TARGET = "target"
RETURN_PREVIOUS = "previous"
WINDOW_RETURNS = (RETURN_TARGET, RETURN_PREVIOUS)

LOCKOUT_OFF = "off"
LOCKOUT_SOFT = "soft"
LOCKOUT_HARD = "hard"
LOCKOUTS = (LOCKOUT_OFF, LOCKOUT_SOFT, LOCKOUT_HARD)

TWILIGHT_REAL = "real"
TWILIGHT_CIVIL = "civil"
TWILIGHT_NAUTICAL = "nautical"
TWILIGHT_ASTRONOMICAL = "astronomical"
TWILIGHT_HORIZON = "horizon"
TWILIGHT_GOLDEN = "golden"
TWILIGHT_BLUE = "blue"
TWILIGHTS = (
    TWILIGHT_REAL,
    TWILIGHT_CIVIL,
    TWILIGHT_NAUTICAL,
    TWILIGHT_ASTRONOMICAL,
    TWILIGHT_HORIZON,
    TWILIGHT_GOLDEN,
    TWILIGHT_BLUE,
)

KIND_OPEN = "open"
KIND_CLOSE = "close"
KIND_VENTILATE = "ventilate"
KIND_SHADING = "shading"
KIND_TRIGGER = "trigger"
DRIVE_KINDS = (KIND_OPEN, KIND_CLOSE, KIND_VENTILATE, KIND_SHADING, KIND_TRIGGER)

FROST_OFF = "off"
FROST_SOFT = "soft"
FROST_AM = "am"
FROST_PM = "pm"
FROST_HARD = "hard"
FROST_MODES = (FROST_OFF, FROST_SOFT, FROST_AM, FROST_PM, FROST_HARD)

ADVENT_FIRST_SUNDAY = "first_advent"
ADVENT_DATE = "date"
# Sunday before the first Sunday of Advent (Totensonntag)
ADVENT_DEAD_SUNDAY = "dead_sunday"
ADVENT_STARTS = (ADVENT_FIRST_SUNDAY, ADVENT_DEAD_SUNDAY, ADVENT_DATE)
ADVENT_EPIPHANY = "epiphany"
ADVENT_CANDLEMAS = "candlemas"
ADVENT_ENDS = (ADVENT_EPIPHANY, ADVENT_CANDLEMAS, ADVENT_DATE)

# Residents (ASC states, highest priority first)
RES_ASLEEP = "asleep"
RES_GOTOSLEEP = "gotosleep"
RES_AWOKEN = "awoken"
RES_HOME = "home"
RES_ABSENT = "absent"
RES_GONE = "gone"
RESIDENT_STATES = (RES_ASLEEP, RES_GOTOSLEEP, RES_AWOKEN, RES_HOME, RES_ABSENT, RES_GONE)
RESIDENT_DOMAINS = (
    "person",
    "device_tracker",
    "zone",
    "binary_sensor",
    "input_boolean",
    "input_select",
    "select",
    "sensor",
    "alarm_control_panel",
)

# Drive only when residents are ... (ASC_Mode_Up / _Down / ASC_Shading_Mode)
PRESENCE_ALWAYS = "always"
PRESENCE_HOME = "home"
PRESENCE_ABSENT = "absent"
PRESENCE_OFF = "off"
# How the shading decides: by the conditions only, or "smart" by the heat of the day
STRATEGY_CONDITIONS = "conditions"
STRATEGY_SMART = "smart"
SHADING_STRATEGIES = (STRATEGY_CONDITIONS, STRATEGY_SMART)
PRESENCE_MODES = (PRESENCE_ALWAYS, PRESENCE_HOME, PRESENCE_ABSENT, PRESENCE_OFF)

SELF_DEFENSE_OFF = "off"
SELF_DEFENSE_ABSENT = "absent"
SELF_DEFENSE_GONE = "gone"
SELF_DEFENSE_MODES = (SELF_DEFENSE_OFF, SELF_DEFENSE_ABSENT, SELF_DEFENSE_GONE)

# A guest in the room
GUEST_NO_MORNING = "no_morning"
GUEST_NO_SCHEDULE = "no_morning_evening"
GUEST_MANUAL = "manual_only"
GUEST_MODES = (GUEST_NO_MORNING, GUEST_NO_SCHEDULE, GUEST_MANUAL)

# Catching up after a restart or a failure
RECOVERY_OFF = "off"
RECOVERY_FAILURE = "failure"
RECOVERY_ALWAYS = "always"
RECOVERY_MODES = (RECOVERY_OFF, RECOVERY_FAILURE, RECOVERY_ALWAYS)

# Shading conditions
COND_AZIMUTH = "azimuth"
COND_ELEVATION = "elevation"
COND_BRIGHTNESS = "brightness"
COND_TEMP_OUT = "temp_out"
COND_TEMP_IN = "temp_in"
COND_FORECAST = "forecast"
COND_WEATHER = "weather"
COND_SENSOR = "sensor"
SHADING_CONDITIONS = (
    COND_AZIMUTH,
    COND_ELEVATION,
    COND_BRIGHTNESS,
    COND_TEMP_OUT,
    COND_TEMP_IN,
    COND_FORECAST,
    COND_WEATHER,
    COND_SENSOR,
)
WEATHER_CONDITIONS = (
    "clear-night",
    "cloudy",
    "exceptional",
    "fog",
    "hail",
    "lightning",
    "lightning-rainy",
    "partlycloudy",
    "pouring",
    "rainy",
    "snowy",
    "snowy-rainy",
    "sunny",
    "windy",
    "windy-variant",
)

TILT_AFTER = "after"
TILT_STANDSTILL = "standstill"
TILT_FIRST = "first"
TILT_MODES = (TILT_AFTER, TILT_STANDSTILL, TILT_FIRST)

RESET_MINUTES = "minutes"
RESET_TIME = "time"
RESET_NEXT_SCHEDULE = "next_schedule"
RESET_MANUAL = "manual"
RESET_MODES = (RESET_MINUTES, RESET_TIME, RESET_NEXT_SCHEDULE, RESET_MANUAL)

# Wind protection: a fixed position, or only fully open / fully closed
WIND_POSITION = "position"
WIND_NEAREST = "nearest"
WIND_OPEN = "open"
WIND_CLOSED = "closed"
WIND_MODES = (WIND_POSITION, WIND_NEAREST, WIND_OPEN, WIND_CLOSED)

# Lock of a cover (action or select)
LOCK_NONE = "none"
LOCK_HOLD = "hold"
LOCK_OPEN = "open"
LOCK_CLOSED = "closed"
LOCK_MODES = (LOCK_NONE, LOCK_HOLD, LOCK_OPEN, LOCK_CLOSED)

# Presets for doors and windows (set several window fields at once)
PRESET_CUSTOM = "custom"
PRESET_TERRACE = "terrace_door"
PRESET_VENT = "vent_window"
PRESET_PROTECT = "protection_only"
WINDOW_PRESETS = (PRESET_CUSTOM, PRESET_TERRACE, PRESET_VENT, PRESET_PROTECT)
# Value "=pos_open": the value of that setting
PRESET_VALUES: dict[str, dict[str, Any]] = {
    PRESET_TERRACE: {
        "ventilate_enabled": True,
        "ventilate_only_up": True,
        "pos_ventilate": "=pos_open",
        "lockout": LOCKOUT_SOFT,
        "lockout_tilted": True,
        "window_close_return": RETURN_TARGET,
    },
    PRESET_VENT: {
        "ventilate_enabled": True,
        "ventilate_only_up": True,
        "lockout": LOCKOUT_OFF,
        "window_close_return": RETURN_TARGET,
    },
    PRESET_PROTECT: {
        "ventilate_enabled": False,
        "lockout": LOCKOUT_SOFT,
        "lockout_tilted": True,
    },
}

# Presets a cover can load when it is added or edited (own values of the cover)
SETUP_SHADING_ONLY = "shading_only"
SETUP_PRESETS: dict[str, dict[str, Any]] = {
    # Only shading by ASC (e.g. an awning): no morning/evening drive, no residents,
    # self defense, window, frost, advent or party functions
    SETUP_SHADING_ONLY: {
        "up_mode": MODE_OFF,
        "down_mode": MODE_OFF,
        "shading_mode": "always",
        "sleep_close": False,
        "self_defense_mode": "off",
        "ventilate_enabled": False,
        "rain_window": False,
        "lockout": LOCKOUT_OFF,
        "frost_mode": "off",
        "advent": False,
        "party": False,
    },
}

# Several brightness sensors: which value counts
COMBINE_MAX = "max"
COMBINE_MIN = "min"
COMBINE_AVERAGE = "average"
COMBINE_MODES = (COMBINE_MAX, COMBINE_MIN, COMBINE_AVERAGE)


def combine(values: list[float], mode: str) -> float | None:
    """Highest, lowest or average value of several sensors (None: no value)."""
    if not values:
        return None
    if mode == COMBINE_MIN:
        return min(values)
    if mode == COMBINE_AVERAGE:
        return sum(values) / len(values)
    return max(values)


# Type of the cover ("shutter" = window, the stored key of older versions)
TYPE_SHUTTER = "shutter"
TYPE_WINDOW_GROUND = "window_ground"
TYPE_ROOF_WINDOW = "roof_window"
TYPE_AWNING = "awning"
TYPE_BLIND = "blind"
TYPE_DOOR = "door"
TYPE_DOOR_GROUND = "door_ground"
TYPE_CURTAIN = "curtain"
COVER_TYPES = (
    TYPE_SHUTTER,
    TYPE_WINDOW_GROUND,
    TYPE_ROOF_WINDOW,
    TYPE_AWNING,
    TYPE_BLIND,
    TYPE_DOOR,
    TYPE_DOOR_GROUND,
    TYPE_CURTAIN,
)
# Values a type brings along, unless set on the cover itself (like a window preset)
_GROUND = {"self_defense_all": True}
TYPE_VALUES: dict[str, dict[str, Any]] = {
    TYPE_WINDOW_GROUND: _GROUND,
    TYPE_ROOF_WINDOW: {"rain_protection": True, "rain_window": True},
    TYPE_DOOR: PRESET_VALUES[PRESET_TERRACE],
    TYPE_DOOR_GROUND: {**PRESET_VALUES[PRESET_TERRACE], **_GROUND},
    TYPE_CURTAIN: {
        "rain_protection": False,
        "rain_window": False,
        "wind_protection": False,
        "frost_mode": FROST_OFF,
        "self_defense_mode": SELF_DEFENSE_OFF,
    },
}

PROFILE_AND_COVER = frozenset({LEVEL_PROFILE, LEVEL_COVER})


@dataclass(frozen=True)
class Setting:
    """One setting."""

    key: str
    kind: str
    default: Any
    section: str
    stage: int = 1
    levels: frozenset[str] = ALL_LEVELS
    options: tuple[str, ...] = ()
    minimum: float | None = None
    maximum: float | None = None
    step: float = 1
    unit: str | None = None
    domains: tuple[str, ...] = ()
    device_class: str | None = None
    # Config entity created per cover ("number", "time" or "select")
    entity: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def active(self) -> bool:
        """Return True if the setting is shown in this version."""
        return self.stage <= ACTIVE_STAGE


def _pos(key: str, default: int | None, stage: int, entity: bool = False) -> Setting:
    return Setting(
        key,
        INT,
        default,
        SEC_POSITIONS,
        stage=stage,
        minimum=0,
        maximum=100,
        unit="%",
        entity="number" if entity else None,
    )


SETTINGS: tuple[Setting, ...] = (
    # --- schedule -------------------------------------------------------
    Setting("up_mode", SELECT, MODE_ASTRO, SEC_SCHEDULE, options=UP_DOWN_MODES, entity="select"),
    Setting("down_mode", SELECT, MODE_ASTRO, SEC_SCHEDULE, options=UP_DOWN_MODES, entity="select"),
    Setting("twilight_up", SELECT, TWILIGHT_REAL, SEC_SCHEDULE, options=TWILIGHTS),
    Setting("twilight_down", SELECT, TWILIGHT_REAL, SEC_SCHEDULE, options=TWILIGHTS),
    Setting("horizon_up", FLOAT, 0.0, SEC_SCHEDULE, minimum=-18, maximum=18, step=0.5, unit="°"),
    Setting("horizon_down", FLOAT, 0.0, SEC_SCHEDULE, minimum=-18, maximum=18, step=0.5, unit="°"),
    Setting("offset_up", INT, 0, SEC_SCHEDULE, minimum=-240, maximum=240, unit="min"),
    Setting("offset_down", INT, 0, SEC_SCHEDULE, minimum=-240, maximum=240, unit="min"),
    Setting("time_up_early_workday", TIME, time(5, 0), SEC_SCHEDULE, entity="time"),
    Setting("time_up_late_workday", TIME, time(8, 30), SEC_SCHEDULE, entity="time"),
    Setting("time_up_early_free", TIME, time(8, 0), SEC_SCHEDULE, entity="time"),
    Setting("time_up_late_free", TIME, time(9, 30), SEC_SCHEDULE, entity="time"),
    Setting("time_down_early_workday", TIME, time(16, 0), SEC_SCHEDULE, entity="time"),
    Setting("time_down_late_workday", TIME, time(22, 0), SEC_SCHEDULE, entity="time"),
    Setting("time_down_early_free", TIME, time(16, 0), SEC_SCHEDULE, entity="time"),
    Setting("time_down_late_free", TIME, time(22, 0), SEC_SCHEDULE, entity="time"),
    Setting("down_tomorrow_workday", BOOL, False, SEC_SCHEDULE),
    Setting("up_time_entity", ENTITY, None, SEC_SCHEDULE, domains=TIME_DOMAINS),
    Setting("down_time_entity", ENTITY, None, SEC_SCHEDULE, domains=TIME_DOMAINS),
    Setting("up_fallback", SELECT, FALLBACK_LIMIT, SEC_SCHEDULE, options=FALLBACKS),
    Setting("down_fallback", SELECT, FALLBACK_LIMIT, SEC_SCHEDULE, options=FALLBACKS),
    Setting("schedule_entity", ENTITY, None, SEC_SCHEDULE, domains=("schedule",)),
    Setting(
        "close_entity",
        ENTITY,
        None,
        SEC_SCHEDULE,
        stage=5,
        domains=("binary_sensor", "input_boolean", "switch", "light"),
    ),
    Setting("close_entity_from", TIME, None, SEC_SCHEDULE, stage=5),
    Setting("night_time", TIME, None, SEC_SCHEDULE, stage=5),
    Setting(
        "night_entity",
        ENTITY,
        None,
        SEC_SCHEDULE,
        stage=5,
        domains=("binary_sensor", "input_boolean", "switch"),
    ),
    Setting("time_source", SELECT, WINDOWS_TIMES, SEC_SCHEDULE, stage=2, options=WINDOW_SOURCES),
    Setting("calendar_open_title", TEXT, "open", SEC_SCHEDULE, stage=2),
    Setting("calendar_close_title", TEXT, "close", SEC_SCHEDULE, stage=2),
    # --- brightness and sun elevation (modes brightness/elevation) ----------
    Setting("light_logic", SELECT, LOGIC_OR, SEC_LIGHT, stage=2, options=LOGICS),
    Setting("brightness_up", INT, 500, SEC_LIGHT, stage=2, minimum=0, maximum=200000, unit="lx"),
    Setting("brightness_down", INT, 300, SEC_LIGHT, stage=2, minimum=0, maximum=200000, unit="lx"),
    Setting("brightness_duration", INT, 2, SEC_LIGHT, stage=2, minimum=0, maximum=120, unit="min"),
    Setting(
        "brightness_reverse_block", INT, 60, SEC_LIGHT, stage=2, minimum=0, maximum=720, unit="min"
    ),
    Setting(
        "elevation_source", SELECT, ELEVATION_FIXED, SEC_LIGHT, stage=2, options=ELEVATION_SOURCES
    ),
    Setting(
        "elevation_up", FLOAT, 3.0, SEC_LIGHT, stage=2, minimum=-18, maximum=60, step=0.5, unit="°"
    ),
    Setting(
        "elevation_down",
        FLOAT,
        1.0,
        SEC_LIGHT,
        stage=2,
        minimum=-18,
        maximum=60,
        step=0.5,
        unit="°",
    ),
    Setting(
        "elevation_sensor",
        ENTITY,
        None,
        SEC_LIGHT,
        stage=2,
        domains=("sensor", "input_number", "number"),
    ),
    # --- sensors --------------------------------------------------------
    Setting("workday_sensor", ENTITY, None, SEC_SENSORS, domains=("binary_sensor",)),
    Setting("workday_tomorrow_sensor", ENTITY, None, SEC_SENSORS, domains=("binary_sensor",)),
    Setting("calendar", ENTITY, None, SEC_SENSORS, stage=2, domains=("calendar",)),
    # Holidays: days with an event drive like the weekend (global, profile or cover)
    Setting("holiday_calendar", ENTITIES, (), SEC_SENSORS, domains=("calendar",)),
    Setting("holiday_title", TEXT, "", SEC_SENSORS),
    Setting(
        "brightness_sensor", ENTITIES, (), SEC_SENSORS, stage=2, domains=("sensor", "input_number")
    ),
    Setting(
        "irradiance_factor",
        INT,
        120,
        SEC_SENSORS,
        stage=2,
        minimum=50,
        maximum=250,
        unit="lx/(W/m²)",
    ),
    Setting(
        "brightness_combine",
        SELECT,
        COMBINE_MAX,
        SEC_SENSORS,
        stage=2,
        options=COMBINE_MODES,
    ),
    Setting(
        "rain_sensor",
        ENTITY,
        None,
        SEC_SENSORS,
        stage=4,
        domains=("sensor", "binary_sensor", "input_boolean", "input_number"),
    ),
    Setting("wind_sensor", ENTITY, None, SEC_SENSORS, stage=4, domains=("sensor", "input_number")),
    Setting(
        "outdoor_temperature_sensor",
        ENTITY,
        None,
        SEC_SENSORS,
        stage=3,
        domains=("sensor", "input_number", "number"),
    ),
    Setting(
        "indoor_temperature_sensor",
        ENTITY,
        None,
        SEC_SENSORS,
        stage=3,
        domains=("sensor", "input_number", "number"),
    ),
    Setting("weather_entity", ENTITY, None, SEC_SENSORS, stage=3, domains=("weather",)),
    Setting(
        "forecast_sensor",
        ENTITY,
        None,
        SEC_SENSORS,
        stage=3,
        domains=("sensor", "input_number", "number"),
    ),
    Setting(
        "forecast_low_sensor",
        ENTITY,
        None,
        SEC_SENSORS,
        stage=5,
        domains=("sensor", "input_number", "number"),
    ),
    # --- residents ------------------------------------------------------
    Setting("residents_house", ENTITIES, (), SEC_RESIDENTS, stage=3, domains=RESIDENT_DOMAINS),
    Setting(
        "residents_room",
        ENTITIES,
        (),
        SEC_RESIDENTS,
        stage=3,
        levels=COVER_ONLY,
        domains=RESIDENT_DOMAINS,
    ),
    Setting("residents_map", TEXT, None, SEC_RESIDENTS, stage=3),
    Setting(
        "residents_gone_hours", INT, 0, SEC_RESIDENTS, stage=3, minimum=0, maximum=240, unit="h"
    ),
    Setting("presence_up", SELECT, PRESENCE_ALWAYS, SEC_RESIDENTS, stage=3, options=PRESENCE_MODES),
    Setting(
        "presence_down", SELECT, PRESENCE_ALWAYS, SEC_RESIDENTS, stage=3, options=PRESENCE_MODES
    ),
    Setting("sleep_close", BOOL, True, SEC_RESIDENTS, stage=3),
    Setting("wake_open", BOOL, True, SEC_RESIDENTS, stage=3),
    Setting("sleep_allow_open", BOOL, False, SEC_RESIDENTS, stage=3),
    Setting("sleep_allow_ventilate", BOOL, False, SEC_RESIDENTS, stage=3),
    Setting("sleep_allow_shading", BOOL, False, SEC_RESIDENTS, stage=3),
    Setting(
        "self_defense_mode",
        SELECT,
        SELF_DEFENSE_GONE,
        SEC_RESIDENTS,
        stage=3,
        options=SELF_DEFENSE_MODES,
    ),
    Setting(
        "self_defense_delay", INT, 5, SEC_RESIDENTS, stage=3, minimum=0, maximum=240, unit="min"
    ),
    Setting("self_defense_all", BOOL, False, SEC_RESIDENTS, stage=3),
    Setting(
        "guest_entities",
        ENTITIES,
        (),
        SEC_RESIDENTS,
        stage=3,
        levels=COVER_ONLY,
        domains=("person", "device_tracker", "binary_sensor", "input_boolean", "switch", "zone"),
    ),
    Setting("guest_mode", SELECT, GUEST_NO_MORNING, SEC_RESIDENTS, stage=3, options=GUEST_MODES),
    # --- positions ------------------------------------------------------
    _pos("pos_open", 100, 1, entity=True),
    _pos("pos_closed", 0, 1, entity=True),
    _pos("pos_sleep", None, 3),
    _pos("pos_ventilate", 50, 2),
    _pos("pos_comfort", 70, 2),
    _pos("pos_shading", 30, 3, entity=True),
    _pos("pos_shading_alt", None, 3),
    _pos("pos_glare", 40, 5),
    _pos("pos_privacy", 50, 2),
    _pos("pos_privacy_up", None, 2),
    _pos("pos_rain_window", 0, 4),
    _pos("pos_wind", 0, 4),
    _pos("pos_frost", None, 4),
    _pos("pos_rain", 0, 4),
    _pos("pos_hail", None, 4),
    _pos("pos_night", None, 5),
    _pos("pos_advent", None, 5),
    _pos("pos_emergency", 100, 5),
    _pos("pos_awning", 100, 5),
    Setting(
        "cover_type",
        SELECT,
        TYPE_SHUTTER,
        SEC_POSITIONS,
        stage=5,
        levels=COVER_ONLY,
        options=COVER_TYPES,
    ),
    Setting("tolerance", INT, 2, SEC_POSITIONS, minimum=0, maximum=20, unit="%"),
    Setting("invert", BOOL, False, SEC_POSITIONS, levels=COVER_ONLY),
    Setting(
        "position_entity",
        ENTITY,
        None,
        SEC_POSITIONS,
        levels=COVER_ONLY,
        domains=("sensor", "number", "input_number"),
    ),
    # --- window contacts ------------------------------------------------
    Setting(
        "window_open_sensor",
        ENTITIES,
        (),
        SEC_WINDOW,
        stage=2,
        levels=COVER_ONLY,
        domains=("binary_sensor",),
    ),
    Setting(
        "window_tilted_sensor",
        ENTITIES,
        (),
        SEC_WINDOW,
        stage=2,
        levels=COVER_ONLY,
        domains=("binary_sensor",),
    ),
    Setting(
        "window_state_sensor",
        ENTITIES,
        (),
        SEC_WINDOW,
        stage=2,
        levels=COVER_ONLY,
        domains=("sensor", "input_select", "select"),
    ),
    Setting("window_value_open", TEXT, "open", SEC_WINDOW, stage=2),
    Setting("window_value_tilted", TEXT, "tilted", SEC_WINDOW, stage=2),
    Setting(
        "window_preset",
        SELECT,
        PRESET_CUSTOM,
        SEC_WINDOW,
        stage=5,
        levels=PROFILE_AND_COVER,
        options=WINDOW_PRESETS,
    ),
    Setting("ventilate_enabled", BOOL, True, SEC_WINDOW, stage=2),
    Setting("ventilate_only_up", BOOL, True, SEC_WINDOW, stage=2),
    Setting("window_open_delay", INT, 0, SEC_WINDOW, stage=2, minimum=0, maximum=600, unit="s"),
    Setting("window_close_delay", INT, 0, SEC_WINDOW, stage=2, minimum=0, maximum=600, unit="s"),
    Setting(
        "window_close_return", SELECT, RETURN_TARGET, SEC_WINDOW, stage=2, options=WINDOW_RETURNS
    ),
    Setting("lockout", SELECT, LOCKOUT_OFF, SEC_WINDOW, stage=2, options=LOCKOUTS),
    Setting("lockout_tilted", BOOL, False, SEC_WINDOW, stage=2),
    # --- shading ----------------------------------------------------------
    Setting(
        "shading_mode",
        SELECT,
        PRESENCE_OFF,
        SEC_SHADING,
        stage=3,
        options=PRESENCE_MODES,
        entity="select",
    ),
    Setting(
        "shading_strategy",
        SELECT,
        STRATEGY_CONDITIONS,
        SEC_SHADING,
        stage=5,
        options=SHADING_STRATEGIES,
        entity="select",
    ),
    Setting(
        "shading_smart_temp",
        FLOAT,
        23.0,
        SEC_SHADING,
        stage=5,
        minimum=-10,
        maximum=45,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "shading_smart_low",
        FLOAT,
        10.0,
        SEC_SHADING,
        stage=5,
        minimum=-30,
        maximum=40,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "shading_azimuth_start", INT, 105, SEC_SHADING, stage=3, minimum=0, maximum=360, unit="°"
    ),
    Setting(
        "shading_azimuth_end", INT, 255, SEC_SHADING, stage=3, minimum=0, maximum=360, unit="°"
    ),
    Setting(
        "shading_elevation_min",
        FLOAT,
        25.0,
        SEC_SHADING,
        stage=3,
        minimum=-10,
        maximum=90,
        step=0.5,
        unit="°",
    ),
    Setting(
        "shading_elevation_max",
        FLOAT,
        90.0,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=90,
        step=0.5,
        unit="°",
    ),
    Setting(
        "shading_brightness_sensor",
        ENTITIES,
        (),
        SEC_SHADING,
        stage=3,
        domains=("sensor", "input_number", "number"),
    ),
    Setting(
        "shading_brightness_start",
        INT,
        35000,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    Setting(
        "shading_brightness_end",
        INT,
        20000,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    Setting(
        "shading_brightness_average",
        INT,
        0,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=60,
        unit="min",
    ),
    # Threshold by the season (winter = shading_brightness_start), lowest at sunrise/sunset
    Setting("shading_brightness_adaptive", BOOL, False, SEC_SHADING, stage=5),
    Setting(
        "shading_brightness_summer",
        INT,
        50000,
        SEC_SHADING,
        stage=5,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    Setting(
        "shading_brightness_min",
        INT,
        20000,
        SEC_SHADING,
        stage=5,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    # Low sun: a lower threshold below this elevation (shading and glare)
    Setting(
        "shading_low_sun_elevation",
        FLOAT,
        None,
        SEC_SHADING,
        stage=5,
        minimum=0,
        maximum=45,
        step=0.5,
        unit="°",
    ),
    Setting(
        "shading_low_sun_brightness",
        INT,
        3500,
        SEC_SHADING,
        stage=5,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    Setting(
        "shading_temp_out_min",
        FLOAT,
        18.0,
        SEC_SHADING,
        stage=3,
        minimum=-30,
        maximum=50,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "shading_temp_in_min",
        FLOAT,
        None,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=40,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "shading_forecast_min",
        FLOAT,
        None,
        SEC_SHADING,
        stage=3,
        minimum=-30,
        maximum=50,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "shading_temp_hysteresis",
        FLOAT,
        1.0,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=10,
        step=0.5,
        unit="K",
    ),
    Setting(
        "shading_weather_conditions",
        MULTI,
        ("sunny", "partlycloudy"),
        SEC_SHADING,
        stage=3,
        options=WEATHER_CONDITIONS,
    ),
    Setting(
        "shading_sensor",
        ENTITY,
        None,
        SEC_SHADING,
        stage=3,
        domains=("binary_sensor", "input_boolean", "switch"),
    ),
    Setting(
        "shading_must",
        MULTI,
        SHADING_CONDITIONS,
        SEC_SHADING,
        stage=3,
        options=SHADING_CONDITIONS,
    ),
    Setting("shading_any", MULTI, (), SEC_SHADING, stage=3, options=SHADING_CONDITIONS),
    Setting(
        "shading_delay_start", INT, 10, SEC_SHADING, stage=3, minimum=0, maximum=240, unit="min"
    ),
    Setting("shading_delay_end", INT, 20, SEC_SHADING, stage=3, minimum=0, maximum=240, unit="min"),
    Setting("shading_end_sun_leaves", BOOL, True, SEC_SHADING, stage=3),
    Setting("shading_end_open", BOOL, True, SEC_SHADING, stage=3),
    Setting("shading_only_down", BOOL, True, SEC_SHADING, stage=3),
    Setting("shading_time_start", TIME, None, SEC_SHADING, stage=3),
    Setting("shading_time_end", TIME, None, SEC_SHADING, stage=3),
    # Several windows, e.g. "09:00-13:00 14:00-18:00" (instead of start/end)
    Setting("shading_time_slots", TEXT, None, SEC_SHADING, stage=5),
    Setting(
        "heat_protection_temp",
        FLOAT,
        None,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=50,
        step=0.5,
        unit="°C",
    ),
    Setting("hot_day", BOOL, False, SEC_SHADING, stage=3),
    Setting(
        "hot_day_temp",
        FLOAT,
        26.0,
        SEC_SHADING,
        stage=3,
        minimum=0,
        maximum=50,
        step=0.5,
        unit="°C",
    ),
    Setting("hot_day_sunny", BOOL, True, SEC_SHADING, stage=3),
    Setting("window_azimuth", INT, None, SEC_SHADING, stage=3, minimum=0, maximum=360, unit="°"),
    Setting("horizon", TEXT, None, SEC_SHADING, stage=5, levels=COVER_ONLY),
    Setting(
        "window_sill",
        INT,
        None,
        SEC_SHADING,
        stage=5,
        levels=COVER_ONLY,
        minimum=0,
        maximum=500,
        unit="cm",
    ),
    Setting(
        "window_height",
        INT,
        None,
        SEC_SHADING,
        stage=5,
        levels=COVER_ONLY,
        minimum=10,
        maximum=600,
        unit="cm",
    ),
    Setting(
        "sun_depth", FLOAT, None, SEC_SHADING, stage=5, minimum=0, maximum=20, step=0.1, unit="m"
    ),
    Setting("glare", BOOL, False, SEC_SHADING, stage=5),
    Setting(
        "glare_brightness_start",
        INT,
        50000,
        SEC_SHADING,
        stage=5,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    Setting(
        "glare_brightness_end",
        INT,
        35000,
        SEC_SHADING,
        stage=5,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    Setting("glare_delay_start", INT, 5, SEC_SHADING, stage=5, minimum=0, maximum=240, unit="min"),
    Setting("glare_delay_end", INT, 20, SEC_SHADING, stage=5, minimum=0, maximum=240, unit="min"),
    # Heat build-up: shading never closes further than this
    Setting("shading_min_open", INT, None, SEC_SHADING, stage=5, minimum=0, maximum=50, unit="%"),
    # Covers of one group share the lowest shading position
    Setting("shading_group", TEXT, None, SEC_SHADING, stage=5, levels=PROFILE_AND_COVER),
    # Winter sun: open while the sun warms the room
    Setting("solar_gain", BOOL, False, SEC_SHADING, stage=5),
    Setting(
        "solar_gain_temp_in",
        FLOAT,
        22.0,
        SEC_SHADING,
        stage=5,
        minimum=5,
        maximum=35,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "away_heat_offset",
        FLOAT,
        0.0,
        SEC_SHADING,
        stage=5,
        minimum=0,
        maximum=10,
        step=0.5,
        unit="K",
    ),
    Setting(
        "shading_alt_entity",
        ENTITY,
        None,
        SEC_SHADING,
        stage=3,
        domains=("binary_sensor", "input_boolean", "switch"),
    ),
    # --- tilt (slats) -----------------------------------------------------
    Setting("tilt_entity", ENTITY, None, SEC_TILT, stage=3, levels=COVER_ONLY, domains=("cover",)),
    *(
        Setting(f"tilt_{name}", INT, None, SEC_TILT, stage=3, minimum=0, maximum=100, unit="%")
        for name in ("open", "closed", "sleep", "ventilate", "comfort", "shading", "privacy")
    ),
    Setting("tilt_shading_steps", TEXT, None, SEC_TILT, stage=3),
    Setting("tilt_auto", BOOL, False, SEC_TILT, stage=3),
    Setting("tilt_slat_ratio", FLOAT, 0.9, SEC_TILT, stage=3, minimum=0.3, maximum=2.0, step=0.05),
    Setting("tilt_horizontal", INT, 100, SEC_TILT, stage=3, minimum=0, maximum=100, unit="%"),
    Setting("tilt_vertical", INT, 0, SEC_TILT, stage=3, minimum=0, maximum=100, unit="%"),
    Setting("tilt_mode", SELECT, TILT_STANDSTILL, SEC_TILT, stage=3, options=TILT_MODES),
    Setting("tilt_delay", INT, 2, SEC_TILT, stage=3, minimum=0, maximum=120, unit="s"),
    Setting("tilt_timeout", INT, 120, SEC_TILT, stage=3, minimum=5, maximum=600, unit="s"),
    Setting("tilt_close_first", BOOL, False, SEC_TILT, stage=3),
    Setting("tilt_tolerance", INT, 2, SEC_TILT, stage=3, minimum=0, maximum=20, unit="%"),
    # Look through: slats horizontal this long after the end of the shading began
    Setting("tilt_look_through", INT, None, SEC_TILT, stage=5, minimum=0, maximum=240, unit="min"),
    # --- weather protection ----------------------------------------------
    # Order of the page: rain at the open window (the most important), wind,
    # frost, then waterdrops (rain protection without a window)
    Setting("rain_window", BOOL, True, SEC_PROTECTION, stage=4),
    Setting(
        "rain_window_trigger",
        SELECT,
        RAIN_WINDOW_RAIN_START,
        SEC_PROTECTION,
        stage=4,
        options=RAIN_WINDOW_TRIGGERS,
    ),
    Setting("rain_window_soon", BOOL, False, SEC_PROTECTION, stage=4),
    Setting(
        "rain_window_tilted", SELECT, TILTED_HALF, SEC_PROTECTION, stage=4, options=TILTED_COUNTS
    ),
    Setting(
        "rain_window_threshold",
        FLOAT,
        None,
        SEC_PROTECTION,
        stage=4,
        minimum=0,
        maximum=100,
        step=0.1,
        unit="mm",
    ),
    Setting(
        "rain_window_lockout",
        SELECT,
        RAIN_LOCKOUT_WINS,
        SEC_PROTECTION,
        stage=4,
        options=RAIN_LOCKOUT_MODES,
    ),
    Setting(
        "rain_window_lockout_min",
        INT,
        20,
        SEC_PROTECTION,
        stage=4,
        minimum=0,
        maximum=100,
        unit="%",
    ),
    Setting(
        "rain_window_return",
        SELECT,
        RETURN_PREVIOUS,
        SEC_PROTECTION,
        stage=4,
        options=WINDOW_RETURNS,
    ),
    Setting("wind_protection", BOOL, False, SEC_PROTECTION, stage=4),
    Setting(
        "wind_threshold",
        FLOAT,
        50.0,
        SEC_PROTECTION,
        stage=4,
        minimum=0,
        maximum=300,
        step=1,
        unit="km/h",
    ),
    Setting("wind_mode", SELECT, WIND_POSITION, SEC_PROTECTION, stage=5, options=WIND_MODES),
    Setting(
        "wind_hysteresis",
        FLOAT,
        20.0,
        SEC_PROTECTION,
        stage=4,
        minimum=0,
        maximum=300,
        step=1,
        unit="km/h",
    ),
    Setting("wind_delay_start", INT, 0, SEC_PROTECTION, stage=4, minimum=0, maximum=60, unit="min"),
    Setting("wind_delay_end", INT, 10, SEC_PROTECTION, stage=4, minimum=0, maximum=240, unit="min"),
    Setting("frost_mode", SELECT, FROST_OFF, SEC_PROTECTION, stage=4, options=FROST_MODES),
    Setting(
        "frost_temp",
        FLOAT,
        2.0,
        SEC_PROTECTION,
        stage=4,
        minimum=-20,
        maximum=10,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "frost_hysteresis",
        FLOAT,
        1.0,
        SEC_PROTECTION,
        stage=4,
        minimum=0,
        maximum=10,
        step=0.5,
        unit="K",
    ),
    Setting("rain_protection", BOOL, False, SEC_PROTECTION, stage=4),
    # Weather warnings (e.g. DWD, Meteoalarm): storm counts as wind, hail closes
    Setting(
        "storm_entities",
        ENTITIES,
        (),
        SEC_PROTECTION,
        stage=4,
        levels=GLOBAL_ONLY,
        domains=("binary_sensor", "sensor", "input_boolean", "switch"),
    ),
    Setting(
        "hail_entities",
        ENTITIES,
        (),
        SEC_PROTECTION,
        stage=4,
        levels=GLOBAL_ONLY,
        domains=("binary_sensor", "sensor", "input_boolean", "switch"),
    ),
    Setting(
        "warning_level",
        INT,
        2,
        SEC_PROTECTION,
        stage=4,
        levels=GLOBAL_ONLY,
        minimum=1,
        maximum=10,
    ),
    Setting("hail_protection", BOOL, True, SEC_PROTECTION, stage=4),
    Setting(
        "rain_threshold",
        FLOAT,
        0.0,
        SEC_PROTECTION,
        stage=4,
        minimum=0,
        maximum=100,
        step=0.1,
        unit="mm",
    ),
    # Rain sensor state "soon" (DWD rain warning status): already protect
    Setting("rain_soon", BOOL, False, SEC_PROTECTION, stage=4),
    Setting(
        "rain_hysteresis",
        FLOAT,
        0.0,
        SEC_PROTECTION,
        stage=4,
        minimum=0,
        maximum=100,
        step=0.1,
        unit="mm",
    ),
    Setting(
        "rain_delay_start", INT, 0, SEC_PROTECTION, stage=4, minimum=0, maximum=120, unit="min"
    ),
    Setting("rain_delay_end", INT, 15, SEC_PROTECTION, stage=4, minimum=0, maximum=240, unit="min"),
    Setting(
        "close_above_temp",
        FLOAT,
        None,
        SEC_PROTECTION,
        stage=5,
        minimum=-30,
        maximum=60,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "close_below_temp",
        FLOAT,
        None,
        SEC_PROTECTION,
        stage=5,
        minimum=-40,
        maximum=40,
        step=0.5,
        unit="°C",
    ),
    Setting(
        "winter_temp",
        FLOAT,
        12.0,
        SEC_PROTECTION,
        stage=5,
        levels=GLOBAL_ONLY,
        minimum=-20,
        maximum=30,
        step=0.5,
        unit="°C",
    ),
    # --- force, party, advent, trigger, wiggle, hardware lock ---------------
    *(
        Setting(
            f"force_{name}",
            ENTITY,
            None,
            SEC_SPECIAL,
            stage=4,
            levels=COVER_ONLY,
            domains=("binary_sensor", "input_boolean", "switch"),
        )
        for name in ("close", "open", "ventilate", "shading")
    ),
    Setting("force_return", BOOL, True, SEC_SPECIAL, stage=4),
    Setting(
        "pause_entity",
        ENTITY,
        None,
        SEC_SPECIAL,
        stage=4,
        levels=COVER_ONLY,
        domains=("binary_sensor", "input_boolean", "switch"),
    ),
    # Pause switch turns itself off after this time (empty = until switched off)
    Setting(
        "pause_duration",
        INT,
        None,
        SEC_SPECIAL,
        stage=5,
        minimum=1,
        maximum=1440,
        unit="min",
        entity="number",
    ),
    Setting("party", BOOL, True, SEC_SPECIAL, stage=4),
    Setting("advent", BOOL, True, SEC_SPECIAL, stage=4),
    Setting(
        "advent_start", SELECT, ADVENT_FIRST_SUNDAY, SEC_SPECIAL, stage=4, options=ADVENT_STARTS
    ),
    Setting("advent_start_date", TEXT, None, SEC_SPECIAL, stage=4),
    Setting("advent_end", SELECT, ADVENT_EPIPHANY, SEC_SPECIAL, stage=4, options=ADVENT_ENDS),
    Setting("advent_end_date", TEXT, None, SEC_SPECIAL, stage=4),
    Setting("trigger_entity", ENTITY, None, SEC_SPECIAL, stage=4, levels=COVER_ONLY),
    Setting("trigger_value", TEXT, "on", SEC_SPECIAL, stage=4, levels=COVER_ONLY),
    Setting(
        "trigger_position",
        INT,
        None,
        SEC_SPECIAL,
        stage=4,
        levels=COVER_ONLY,
        minimum=0,
        maximum=100,
        unit="%",
    ),
    Setting("trigger_value2", TEXT, None, SEC_SPECIAL, stage=4, levels=COVER_ONLY),
    Setting(
        "trigger_position2",
        INT,
        None,
        SEC_SPECIAL,
        stage=4,
        levels=COVER_ONLY,
        minimum=0,
        maximum=100,
        unit="%",
    ),
    Setting("trigger_return", BOOL, True, SEC_SPECIAL, stage=4, levels=COVER_ONLY),
    # TV privacy: a TV on in the dark -> the cover goes down to the TV position
    Setting(
        "tv_entities",
        ENTITIES,
        (),
        SEC_SPECIAL,
        stage=4,
        levels=COVER_ONLY,
        domains=("media_player", "binary_sensor", "switch", "input_boolean", "sensor", "remote"),
    ),
    Setting("tv_brightness", INT, 1000, SEC_SPECIAL, stage=4, minimum=0, maximum=200000, unit="lx"),
    Setting("tv_power", INT, 20, SEC_SPECIAL, stage=4, minimum=1, maximum=2000, unit="W"),
    Setting("pos_tv", INT, None, SEC_SPECIAL, stage=4, minimum=0, maximum=100, unit="%"),
    Setting("tv_return", BOOL, True, SEC_SPECIAL, stage=4),
    # Wake-up light: open in steps before the alarm of the phone
    Setting(
        "wake_entity",
        ENTITY,
        None,
        SEC_SPECIAL,
        stage=4,
        levels=COVER_ONLY,
        domains=("sensor", "input_datetime"),
    ),
    Setting("wake_minutes", INT, 15, SEC_SPECIAL, stage=4, minimum=0, maximum=120, unit="min"),
    Setting("wake_steps", INT, 3, SEC_SPECIAL, stage=4, minimum=1, maximum=10),
    Setting("pos_wake", INT, None, SEC_SPECIAL, stage=4, minimum=0, maximum=100, unit="%"),
    Setting("summer_no_close", BOOL, False, SEC_SPECIAL, stage=5),
    Setting("summer_start", TEXT, "1.5.", SEC_SPECIAL, stage=5, levels=GLOBAL_ONLY),
    Setting("summer_end", TEXT, "30.9.", SEC_SPECIAL, stage=5, levels=GLOBAL_ONLY),
    Setting(
        "emergency_entities",
        ENTITIES,
        (),
        SEC_SPECIAL,
        stage=5,
        levels=GLOBAL_ONLY,
        domains=("binary_sensor", "input_boolean", "switch", "siren", "alarm_control_panel"),
    ),
    # Emergency / alarm: at once by default, optionally only when the input stays on
    Setting(
        "emergency_delay",
        INT,
        0,
        SEC_SPECIAL,
        stage=5,
        levels=GLOBAL_ONLY,
        minimum=0,
        maximum=60,
        unit="min",
    ),
    # Smoke: the input must stay on this long (a short false alarm moves nothing)
    Setting(
        "smoke_entities",
        ENTITIES,
        (),
        SEC_SPECIAL,
        stage=5,
        levels=GLOBAL_ONLY,
        domains=("binary_sensor", "input_boolean", "switch", "siren", "alarm_control_panel"),
    ),
    Setting(
        "smoke_delay",
        INT,
        3,
        SEC_SPECIAL,
        stage=5,
        levels=GLOBAL_ONLY,
        minimum=0,
        maximum=60,
        unit="min",
    ),
    Setting("emergency_latch", BOOL, True, SEC_SPECIAL, stage=5, levels=GLOBAL_ONLY),
    # Panic: every cover closes at once
    Setting(
        "panic_entities",
        ENTITIES,
        (),
        SEC_SPECIAL,
        stage=5,
        levels=GLOBAL_ONLY,
        domains=("binary_sensor", "input_boolean", "switch", "button", "input_button", "event"),
    ),
    Setting("panic_latch", BOOL, True, SEC_SPECIAL, stage=5, levels=GLOBAL_ONLY),
    Setting("holiday_shift", INT, 30, SEC_SPECIAL, stage=5, minimum=0, maximum=120, unit="min"),
    # Presence simulation: random drives by day while the switch Holiday is on
    Setting("holiday_simulation", BOOL, False, SEC_SPECIAL, stage=5),
    Setting("holiday_sim_drives", INT, 2, SEC_SPECIAL, stage=5, minimum=1, maximum=6),
    # Maintenance: drives until a service is due (0 = off), calibration of timed covers
    Setting("maintenance_drives", INT, 0, SEC_DRIVE, stage=5, minimum=0, maximum=100000),
    Setting("calibrate_days", INT, 7, SEC_DRIVE, stage=5, minimum=0, maximum=60, unit="d"),
    Setting("wiggle_value", INT, 5, SEC_SPECIAL, stage=4, minimum=1, maximum=50, unit="%"),
    Setting("wiggle_wait", INT, 5, SEC_SPECIAL, stage=4, minimum=1, maximum=120, unit="s"),
    Setting(
        "lockout_entity",
        ENTITY,
        None,
        SEC_SPECIAL,
        stage=4,
        levels=COVER_ONLY,
        domains=("switch", "lock", "input_boolean"),
    ),
    # --- extra conditions and actions -----------------------------------
    *(
        Setting(f"condition_{name}", CONDITION, None, SEC_EXTRA, stage=4)
        for name in ("all", "open", "close", "ventilate", "shading")
    ),
    *(
        Setting(f"action_{name}", ACTION, None, SEC_EXTRA, stage=4)
        for name in ("drive", "manual", "override_end", "rain_window", "lockout")
    ),
    # Notifications to phones (Home Assistant app, with buttons) and in Home Assistant
    Setting("notify_services", TEXT, "", SEC_EXTRA, stage=4, levels=GLOBAL_ONLY),
    Setting("notify_persistent", BOOL, False, SEC_EXTRA, stage=4, levels=GLOBAL_ONLY),
    Setting("notify_rain", BOOL, True, SEC_EXTRA, stage=4, levels=GLOBAL_ONLY),
    Setting("notify_stuck", BOOL, True, SEC_EXTRA, stage=4, levels=GLOBAL_ONLY),
    Setting("notify_alarm", BOOL, True, SEC_EXTRA, stage=4, levels=GLOBAL_ONLY),
    Setting("notify_warning", BOOL, True, SEC_EXTRA, stage=4, levels=GLOBAL_ONLY),
    Setting("notify_maintenance", BOOL, True, SEC_EXTRA, stage=4, levels=GLOBAL_ONLY),
    # --- privacy ----------------------------------------------------------
    Setting(
        "privacy_up_mode", SELECT, PRIVACY_BY_BOTH, SEC_PRIVACY, stage=2, options=PRIVACY_UP_MODES
    ),
    Setting("privacy_up_minutes", INT, 0, SEC_PRIVACY, stage=2, minimum=0, maximum=240, unit="min"),
    # Day off: morning privacy from the workday time on, until the morning drive of the day off
    Setting("privacy_up_workday", BOOL, False, SEC_PRIVACY, stage=2),
    Setting(
        "privacy_up_brightness",
        INT,
        None,
        SEC_PRIVACY,
        stage=5,
        minimum=0,
        maximum=200000,
        unit="lx",
    ),
    Setting(
        "privacy_down_minutes", INT, 0, SEC_PRIVACY, stage=2, minimum=0, maximum=240, unit="min"
    ),
    Setting(
        "privacy_brightness", INT, None, SEC_PRIVACY, stage=2, minimum=0, maximum=200000, unit="lx"
    ),
    # --- drive behaviour ------------------------------------------------
    Setting("delay_fixed", INT, 0, SEC_DRIVE, minimum=0, maximum=3600, unit="s"),
    Setting("delay_random", INT, 0, SEC_DRIVE, minimum=0, maximum=3600, unit="s"),
    Setting("drive_time", INT, 60, SEC_DRIVE, minimum=5, maximum=600, unit="s"),
    Setting("drive_min_interval", INT, 0, SEC_DRIVE, minimum=0, maximum=240, unit="min"),
    # Covers without a position: intermediate positions by the travel time
    Setting("timed_position", BOOL, False, SEC_DRIVE, stage=5),
    Setting(
        "travel_time_up",
        FLOAT,
        None,
        SEC_DRIVE,
        stage=5,
        minimum=1,
        maximum=600,
        step=0.5,
        unit="s",
    ),
    Setting(
        "travel_time_down",
        FLOAT,
        None,
        SEC_DRIVE,
        stage=5,
        minimum=1,
        maximum=600,
        step=0.5,
        unit="s",
    ),
    Setting("open_never_down", BOOL, True, SEC_DRIVE),
    Setting("close_never_up", BOOL, True, SEC_DRIVE),
    Setting("recovery", SELECT, RECOVERY_FAILURE, SEC_DRIVE, stage=5, options=RECOVERY_MODES),
    Setting("logbook", BOOL, True, SEC_DRIVE, stage=5),
    Setting("drive_check", BOOL, True, SEC_DRIVE, stage=5),
    Setting("panel", BOOL, False, SEC_SUMMARY, stage=5, levels=GLOBAL_ONLY),
    # Debug log: why ASC does what it does, into the log and the diagnostics
    Setting("debug_log", BOOL, PRERELEASE, SEC_SUMMARY, stage=5, levels=GLOBAL_ONLY),
    # Every cover setting also as an entity (number, switch, select ...) on a device per page
    Setting("setting_entities", BOOL, False, SEC_SUMMARY, stage=5, levels=GLOBAL_ONLY),
    Setting(
        "view_mode", SELECT, VIEW_EASY, SEC_SUMMARY, stage=5, levels=GLOBAL_ONLY, options=VIEW_MODES
    ),
    Setting(
        "drive_stagger",
        INT,
        0,
        SEC_DRIVE,
        stage=5,
        levels=GLOBAL_ONLY,
        minimum=0,
        maximum=120,
        unit="s",
    ),
    # No drive in the other direction shortly before the scheduled drives
    Setting("block_before_up", INT, 0, SEC_SCHEDULE, stage=5, minimum=0, maximum=240, unit="min"),
    Setting("block_before_down", INT, 0, SEC_SCHEDULE, stage=5, minimum=0, maximum=240, unit="min"),
    Setting("quiet_start", TIME, None, SEC_DRIVE, stage=5),
    Setting("quiet_end", TIME, None, SEC_DRIVE, stage=5),
    Setting(
        "quiet_start_entity", ENTITY, None, SEC_DRIVE, stage=5, domains=("input_datetime", "time")
    ),
    Setting(
        "quiet_end_entity", ENTITY, None, SEC_DRIVE, stage=5, domains=("input_datetime", "time")
    ),
    Setting("quiet_window", BOOL, True, SEC_DRIVE, stage=5),
    Setting(
        "command_gap",
        FLOAT,
        0.0,
        SEC_DRIVE,
        stage=5,
        levels=GLOBAL_ONLY,
        minimum=0,
        maximum=30,
        step=0.5,
        unit="s",
    ),
    # --- manual override ------------------------------------------------
    Setting(
        "override_blocks",
        MULTI,
        (KIND_VENTILATE, KIND_SHADING),
        SEC_OVERRIDE,
        options=DRIVE_KINDS,
    ),
    Setting("override_reset", SELECT, RESET_MINUTES, SEC_OVERRIDE, options=RESET_MODES),
    Setting("override_minutes", INT, 20, SEC_OVERRIDE, minimum=1, maximum=1440, unit="min"),
    Setting("override_reset_time", TIME, time(3, 0), SEC_OVERRIDE),
    Setting("override_return", BOOL, False, SEC_OVERRIDE),
    Setting("manual_counts_open", BOOL, True, SEC_OVERRIDE),
    Setting("manual_counts_close", BOOL, True, SEC_OVERRIDE),
    Setting("manual_known", BOOL, False, SEC_OVERRIDE, stage=5),
)

# Settings that are also config entities on the cover device (besides those
# marked in the list above): the values changed most often
DEVICE_ENTITIES = {
    "brightness_up": "number",
    "brightness_down": "number",
    "pos_ventilate": "number",
    "pos_sleep": "number",
    "pos_comfort": "number",
    "shading_azimuth_start": "number",
    "shading_azimuth_end": "number",
    "shading_elevation_min": "number",
    "shading_elevation_max": "number",
    "shading_brightness_start": "number",
    "shading_brightness_end": "number",
    "shading_temp_out_min": "number",
    "party": "switch",
    "advent": "switch",
}
SETTINGS = tuple(
    replace(s, entity=DEVICE_ENTITIES[s.key]) if s.key in DEVICE_ENTITIES else s for s in SETTINGS
)
BY_KEY: dict[str, Setting] = {s.key: s for s in SETTINGS}

# Platform of the config entity of a cover setting by its kind (entity
# pickers, lists, conditions and actions stay in the dialog)
_PLATFORMS = {
    BOOL: "switch",
    INT: "number",
    FLOAT: "number",
    SELECT: "select",
    TIME: "time",
    TEXT: "text",
}


def entity_platform(setting: Setting) -> str | None:
    """Platform of the config entity of a cover setting (None: dialog only)."""
    return setting.entity or _PLATFORMS.get(setting.kind)


def device_settings(platform: str) -> list[Setting]:
    """Cover settings shown as config entities of one platform."""
    return [s for s in settings_for(LEVEL_COVER) if entity_platform(s) == platform]


def settings_for(
    level: str, section: str | None = None, *, only_active: bool = True
) -> list[Setting]:
    """Return the settings that can be set on a level (optionally one section)."""
    return [
        s
        for s in SETTINGS
        if level in s.levels
        and (section is None or s.section == section)
        and (s.active or not only_active)
    ]


def sections_for(level: str) -> list[str]:
    """Return the sections that have at least one active setting on a level."""
    return [sec for sec in SECTIONS if settings_for(level, sec)]


# --- groups on a settings page (collapsed sections in the forms) -----------

GROUP_EXPERT = "expert"

# Fields not listed stay at the top of the page (the basics, always open).
# The expert group is always the last one.
GROUPS: dict[str, dict[str, tuple[str, ...]]] = {
    SEC_SCHEDULE: {
        "astro": (
            "twilight_up",
            "twilight_down",
            "horizon_up",
            "horizon_down",
            "offset_up",
            "offset_down",
        ),
        "sources": (
            "up_time_entity",
            "down_time_entity",
            "up_fallback",
            "down_fallback",
            "schedule_entity",
            "time_source",
            "calendar_open_title",
            "calendar_close_title",
        ),
        "night": ("close_entity", "close_entity_from", "night_time", "night_entity"),
        GROUP_EXPERT: ("down_tomorrow_workday", "block_before_up", "block_before_down"),
    },
    SEC_SENSORS: {
        "calendars": ("workday_tomorrow_sensor", "calendar", "holiday_calendar", "holiday_title"),
        "forecast": ("forecast_sensor", "forecast_low_sensor"),
        GROUP_EXPERT: ("irradiance_factor", "brightness_combine"),
    },
    SEC_POSITIONS: {
        "more": (
            "pos_comfort",
            "pos_shading_alt",
            "pos_glare",
            "pos_privacy",
            "pos_privacy_up",
            "pos_night",
            "pos_advent",
            "pos_awning",
        ),
        "protect": (
            "pos_rain_window",
            "pos_wind",
            "pos_frost",
            "pos_rain",
            "pos_hail",
            "pos_emergency",
        ),
        GROUP_EXPERT: ("tolerance", "position_entity"),
    },
    SEC_DRIVE: {
        "times": ("drive_time", "timed_position", "travel_time_up", "travel_time_down"),
        "quiet": (
            "quiet_start",
            "quiet_end",
            "quiet_start_entity",
            "quiet_end_entity",
            "quiet_window",
        ),
        "maintenance": ("maintenance_drives", "calibrate_days"),
        GROUP_EXPERT: (
            "drive_min_interval",
            "drive_stagger",
            "command_gap",
            "drive_check",
            "logbook",
        ),
    },
    SEC_LIGHT: {GROUP_EXPERT: ("brightness_reverse_block",)},
    SEC_WINDOW: {
        "behaviour": (
            "ventilate_only_up",
            "window_open_delay",
            "window_close_delay",
            "window_close_return",
        ),
        GROUP_EXPERT: ("window_value_open", "window_value_tilted"),
    },
    SEC_RESIDENTS: {
        "sleep": ("sleep_allow_open", "sleep_allow_ventilate", "sleep_allow_shading"),
        "defense": ("self_defense_mode", "self_defense_delay", "self_defense_all"),
        GROUP_EXPERT: ("residents_map", "residents_gone_hours"),
    },
    SEC_SHADING: {
        "sun": (
            "shading_azimuth_start",
            "shading_azimuth_end",
            "shading_elevation_min",
            "shading_elevation_max",
            "window_azimuth",
            "sun_depth",
            "horizon",
            "window_sill",
            "window_height",
            "shading_end_sun_leaves",
            "shading_low_sun_elevation",
            "shading_low_sun_brightness",
        ),
        "brightness": (
            "shading_brightness_sensor",
            "shading_brightness_average",
            "shading_brightness_adaptive",
            "shading_brightness_summer",
            "shading_brightness_min",
        ),
        "temperature": (
            "shading_smart_temp",
            "shading_smart_low",
            "shading_temp_in_min",
            "shading_forecast_min",
            "shading_temp_hysteresis",
            "shading_weather_conditions",
            "heat_protection_temp",
            "hot_day",
            "hot_day_temp",
            "hot_day_sunny",
            "away_heat_offset",
        ),
        "anti_glare": (
            "glare",
            "glare_brightness_start",
            "glare_brightness_end",
            "glare_delay_start",
            "glare_delay_end",
        ),
        "winter": ("solar_gain", "solar_gain_temp_in"),
        "times": (
            "shading_time_start",
            "shading_time_end",
            "shading_time_slots",
            "shading_delay_start",
            "shading_delay_end",
        ),
        GROUP_EXPERT: (
            "shading_sensor",
            "shading_must",
            "shading_any",
            "shading_only_down",
            "shading_min_open",
            "shading_alt_entity",
            "shading_group",
        ),
    },
    SEC_TILT: {
        "sun": (
            "tilt_auto",
            "tilt_slat_ratio",
            "tilt_horizontal",
            "tilt_vertical",
            "tilt_shading_steps",
            "tilt_look_through",
        ),
        GROUP_EXPERT: (
            "tilt_mode",
            "tilt_delay",
            "tilt_timeout",
            "tilt_close_first",
            "tilt_tolerance",
        ),
    },
    SEC_PROTECTION: {
        # Rain at the open window, wind, frost and waterdrops at the top of the page
        "temperature": ("close_above_temp", "close_below_temp", "winter_temp"),
        "warnings": ("storm_entities", "hail_entities", "warning_level", "hail_protection"),
        GROUP_EXPERT: (
            "rain_hysteresis",
            "rain_delay_end",
            "wind_hysteresis",
            "wind_delay_start",
            "wind_delay_end",
            "frost_hysteresis",
            "rain_delay_start",
        ),
    },
    SEC_SPECIAL: {
        "advent_time": ("advent_start", "advent_start_date", "advent_end", "advent_end_date"),
        "summer": ("summer_no_close", "summer_start", "summer_end", "holiday_shift"),
        "presence_sim": ("holiday_simulation", "holiday_sim_drives"),
        "alarm": (
            "emergency_entities",
            "emergency_delay",
            "smoke_entities",
            "smoke_delay",
            "emergency_latch",
            "panic_entities",
            "panic_latch",
        ),
        "force": (
            "force_close",
            "force_open",
            "force_ventilate",
            "force_shading",
            "pause_entity",
            "lockout_entity",
        ),
        "trigger": (
            "trigger_entity",
            "trigger_value",
            "trigger_position",
            "trigger_value2",
            "trigger_position2",
            "trigger_return",
        ),
        "tv": ("tv_entities", "pos_tv", "tv_return", "tv_brightness", "tv_power"),
        "wake": ("wake_entity", "wake_minutes", "wake_steps", "pos_wake"),
        GROUP_EXPERT: ("wiggle_value", "wiggle_wait"),
    },
    SEC_EXTRA: {
        "actions": (
            "action_drive",
            "action_manual",
            "action_override_end",
            "action_rain_window",
            "action_lockout",
        ),
        "notify": (
            "notify_services",
            "notify_persistent",
            "notify_rain",
            "notify_stuck",
            "notify_alarm",
            "notify_warning",
            "notify_maintenance",
        ),
    },
}

GROUP_NAMES: frozenset[str] = frozenset(g for groups in GROUPS.values() for g in groups)

GROUP_OF: dict[str, str] = {
    key: group for groups in GROUPS.values() for group, keys in groups.items() for key in keys
}


def text_step(key: str) -> str:
    """Path of a field's texts below ``step``: ``shading.sections.sun`` or ``window``."""
    setting = BY_KEY[key]
    group = GROUP_OF.get(key)
    return f"{setting.section}.sections.{group}" if group else setting.section


def grouped(level: str, section: str) -> list[tuple[str | None, list[Setting]]]:
    """Settings of a page split into groups: first the basics (None), then the groups."""
    settings = settings_for(level, section)
    out: list[tuple[str | None, list[Setting]]] = [
        (None, [s for s in settings if s.key not in GROUP_OF])
    ]
    for group, keys in GROUPS.get(section, {}).items():
        members = [BY_KEY[k] for k in keys if BY_KEY[k] in settings]
        if members:
            out.append((group, members))
    return out


# --- easy view: only the basic settings ------------------------------------

# Shown in the easy view; every other setting only when it has an own value
BASIC: frozenset[str] = frozenset(
    {
        # schedule
        "up_mode",
        "down_mode",
        "time_up_early_workday",
        "time_up_late_workday",
        "time_down_early_workday",
        "time_down_late_workday",
        # the times of days off only once they differ from the default
        "offset_up",
        "offset_down",
        # sensors
        "workday_sensor",
        "brightness_sensor",
        "rain_sensor",
        "wind_sensor",
        "outdoor_temperature_sensor",
        # brightness
        "brightness_up",
        "brightness_down",
        # positions
        "cover_type",
        "pos_open",
        "pos_closed",
        "pos_ventilate",
        "pos_shading",
        "pos_privacy",
        # window
        "window_open_sensor",
        "window_tilted_sensor",
        "ventilate_enabled",
        "lockout",
        # privacy
        "privacy_down_minutes",
        "privacy_up_minutes",
        "privacy_up_workday",
        # shading
        "shading_mode",
        "shading_azimuth_start",
        "shading_azimuth_end",
        "shading_brightness_start",
        "shading_brightness_end",
        "shading_temp_out_min",
        # protection
        "rain_window",
        "rain_protection",
        "wind_protection",
        "wind_threshold",
        "frost_mode",
        # manual override
        "override_reset",
        "override_minutes",
        # overview
        "panel",
    }
)


def view_easy(global_settings: Mapping[str, Any] | None) -> bool:
    """True while the easy view is on (stored in the global settings)."""
    return (global_settings or {}).get("view_mode", VIEW_EASY) != VIEW_EXPERT


def has_own(setting: Setting, level: str, own: Mapping[str, Any]) -> bool:
    """The level has an own value (on the global level: other than the default)."""
    value = own.get(setting.key)
    if value in (None, "", [], ()):
        return False
    if level == LEVEL_GLOBAL:
        return value != to_storage(setting, setting.default)
    return True


def expert_only(setting: Setting, level: str, own: Mapping[str, Any]) -> bool:
    """Not shown in the easy view: no basic setting and nothing of its own set."""
    return setting.key not in BASIC and not has_own(setting, level, own)


def easy_sections(level: str, sections: list[str], own: Mapping[str, Any]) -> list[str]:
    """Pages that still have fields in the easy view."""
    return [
        sec
        for sec in sections
        if any(not expert_only(s, level, own) for s in settings_for(level, sec))
    ]


# --- serialisation ---------------------------------------------------------


def to_storage(setting: Setting, value: Any) -> Any:
    """Convert a python value into what is stored in config entries (JSON)."""
    if value is None:
        return None
    if setting.kind == TIME:
        if isinstance(value, time):
            return value.strftime("%H:%M:%S")
        return parse_time(value).strftime("%H:%M:%S")
    if setting.kind == ENTITIES and isinstance(value, str):
        # One entity (older versions, FHEM import)
        return [value] if value else []
    if setting.kind in (MULTI, ENTITIES, CONDITION, ACTION):
        return list(value)
    if setting.kind == INT:
        return int(value)
    if setting.kind == FLOAT:
        return float(value)
    if setting.kind == BOOL:
        return bool(value)
    return value


def from_storage(setting: Setting, value: Any) -> Any:
    """Convert a stored value into its python value."""
    if value is None:
        return None
    if setting.kind == TIME:
        return value if isinstance(value, time) else parse_time(value)
    if setting.kind == ENTITIES and isinstance(value, str):
        # One entity, stored by an older version
        return (value,) if value else ()
    if setting.kind in (MULTI, ENTITIES):
        return tuple(value)
    if setting.kind == INT:
        return int(value)
    if setting.kind == FLOAT:
        return float(value)
    return value


def parse_time(value: str) -> time:
    """Parse HH:MM or HH:MM:SS."""
    parts = [int(p) for p in str(value).split(":")]
    while len(parts) < 3:
        parts.append(0)
    return time(parts[0], parts[1], parts[2])


# --- fields that are only shown when they are needed -----------------------


@dataclass(frozen=True)
class _Rule:
    """A field is shown while ``test(values)`` is true.

    ``everywhere``: also on the global and profile level (choices on the same
    level); otherwise only on the cover level, where the values are final.
    """

    deps: tuple[str, ...]
    test: Any
    everywhere: bool = True


def _rules() -> dict[str, _Rule]:
    rules: dict[str, _Rule] = {}

    def add(keys: tuple[str, ...], deps: tuple[str, ...], test: Any, everywhere: bool = True):
        for key in keys:
            rules[key] = _Rule(deps, test, everywhere)

    # Alternatives: a weather entity, an entity for the quiet hours, a 3-state sensor
    add(
        ("forecast_sensor", "forecast_low_sensor"),
        ("weather_entity",),
        lambda v: not v["weather_entity"],
    )
    add(("quiet_start",), ("quiet_start_entity",), lambda v: not v["quiet_start_entity"])
    add(("quiet_end",), ("quiet_end_entity",), lambda v: not v["quiet_end_entity"])
    add(
        ("brightness_combine",),
        ("brightness_sensor",),
        lambda v: len(v["brightness_sensor"]) > 1 or len(v["shading_brightness_sensor"]) > 1,
    )
    add(
        ("window_value_open", "window_value_tilted"),
        ("window_state_sensor",),
        lambda v: bool(v["window_state_sensor"]),
    )
    # Fields of one choice
    add(
        ("privacy_up_minutes",),
        ("privacy_up_mode",),
        lambda v: v["privacy_up_mode"] != PRIVACY_BY_BRIGHTNESS,
    )
    add(
        ("privacy_up_brightness",),
        ("privacy_up_mode",),
        lambda v: v["privacy_up_mode"] != PRIVACY_BY_TIME,
    )
    add(("up_time_entity",), ("up_mode",), lambda v: v["up_mode"] == MODE_ENTITY)
    add(("down_time_entity",), ("down_mode",), lambda v: v["down_mode"] == MODE_ENTITY)
    add(
        ("up_fallback",),
        ("up_mode",),
        lambda v: v["up_mode"] in (MODE_ENTITY, MODE_SCHEDULE),
    )
    add(
        ("down_fallback",),
        ("down_mode",),
        lambda v: v["down_mode"] in (MODE_ENTITY, MODE_SCHEDULE),
    )
    add(
        ("schedule_entity",),
        ("up_mode", "down_mode"),
        lambda v: MODE_SCHEDULE in (v["up_mode"], v["down_mode"]),
    )
    add(("holiday_title",), ("holiday_calendar",), lambda v: bool(v["holiday_calendar"]))
    add(
        ("calendar", "calendar_open_title", "calendar_close_title"),
        ("time_source",),
        lambda v: v["time_source"] == WINDOWS_CALENDAR,
    )
    add(
        ("elevation_sensor",),
        ("elevation_source",),
        lambda v: v["elevation_source"] != ELEVATION_FIXED,
    )
    add(
        ("shading_smart_temp", "shading_smart_low"),
        ("shading_strategy",),
        lambda v: v["shading_strategy"] == STRATEGY_SMART,
    )
    add(("advent_start_date",), ("advent_start",), lambda v: v["advent_start"] == ADVENT_DATE)
    add(("advent_end_date",), ("advent_end",), lambda v: v["advent_end"] == ADVENT_DATE)
    add(("override_minutes",), ("override_reset",), lambda v: v["override_reset"] == RESET_MINUTES)
    add(("override_reset_time",), ("override_reset",), lambda v: v["override_reset"] == RESET_TIME)
    add(
        ("travel_time_up", "travel_time_down"),
        ("timed_position",),
        lambda v: bool(v["timed_position"]),
    )
    # Switched off on the cover: the details of the function are not needed
    on = False
    add(
        (
            "rain_threshold",
            "rain_hysteresis",
            "rain_delay_start",
            "rain_delay_end",
            "rain_soon",
            "pos_rain",
        ),
        ("rain_protection",),
        lambda v: bool(v["rain_protection"]),
        on,
    )
    add(
        (
            "rain_window_trigger",
            "rain_window_soon",
            "rain_window_tilted",
            "rain_window_threshold",
            "rain_window_lockout",
            "rain_window_return",
            "pos_rain_window",
        ),
        ("rain_window",),
        lambda v: bool(v["rain_window"]),
        on,
    )
    add(
        ("rain_window_lockout_min",),
        ("rain_window", "rain_window_lockout"),
        lambda v: bool(v["rain_window"]) and v["rain_window_lockout"] == RAIN_LOCKOUT_LIMITED,
        on,
    )
    add(
        (
            "wind_threshold",
            "wind_hysteresis",
            "wind_delay_start",
            "wind_mode",
            "wind_delay_end",
            "pos_wind",
        ),
        ("wind_protection",),
        lambda v: bool(v["wind_protection"]),
        on,
    )
    # The wind sensor only serves the wind protection
    add(("wind_sensor",), ("wind_protection",), lambda v: bool(v["wind_protection"]), on)
    add(
        ("frost_temp", "frost_hysteresis", "pos_frost"),
        ("frost_mode",),
        lambda v: v["frost_mode"] != FROST_OFF,
        on,
    )
    add(
        ("self_defense_delay", "self_defense_all"),
        ("self_defense_mode",),
        lambda v: v["self_defense_mode"] != SELF_DEFENSE_OFF,
        on,
    )
    add(("pos_awning",), ("cover_type",), lambda v: v["cover_type"] == TYPE_AWNING, on)
    add(
        ("glare_brightness_start", "glare_brightness_end", "glare_delay_start", "glare_delay_end"),
        ("glare",),
        lambda v: bool(v["glare"]),
        on,
    )
    add(("hot_day_temp", "hot_day_sunny"), ("hot_day",), lambda v: bool(v["hot_day"]), on)
    return rules


VISIBILITY: dict[str, _Rule] = _rules()


def hidden(setting: Setting, level: str, own: Any, values: Any, others: Any = None) -> bool:
    """The field is not needed: shown again as soon as it has an own value.

    The details of a function that is off (wind threshold with the wind
    protection off) are hidden on the cover only: a profile or cover may switch
    the function on and use the global value. ``others`` (easy view of the
    global settings): the resolved values of every profile and cover; the
    details are hidden globally too while none of them uses the function.
    """
    rule = VISIBILITY.get(setting.key)
    if rule is None or values is None or own.get(setting.key) not in (None, "", [], ()):
        return False
    if not rule.everywhere and level != LEVEL_COVER:
        if others is None or level != LEVEL_GLOBAL:
            return False
        if any(rule.test(other) for other in others):
            return False
    if any(level not in BY_KEY[dep].levels for dep in rule.deps):
        # Set on another level (e.g. the sensor of a cover): always shown
        return False
    return not rule.test(values)


def rain_window_values(values: Mapping[str, Any]) -> dict[str, Any] | None:
    """Since 2026.12.2: water protection settings of older versions.

    ``rain_window_states`` without "tilted" -> tilted counts as closed;
    ``rain_window_over_lockout`` on -> drive despite the lock-out (limited).
    None if nothing to change.
    """
    if "rain_window_states" not in values and "rain_window_over_lockout" not in values:
        return None
    out = dict(values)
    states = out.pop("rain_window_states", None)
    if states is not None and WINDOW_TILTED not in states:
        out.setdefault("rain_window_tilted", TILTED_CLOSED)
    if out.pop("rain_window_over_lockout", None):
        out.setdefault("rain_window_lockout", RAIN_LOCKOUT_LIMITED)
    return out
