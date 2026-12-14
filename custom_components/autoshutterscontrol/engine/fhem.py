"""Import from FHEM: read the ASC device and the shutters with ``ASC 1/2`` from fhem.cfg.

Only the ``define`` (or ``defmod``, the raw export of a device) and ``attr``
lines are used. FHEM device names in the
attributes (sensors, window contacts, residents) become references that the
user maps to Home Assistant entities; each shutter is mapped to a cover.
Attributes with Perl code or without a counterpart are listed as not
transferable.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import time
import difflib
import re
from typing import Any

from .settings import BY_KEY, ENTITIES, LEVEL_COVER, LEVEL_GLOBAL, Setting
from .shading import time_slots


@dataclass(frozen=True)
class Ref:
    """Reference to a FHEM device, to be replaced by a Home Assistant entity."""

    device: str


@dataclass
class FhemImport:
    """Result of reading fhem.cfg."""

    asc_device: str | None = None
    global_settings: dict[str, Any] = field(default_factory=dict)
    shutters: dict[str, dict[str, Any]] = field(default_factory=dict)
    not_transferred: list[str] = field(default_factory=list)
    # Global switches of the ASC device (automatic morning/evening drive, comfort,
    # and the saved states of ascEnable, controlShading, partyMode …)
    switches: dict[str, bool] = field(default_factory=dict)
    # Saved state ASC_Enable of the shutters (switch "Automatic" of the cover)
    enabled: dict[str, bool] = field(default_factory=dict)

    def references(self) -> list[str]:
        """FHEM devices used in the attributes (not the shutters), sorted."""
        found: set[str] = set()
        for values in (self.global_settings, *self.shutters.values()):
            found.update(references_in(values))
        return sorted(found - set(self.shutters))


# Not a setting: FHEM's kind of window contact, for a hint in the import report
WINDOW_SUBTYPE = "_window_subtype"


def tilted_lost(values: Mapping[str, Any], resolved: Mapping[str, Any]) -> bool:
    """FHEM knows tilted (threestate), but Home Assistant only gives open/closed contacts."""
    return (
        values.get(WINDOW_SUBTYPE) == "threestate"
        and bool(resolved.get("window_open_sensor"))
        and not resolved.get("window_state_sensor")
        and not resolved.get("window_tilted_sensor")
    )


def references_in(values: Mapping[str, Any]) -> list[str]:
    """FHEM devices used in the converted values of one device, sorted."""
    found: set[str] = set()
    for value in values.values():
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, Ref):
                found.add(item.device)
    return sorted(found)


# --- reading fhem.cfg ---------------------------------------------------------

_ATTR = re.compile(r"^\s*attr\s+(\S+)\s+(\S+)(?:\s+(.*))?$")
_DEFINE = re.compile(r"^\s*(?:define|defmod)\s+(\S+)\s+(\S+)(?:\s+(.*))?$")
# Saved reading in "list -r" and fhem.save: setstate NAME DATE TIME READING VALUE
_SETSTATE = re.compile(r"^\s*setstate\s+(\S+)\s+\d{4}-\d\d-\d\d\s+\d\d:\d\d:\d\d\s+(\S+)\s+(.*)$")


def _lines(text: str) -> Iterable[str]:
    """Logical lines: continuation lines (ending with a backslash) are joined."""
    buffer = ""
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.rstrip()
        if line.endswith("\\"):
            buffer += line[:-1] + "\n"
            continue
        yield buffer + line
        buffer = ""
    if buffer:
        yield buffer


def read(text: str) -> tuple[str | None, dict[str, dict[str, str]], dict[str, str]]:
    """(ASC device, attributes per device, type per device) of a fhem.cfg."""
    asc, attrs, types, _readings = read_all(text)
    return asc, attrs, types


def read_all(
    text: str,
) -> tuple[str | None, dict[str, dict[str, str]], dict[str, str], dict[str, dict[str, str]]]:
    """Like ``read``, plus the saved readings (``setstate``) per device."""
    attrs: dict[str, dict[str, str]] = {}
    types: dict[str, str] = {}
    readings: dict[str, dict[str, str]] = {}
    asc = None
    for line in _lines(text):
        if line.lstrip().startswith("#"):
            continue
        if match := _SETSTATE.match(line):
            name, reading, value = match.groups()
            readings.setdefault(name, {})[reading] = value.strip()
            continue
        if match := _DEFINE.match(line):
            name, kind = match.group(1), match.group(2)
            types[name] = kind
            if kind == "AutoShuttersControl" and asc is None:
                asc = name
            continue
        if match := _ATTR.match(line):
            name, key, value = match.groups()
            attrs.setdefault(name, {})[key] = (value or "").strip()
    return asc, attrs, types, readings


# --- converting values ----------------------------------------------------------


def _int(value: str) -> int:
    return int(round(float(value)))


def _float(value: str) -> float:
    return float(value)


def _time(value: str) -> time:
    parts = [int(p) for p in value.split(":")]
    while len(parts) < 3:
        parts.append(0)
    return time(parts[0] % 24, parts[1], parts[2])


def _pos(value: str) -> int:
    """Position, optionally followed by the slat position or a fixed command: ``30:75``."""
    return _int(value.split(":")[0])


def _onoff(value: str) -> bool:
    return value.strip().lower() in ("on", "1", "yes", "true")


def _device(value: str) -> Ref:
    """``DEVICE[:READING] ...`` -> reference to DEVICE."""
    return Ref(value.split()[0].split(":")[0])


def _numbers(text: str) -> list[float]:
    return [float(p) for p in re.split(r"[:,]", text) if p.strip()]


def _is_number(text: str) -> bool:
    try:
        float(text)
    except ValueError:
        return False
    return True


def _is_numbers(text: str) -> bool:
    try:
        return bool(_numbers(text))
    except ValueError:
        return False


# Spellings of newer and older ASC versions
_ALIASES = {
    "ASC_AutoAstroModeMorning": "ASC_autoAstroModeMorning",
    "ASC_AutoAstroModeEvening": "ASC_autoAstroModeEvening",
    "ASC_AutoAstroModeMorningHorizon": "ASC_autoAstroModeMorningHorizon",
    "ASC_AutoAstroModeEveningHorizon": "ASC_autoAstroModeEveningHorizon",
}


_UP_DOWN = {"time": "time", "astro": "astro", "brightness": "brightness", "roommate": "residents"}
_PRESENCE = {"always": "always", "home": "home", "absent": "absent", "off": "off"}
_TWILIGHT = {
    "real": "real",
    "civil": "civil",
    "nautic": "nautical",
    "astronomic": "astronomical",
    "horizon": "horizon",
}
_ADVENT_START = {"firstadvent": "first_advent", "deadsunday": "dead_sunday"}
_ADVENT_END = {"epiphanyday": "epiphany", "candlemasday": "candlemas"}
# ASC device attributes that are switches of the central device
_SWITCHES = {
    "ASC_autoShuttersControlMorning": "morning",
    "ASC_autoShuttersControlEvening": "evening",
    "ASC_autoShuttersControlComfort": "comfort",
}
# Saved states (readings) of the ASC device -> global switch
_STATE_SWITCHES = {
    "ascEnable": "automatic",
    "controlShading": "shading",
    "partyMode": "party",
    "selfDefense": "self_defense",
    "sunriseTimeWeHoliday": "weekend_times",
    "hardLockOut": "hardware_lock",
}
# Position attribute -> slat setting for "POSITION:SLAT" (ASC_SlatPosCmd_SlatDevice)
_SLATS = {
    "ASC_Open_Pos": "tilt_open",
    "ASC_Closed_Pos": "tilt_closed",
    "ASC_Sleep_Pos": "tilt_sleep",
    "ASC_Ventilate_Pos": "tilt_ventilate",
    "ASC_ComfortOpen_Pos": "tilt_comfort",
    "ASC_Shading_Pos": "tilt_shading",
    "ASC_PrivacyDown_Pos": "tilt_privacy",
}
# Place of the shutter: only these change something
_PLACE = {
    "eg_window": ("cover_type", "window_ground"),
    "terrace": ("cover_type", "door"),
    "awning": ("cover_type", "awning"),
}

# Simple attributes: ASC attribute -> (setting, converter)
_SIMPLE: dict[str, tuple[str, Any]] = {
    "ASC_Open_Pos": ("pos_open", _pos),
    "ASC_Closed_Pos": ("pos_closed", _pos),
    "ASC_Ventilate_Pos": ("pos_ventilate", _pos),
    "ASC_ComfortOpen_Pos": ("pos_comfort", _pos),
    "ASC_Shading_Pos": ("pos_shading", _pos),
    "ASC_Sleep_Pos": ("pos_sleep", _pos),
    "ASC_Antifreeze_Pos": ("pos_frost", _pos),
    "ASC_PrivacyDown_Pos": ("pos_privacy", _pos),
    "ASC_PrivacyUp_Pos": ("pos_privacy_up", _pos),
    "ASC_WindProtection": ("wind_protection", _onoff),
    "ASC_RainProtection": ("rain_protection", _onoff),
    "ASC_Ventilate_Window_Open": ("ventilate_enabled", _onoff),
    "ASC_Partymode": ("party", _onoff),
    "ASC_Adv": ("advent", _onoff),
    "ASC_WiggleValue": ("wiggle_value", _int),
    "ASC_Time_Up_Early": ("time_up_early_workday", _time),
    "ASC_Time_Up_Late": ("time_up_late_workday", _time),
    "ASC_Time_Down_Early": ("time_down_early_workday", _time),
    "ASC_Time_Down_Late": ("time_down_late_workday", _time),
    "ASC_Drive_Delay": ("delay_random", _int),
    "ASC_Drive_DelayStart": ("delay_fixed", _int),
    # Global value of ASC_Drive_Delay (FHEM: getShuttersOffset)
    "ASC_shuttersDriveDelay": ("delay_random", _int),
    "ASC_DriveUpMaxDuration": ("drive_time", _int),
    "ASC_Shading_Min_OutsideTemperature": ("shading_temp_out_min", _float),
    "ASC_freezeTemp": ("frost_temp", _float),
    "ASC_autoAstroModeMorningHorizon": ("horizon_up", _float),
    "ASC_autoAstroModeEveningHorizon": ("horizon_down", _float),
    # Outdoor temperature: on the ASC device (also spelled ASC_tempSensor) and on a
    # shutter, where FHEM uses it for the shading instead of the global sensor
    "ASC_TempSensor": ("outdoor_temperature_sensor", _device),
    "ASC_windSensor": ("wind_sensor", _device),
    "ASC_tempSensor": ("outdoor_temperature_sensor", _device),
}

# Attributes that are known but have no counterpart (no message for them)
_IGNORED = frozenset(
    {
        "ASC",
        "ASC_expert",
        "ASC_debug",
        "ASC_Pos_Reading",
        "ASC_Shutter_IdleDetection",
        "ASC_Shutter_IdleDetectionValue",
        "ASC_twilightDevice",
        "ASC_Up_safe",
        "ASC_Down_safe",
        "ASC_slatDriveCmdInverse",
    }
)


def _convert(
    attrs: Mapping[str, str],
    out: dict[str, Any],
    skipped: list[str],
    who: str,
    switches: dict[str, bool] | None = None,
) -> None:
    """Convert the ASC attributes of one device into settings.

    Other attributes of the device (room, icon, userattr, webCmd …) are not
    relevant and are left out without a message.
    """
    for name, value in attrs.items():
        key = _ALIASES.get(name, name)
        if not key.startswith("ASC") or key in _IGNORED:
            continue
        if key in _SWITCHES and switches is not None:
            if value.strip().lower() in ("on", "off"):
                switches[_SWITCHES[key]] = _onoff(value)
            else:
                skipped.append(f"{who}: {key} = {value}")
            continue
        if "{" in value:
            skipped.append(f"{who}: {key} (Perl)")
            continue
        try:
            if not _convert_one(key, value, out):
                skipped.append(f"{who}: {key}")
        except (ValueError, IndexError):
            skipped.append(f"{who}: {key} = {value}")


def _convert_one(key: str, value: str, out: dict[str, Any]) -> bool:  # noqa: C901
    """Convert one attribute; False if it has no counterpart."""
    lower = value.strip().lower()
    if key in _SLATS and ":" in value:
        # "30:75": position 30, slats 75; "30:Beschattung" (fixed command): only 30
        slat = value.split(":", 1)[1].strip()
        if _is_number(slat):
            out[_SLATS[key]] = min(100, max(0, _int(slat)))
    if key == "ASC_SlatPosCmd_SlatDevice":
        # "slatPct" or "dim:SLATDEVICE": the slats are a device of their own
        _cmd, _, device = value.strip().partition(":")
        if device:
            out["tilt_entity"] = Ref(device.split()[0])
        return True
    if key in _SIMPLE:
        setting, conv = _SIMPLE[key]
        out[setting] = conv(value)
        return True
    if key in ("ASC_Up", "ASC_Down"):
        if lower not in _UP_DOWN:
            return False
        out["up_mode" if key == "ASC_Up" else "down_mode"] = _UP_DOWN[lower]
        return True
    if key in ("ASC_Mode_Up", "ASC_Mode_Down", "ASC_Shading_Mode"):
        if lower not in _PRESENCE:
            return False
        out[
            {"ASC_Mode_Up": "presence_up", "ASC_Mode_Down": "presence_down"}.get(
                key, "shading_mode"
            )
        ] = _PRESENCE[lower]
        return True
    if key in ("ASC_autoAstroModeMorning", "ASC_autoAstroModeEvening"):
        if lower not in _TWILIGHT:
            return False
        out["twilight_up" if key.endswith("Morning") else "twilight_down"] = _TWILIGHT[lower]
        return True
    if key == "ASC_advStartDate":
        if lower not in _ADVENT_START:
            return False
        out["advent_start"] = _ADVENT_START[lower]
        return True
    if key == "ASC_advEndDate":
        if lower not in _ADVENT_END:
            return False
        out["advent_end"] = _ADVENT_END[lower]
        return True
    if key == "ASC_ShuttersPlace":
        if lower == "window":
            # Ordinary window: nothing to change
            return True
        if lower not in _PLACE:
            return False
        setting, option = _PLACE[lower]
        out[setting] = option
        return True
    if key == "ASC_Shading_InOutAzimuth":
        numbers = _numbers(value)
        out["shading_azimuth_start"] = int(round(numbers[0])) % 360
        out["shading_azimuth_end"] = int(round(numbers[1])) % 360
        return True
    if key == "ASC_Time_Up_WE_Holiday":
        # FHEM: earliest opening on weekends and holidays. The latest one stays empty
        # and so comes from the workday (a later earliest time wins over it)
        out["time_up_early_free"] = _time(value)
        return True
    if key == "ASC_LockOut":
        if lower not in ("off", "soft", "hard"):
            return False
        out["lockout"] = lower
        return True
    if key == "ASC_Antifreeze":
        if lower not in ("off", "soft", "hard", "am", "pm"):
            return False
        out["frost_mode"] = lower
        return True
    if key == "ASC_Self_Defense_Mode":
        if lower not in ("off", "absent", "gone"):
            return False
        out["self_defense_mode"] = lower
        return True
    if key == "ASC_Self_Defense_Exclude":
        if _onoff(value):
            out["self_defense_mode"] = "off"
        return True
    if key == "ASC_Self_Defense_AbsentDelay":
        out["self_defense_delay"] = min(240, max(0, round(_int(value) / 60)))
        return True
    if key == "ASC_Shading_BetweenTheTime":
        # "09:00-13:00 14:00-18:00"
        if not time_slots(value):
            return False
        out["shading_time_slots"] = " ".join(value.split())
        return True
    if key in (
        "ASC_BlockingTime_beforeDayOpen",
        "ASC_BlockingTime_beforDayOpen",
        "ASC_BlockingTime_beforeNightClose",
        "ASC_BlockingTime_beforNightClose",
    ):
        target = "block_before_up" if "DayOpen" in key else "block_before_down"
        out[target] = min(240, max(0, round(_int(value) / 60)))
        return True
    if key == "ASC_blockAscDrivesAfterManual":
        if _onoff(value):
            # No automatic drive after a manual one (until the override ends),
            # except when the cover was moved to one of its known positions
            out["override_blocks"] = ["open", "close", "ventilate", "shading"]
            out["manual_known"] = True
        return True
    if key == "ASC_WindowRec_PosAfterDayClosed":
        if lower not in ("open", "lastmanual"):
            return False
        out["window_close_return"] = "target" if lower == "open" else "previous"
        return True
    if key == "ASC_BlockingTime_afterManual":
        out["override_minutes"] = max(1, round(_int(value) / 60))
        out["override_reset"] = "minutes"
        return True
    if key in ("ASC_PrivacyDownValue_beforeNightClose", "ASC_PrivacyUpValue_beforeDayOpen"):
        # "seconds" or "seconds:brightness" (-1 = off)
        down = "Down" in key
        if lower in ("-", "", "-1:-1"):
            return True
        parts = [p.strip() for p in value.split(":")]
        if not parts or not all(_is_number(p) for p in parts) or len(parts) > 2:
            return False
        seconds = float(parts[0])
        out["privacy_down_minutes" if down else "privacy_up_minutes"] = (
            min(240, round(seconds / 60)) if seconds > 0 else 0
        )
        if len(parts) == 2 and float(parts[1]) >= 0:
            out["privacy_brightness" if down else "privacy_up_brightness"] = _int(parts[1])
        if not down:
            # FHEM: seconds or brightness, whichever comes first
            if len(parts) == 1 or float(parts[1]) < 0:
                out["privacy_up_mode"] = "time"
            elif seconds <= 0:
                out["privacy_up_mode"] = "brightness"
            else:
                out["privacy_up_mode"] = "time_or_brightness"
        return True
    if key == "ASC_Shading_MinMax_Elevation":
        numbers = _numbers(value)
        out["shading_elevation_min"] = numbers[0]
        if len(numbers) > 1:
            out["shading_elevation_max"] = numbers[1]
        return True
    if key == "ASC_Shading_StateChange_SunnyCloudy":
        numbers = _numbers(value)
        out["shading_brightness_start"] = int(numbers[0])
        out["shading_brightness_end"] = int(numbers[1])
        return True
    if key == "ASC_Shading_WaitingPeriod":
        minutes = round(_int(value) / 60)
        out["shading_delay_start"] = minutes
        out["shading_delay_end"] = minutes
        return True
    if key == "ASC_brightnessDriveUpDown":
        numbers = _numbers(value)
        out["brightness_up"] = int(numbers[0])
        out["brightness_down"] = int(numbers[1])
        return True
    if key == "ASC_BrightnessSensor":
        parts = value.split()
        out["brightness_sensor"] = _device(parts[0])
        if len(parts) > 1:
            numbers = _numbers(parts[1])
            out["brightness_up"] = int(numbers[0])
            if len(numbers) > 1:
                out["brightness_down"] = int(numbers[1])
        return True
    if key == "ASC_WindParameters":
        parts = value.split()
        numbers = _numbers(parts[0])
        if numbers[0] < 0:
            # -1: this shutter does not drive for wind
            out["wind_protection"] = False
            return True
        out["wind_threshold"] = numbers[0]
        if len(numbers) > 1:
            out["wind_hysteresis"] = numbers[1]
        if len(parts) > 1 and _is_number(parts[1].split(":")[0]):
            out["pos_wind"] = _pos(parts[1])
        return True
    if key == "ASC_rainSensor":
        parts = value.split()
        out["rain_sensor"] = _device(parts[0])
        if len(parts) > 1 and _is_numbers(parts[1]):
            numbers = _numbers(parts[1])
            out["rain_threshold"] = numbers[0]
            # Without a hysteresis FHEM ends the rain protection only at 0
            out["rain_hysteresis"] = numbers[1] if len(numbers) > 1 else numbers[0]
        if len(parts) > 2:
            # CLOSEDPOS[:WAITINGTIME in seconds]; FHEM waits that long after the
            # rain before the shutter drives back (Rainprotection.pm)
            pos, _, wait = parts[2].partition(":")
            out["pos_rain"] = _int(pos)
            if wait:
                out["rain_delay_end"] = min(240, max(0, round(_int(wait) / 60)))
        return True
    if key == "ASC_WindowRec_subType":
        # twostate (default) or threestate (window handle with tilted): only a hint,
        # where the entity goes depends on its kind (binary sensor or sensor)
        if value.strip().lower() not in ("twostate", "threestate"):
            return False
        out[WINDOW_SUBTYPE] = value.strip().lower()
        return True
    if key == "ASC_WindowRec":
        # One or more devices (comma separated). Which field they go to depends on
        # the entity chosen for them (see resolve): a binary sensor is a contact
        out["window_open_sensor"] = [Ref(d.split(":")[0]) for d in re.split(r"[,\s]+", value) if d]
        return True
    if key in ("ASC_Roommate_Device", "ASC_residentsDev"):
        devices = [Ref(d.split(":")[0]) for d in re.split(r"[,\s]+", value) if d]
        out["residents_room" if key == "ASC_Roommate_Device" else "residents_house"] = devices
        return True
    if key == "ASC_ExternalTrigger":
        # DEVICE:READING VALUEACTIVE[:VALUEINACTIVE] POSACTIVE[:POSINACTIVE]
        # [VALUEACTIVE2:POSACTIVE2]
        parts = value.split()
        out["trigger_entity"] = _device(parts[0])
        out["trigger_value"] = parts[1].split(":")[0]
        out["trigger_position"] = _int(parts[2].split(":")[0])
        if len(parts) > 3 and ":" in parts[3]:
            value2, _, pos2 = parts[3].partition(":")
            out["trigger_value2"] = value2
            out["trigger_position2"] = _int(pos2)
        return True
    if key == "ASC_Shading_Direction":
        out["_direction"] = _float(value)
        return True
    if key in ("ASC_Shading_Angle_Left", "ASC_Shading_Angle_Right"):
        out["_left" if key.endswith("Left") else "_right"] = _float(value)
        return True
    return False


# FHEM ASC: shading range without ASC_Shading_InOutAzimuth, and the angles of the
# old attributes ASC_Shading_Direction +- ASC_Shading_Angle_Left/_Right
FHEM_AZIMUTH = (95, 265)

# Positions of a shutter; with ``ASC 1`` FHEM counts 0 = open and 100 = closed,
# Home Assistant (and ``ASC 2``) the other way round
POSITION_KEYS = (
    "pos_open",
    "pos_closed",
    "pos_ventilate",
    "pos_comfort",
    "pos_shading",
    "pos_sleep",
    "pos_frost",
    "pos_privacy",
    "pos_privacy_up",
    "pos_wind",
    "pos_rain",
    "trigger_position",
    "trigger_position2",
)


def _fhem_positions(settings: dict[str, Any], inverse: bool, global_rain: int | None) -> None:
    """Positions in the Home Assistant scale, and FHEM's defaults that differ from ours."""
    if inverse:
        for key in POSITION_KEYS:
            if key in settings:
                settings[key] = 100 - settings[key]
    if "pos_rain" not in settings and settings.get("rain_protection"):
        if global_rain is not None and inverse:
            # The rain position of the ASC device is in the scale of each shutter
            settings["pos_rain"] = 100 - global_rain
        elif global_rain is None and "pos_closed" in settings:
            # FHEM default: the closed position of the shutter
            settings["pos_rain"] = settings["pos_closed"]
    if "pos_wind" not in settings and (
        settings.get("wind_protection") or "wind_threshold" in settings
    ):
        # FHEM default: the open position of the shutter
        settings["pos_wind"] = settings.get("pos_open", 100)


FHEM_ANGLE = 85


def _sun_range(out: dict[str, Any], *, shutter: bool = False) -> None:
    """Window direction and shading range (the sun is "in the window" between them).

    ASC_Shading_InOutAzimuth wins: current FHEM versions ignore the old
    ASC_Shading_Direction/_Angle_Left/_Angle_Right (they may still be in fhem.cfg).
    A shading shutter without any of them gets the FHEM default 95:265.
    """
    direction = out.pop("_direction", None)
    left = out.pop("_left", None)
    right = out.pop("_right", None)
    if "shading_azimuth_start" in out:
        return
    if direction is None:
        if shutter and out.get("shading_mode", "off") != "off":
            # Shades in FHEM with its default range
            out["shading_azimuth_start"], out["shading_azimuth_end"] = FHEM_AZIMUTH
        return
    left = FHEM_ANGLE if left is None else left
    right = FHEM_ANGLE if right is None else right
    out["shading_azimuth_start"] = int(round(direction - left)) % 360
    out["shading_azimuth_end"] = int(round(direction + right)) % 360
    if left != right:
        # Not the middle of the range: keep the real direction (slat angle)
        out["window_azimuth"] = int(round(direction)) % 360


def convert(text: str, *, loose: bool = False) -> FhemImport:
    """Read fhem.cfg and convert the ASC device and its shutters.

    ``loose``: also devices with ASC_ attributes but without ``ASC 1/2`` count as
    shutters (the export of one shutter).
    """
    asc, attrs, _types, readings = read_all(text)
    result = FhemImport(asc_device=asc)
    if asc is not None:
        _convert(
            attrs.get(asc, {}),
            result.global_settings,
            result.not_transferred,
            asc,
            result.switches,
        )
        _sun_range(result.global_settings)
        for reading, switch in _STATE_SWITCHES.items():
            state = readings.get(asc, {}).get(reading, "").lower()
            if state in ("on", "off"):
                result.switches[switch] = state == "on"
    for name, values in attrs.items():
        if name == asc:
            continue
        if values.get("ASC") not in ("1", "2") and not (
            loose and any(key.startswith("ASC_") for key in values)
        ):
            continue
        settings: dict[str, Any] = {}
        _convert(values, settings, result.not_transferred, name)
        _sun_range(settings, shutter=True)
        _fhem_positions(settings, values.get("ASC") == "1", result.global_settings.get("pos_rain"))
        if "cover_type" not in settings and values.get("ASC_SlatPosCmd_SlatDevice"):
            # Slats: a blind (slats are only used for blinds)
            settings["cover_type"] = "blind"
        result.shutters[name] = settings
        state = readings.get(name, {}).get("ASC_Enable", "").lower()
        if state in ("on", "off"):
            result.enabled[name] = state == "on"
    return result


# --- mapping to Home Assistant ----------------------------------------------------


def _norm(text: str) -> str:
    text = text.lower()
    for umlaut, plain in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(umlaut, plain)
    return re.sub(r"[^a-z0-9]", "", text)


@dataclass(frozen=True)
class Candidate:
    """A Home Assistant entity that a FHEM device can be mapped to."""

    name: str
    device_class: str | None = None
    # Diagnostic or configuration entity (battery, signal, firmware ...)
    category: str | None = None
    # Name of the device the entity belongs to
    device: str | None = None


# Fields fed by one FHEM device -> device classes that fit them
_WINDOW_KEYS = frozenset({"window_open_sensor", "window_tilted_sensor", "window_state_sensor"})
_WINDOW_CLASSES = frozenset({"window", "door", "opening", "garage_door"})
_FITTING: dict[str, frozenset[str]] = {
    **dict.fromkeys(_WINDOW_KEYS, _WINDOW_CLASSES),
    "brightness_sensor": frozenset({"illuminance"}),
    "rain_sensor": frozenset({"moisture", "precipitation", "precipitation_intensity"}),
    "wind_sensor": frozenset({"wind_speed"}),
    "indoor_temperature_sensor": frozenset({"temperature"}),
    "outdoor_temperature_sensor": frozenset({"temperature"}),
}
# Never what an ASC attribute means: battery, radio, firmware ...
_SIDE_CLASSES = frozenset(
    {
        "battery",
        "battery_charging",
        "signal_strength",
        "voltage",
        "update",
        "problem",
        "connectivity",
        "tamper",
        "safety",
    }
)
_SIDE_WORDS = re.compile(r"batter|akku|linkquality|rssi|signal|voltage|spannung|tamper|sabotage")


def reference_keys(values: Mapping[str, Any]) -> dict[str, set[str]]:
    """FHEM device -> the setting keys it is used for (in the converted values)."""
    found: dict[str, set[str]] = {}
    for key, value in values.items():
        for item in value if isinstance(value, list) else [value]:
            if isinstance(item, Ref):
                found.setdefault(item.device, set()).add(key)
    return found


def allowed_domains(keys: Iterable[str]) -> set[str]:
    domains: set[str] = set()
    for key in keys:
        setting = BY_KEY.get(key)
        if setting is not None:
            domains.update(setting.domains)
        if key in _WINDOW_KEYS:
            # A FHEM window device can become a contact or a sensor with states
            for other in _WINDOW_KEYS:
                domains.update(BY_KEY[other].domains)
    return domains


def suggest(
    device: str,
    candidates: Mapping[str, str | Candidate],
    minimum: float = 0.6,
    keys: Iterable[str] = (),
) -> str | None:
    """Entity whose id or name is most similar to the FHEM device name.

    With ``keys`` (the fields the device is used for) only entities of a fitting
    domain count; diagnostic entities and batteries are left out, and an entity
    with a fitting device class (a window contact for a window field) wins over
    its neighbours on the same device.
    """
    keys = set(keys)
    domains = allowed_domains(keys)
    fitting: set[str] = set().union(*(_FITTING.get(k, frozenset()) for k in keys))
    target = _norm(device)
    best, best_score = None, minimum
    for entity_id, info in candidates.items():
        cand = info if isinstance(info, Candidate) else Candidate(str(info))
        domain, object_id = entity_id.split(".", 1) if "." in entity_id else ("", entity_id)
        if keys:
            if domains and domain not in domains:
                continue
            if cand.category or cand.device_class in _SIDE_CLASSES:
                continue
            if cand.device_class not in fitting and _SIDE_WORDS.search(
                _norm(f"{object_id} {cand.name}")
            ):
                continue
        texts = [object_id, cand.name] + ([cand.device] if cand.device else [])
        score = max(difflib.SequenceMatcher(None, target, _norm(t)).ratio() for t in texts)
        if keys and score > minimum:
            if cand.device_class in fitting:
                score += 0.2
            elif fitting and keys <= _WINDOW_KEYS and domain == "binary_sensor":
                score += 0.05
        if score > best_score:
            best, best_score = entity_id, score
    return best


def suggest_all(
    requests: Iterable[tuple[str, Iterable[str]]],
    candidates: Mapping[str, str | Candidate],
    minimum: float = 0.6,
) -> dict[str, str | None]:
    """``suggest`` for several FHEM devices at once: (device, keys) -> entity.

    The matching compares every device with every entity, which takes a while with
    a large FHEM configuration and many entities: run it in the executor.
    """
    return {device: suggest(device, candidates, minimum, keys=keys) for device, keys in requests}


def resolve(
    values: Mapping[str, Any], mapping: Mapping[str, str | None], level: str
) -> tuple[dict[str, Any], list[str]]:
    """Replace references by entities; drop settings not allowed on the level."""
    out: dict[str, Any] = {}
    unmapped: list[str] = []
    for key, value in values.items():
        setting: Setting | None = BY_KEY.get(key)
        if setting is None or level not in setting.levels:
            continue
        if setting.kind == ENTITIES and not isinstance(value, list):
            # One FHEM device for a field that takes several entities
            value = [value]
        if isinstance(value, list):
            entities = [mapping.get(v.device) if isinstance(v, Ref) else v for v in value]
            unmapped += [
                v.device for v in value if isinstance(v, Ref) and not mapping.get(v.device)
            ]
            value = [e for e in entities if e]
            if not value:
                continue
        elif isinstance(value, Ref):
            entity = mapping.get(value.device)
            if not entity:
                unmapped.append(value.device)
                continue
            value = entity
        out[key] = value
    _sort_window_contacts(out)
    return out, unmapped


def _sort_window_contacts(out: dict[str, Any]) -> None:
    """FHEM window devices: binary sensors (2 states) are contacts "open", all others
    (e.g. sensors with closed / tilted / open) window sensors with a state text."""
    found = [*out.pop("window_open_sensor", []), *out.pop("window_state_sensor", [])]
    contacts = [e for e in found if e.startswith("binary_sensor.")]
    states = [e for e in found if not e.startswith("binary_sensor.")]
    if contacts:
        out["window_open_sensor"] = contacts
    if states:
        out["window_state_sensor"] = states


def without_defaults(values: Mapping[str, Any], inherited: Mapping[str, Any]) -> dict[str, Any]:
    """Only the values that differ from what is inherited (or the default)."""
    out = {}
    for key, value in values.items():
        base = inherited.get(key, BY_KEY[key].default)
        if isinstance(base, tuple):
            base = list(base)
        if value != base:
            out[key] = value
    return out


@dataclass
class Plan:
    """What the import creates."""

    global_settings: dict[str, Any] = field(default_factory=dict)
    # (cover entity, title, settings)
    covers: list[tuple[str, str, dict[str, Any]]] = field(default_factory=list)
    skipped_shutters: list[str] = field(default_factory=list)
    unmapped: list[str] = field(default_factory=list)
    # cover entity -> settings FHEM has for it that are inherited (moved to the
    # global settings or equal to them): an own value of an existing cover goes
    inherited: dict[str, list[str]] = field(default_factory=dict)


def plan(
    imp: FhemImport,
    covers: Mapping[str, str | None],
    entities: Mapping[str, str | None],
    current_global: Mapping[str, Any],
    defaults_of: Any,
) -> Plan:
    """Combine the converted values and the mapping into what is created.

    ``defaults_of(global_settings)`` returns the effective global values (python
    values) used to drop cover values that only repeat them. A value that all
    imported shutters share is moved to the global settings.
    """
    result = Plan()
    global_values, unmapped = resolve(imp.global_settings, entities, LEVEL_GLOBAL)
    per_cover: list[tuple[str, str, dict[str, Any]]] = []
    for name, values in imp.shutters.items():
        cover = covers.get(name)
        if not cover:
            result.skipped_shutters.append(name)
            continue
        cover_values, missing = resolve(values, entities, LEVEL_COVER)
        unmapped += missing
        per_cover.append((cover, name, cover_values))
        result.inherited[cover] = list(cover_values)
    # Values that every shutter has with the same value -> global
    if len(per_cover) > 1:
        shared = set.intersection(*(set(v) for _c, _n, v in per_cover))
        for key in sorted(shared):
            first = per_cover[0][2][key]
            if LEVEL_GLOBAL in BY_KEY[key].levels and all(
                v[key] == first for _c, _n, v in per_cover
            ):
                global_values.setdefault(key, first)
                for _c, _n, v in per_cover:
                    v.pop(key)
    effective_defaults = {key: s.default for key, s in BY_KEY.items()}
    result.global_settings = without_defaults(global_values, effective_defaults)
    inherited = defaults_of({**current_global, **result.global_settings})
    for cover, name, values in per_cover:
        own = without_defaults(values, inherited)
        result.covers.append((cover, name, own))
        result.inherited[cover] = sorted(set(result.inherited[cover]) - set(own))
    result.unmapped = sorted(set(unmapped))
    return result
