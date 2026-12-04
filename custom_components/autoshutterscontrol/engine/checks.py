"""Plausibility check of the effective settings of a cover (shown as repair issues).

Every finding is a code with placeholders; the texts are in the language files
(``issues.check_<code>``). Only configuration mistakes are reported, not states.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import time
from typing import Any

from .horizon import valid as horizon_valid
from .period import parse_day
from .settings import (
    ADVENT_DATE,
    FROST_OFF,
    LOCKOUT_OFF,
    MODE_BRIGHTNESS,
    MODE_BRIGHTNESS_ELEVATION,
    MODE_ENTITY,
    MODE_RESIDENTS,
    MODE_SCHEDULE,
    WINDOWS_CALENDAR,
)

MIDNIGHT = time(0, 0)


def _fmt(value: Any) -> str:
    if isinstance(value, time):
        return value.strftime("%H:%M")
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


def check(cfg: Mapping[str, Any]) -> list[tuple[str, dict[str, str]]]:
    """Findings (code, placeholders), sorted by code."""
    found: dict[str, dict[str, str]] = {}

    def add(code: str, **values: Any) -> None:
        found.setdefault(code, {k: _fmt(v) for k, v in values.items()})

    # Times: earliest before latest, 0:00 is not a latest time
    for day in ("workday", "free"):
        for way in ("up", "down"):
            early = cfg[f"time_{way}_early_{day}"]
            late = cfg[f"time_{way}_late_{day}"]
            if early is None or late is None:
                continue
            if late == MIDNIGHT and way == "down":
                add("midnight", setting=f"time_{way}_late_{day}")
            elif early > late:
                add("time_order", early=early, late=late, setting=f"time_{way}_early_{day}")

    # Thresholds in the right order
    modes = (cfg["up_mode"], cfg["down_mode"])
    uses_light = any(m in (MODE_BRIGHTNESS, MODE_BRIGHTNESS_ELEVATION) for m in modes)
    if (
        uses_light
        and cfg["brightness_down"] > cfg["brightness_up"]
        and not cfg["brightness_reverse_block"]
        and _windows_overlap(cfg)
    ):
        # Each direction drives once a day; up and down can only follow each other
        # when the morning and evening windows overlap, and only without the lock
        add("brightness_order", up=cfg["brightness_up"], down=cfg["brightness_down"])
    if cfg["shading_brightness_end"] > cfg["shading_brightness_start"]:
        add(
            "shading_brightness_order",
            start=cfg["shading_brightness_start"],
            end=cfg["shading_brightness_end"],
        )
    if cfg["shading_elevation_min"] >= cfg["shading_elevation_max"]:
        add(
            "elevation_order",
            minimum=cfg["shading_elevation_min"],
            maximum=cfg["shading_elevation_max"],
        )
    if cfg["wind_hysteresis"] >= cfg["wind_threshold"]:
        add("wind_hysteresis", threshold=cfg["wind_threshold"], hysteresis=cfg["wind_hysteresis"])
    if cfg["pos_open"] == cfg["pos_closed"]:
        add("positions_equal", position=cfg["pos_open"])

    # Advent with an own day: the day must be valid
    if cfg["advent"]:
        for mode, day in (("advent_start", "advent_start_date"), ("advent_end", "advent_end_date")):
            if cfg[mode] == ADVENT_DATE and parse_day(cfg[day]) is None:
                add("advent_date", setting=day)

    # Functions without the sensor they need
    def needs(code: str, enabled: bool, *sources: str) -> None:
        if enabled and not any(cfg[s] for s in sources):
            add(code, setting=sources[0])

    needs("missing_brightness", uses_light, "brightness_sensor")
    needs("missing_calendar", cfg["time_source"] == WINDOWS_CALENDAR, "calendar")
    needs("missing_rain", cfg["rain_protection"], "rain_sensor")
    needs("missing_wind", cfg["wind_protection"], "wind_sensor")
    needs("missing_temperature", cfg["frost_mode"] != FROST_OFF, "outdoor_temperature_sensor")
    needs(
        "missing_temperature",
        cfg["heat_protection_temp"] is not None,
        "outdoor_temperature_sensor",
    )
    needs(
        "missing_window",
        cfg["lockout"] != LOCKOUT_OFF,
        "window_open_sensor",
        "window_tilted_sensor",
        "window_state_sensor",
    )
    needs(
        "missing_residents",
        MODE_RESIDENTS in modes,
        "residents_house",
        "residents_room",
    )
    needs("missing_time_entity", cfg["up_mode"] == MODE_ENTITY, "up_time_entity")
    needs("missing_time_entity", cfg["down_mode"] == MODE_ENTITY, "down_time_entity")
    needs(
        "missing_schedule_entity",
        MODE_SCHEDULE in (cfg["up_mode"], cfg["down_mode"]),
        "schedule_entity",
    )
    if bool(cfg["quiet_start"] or cfg["quiet_start_entity"]) != bool(
        cfg["quiet_end"] or cfg["quiet_end_entity"]
    ):
        add("quiet_incomplete")
    if not horizon_valid(cfg["horizon"]):
        add("horizon_invalid", value=cfg["horizon"])
    depth = [cfg["window_sill"], cfg["window_height"], cfg["sun_depth"]]
    if any(v is not None for v in depth[:2]) and any(v is None for v in depth):
        add("depth_incomplete")
    if cfg["glare"] and cfg["glare_brightness_end"] > cfg["glare_brightness_start"]:
        add(
            "glare_brightness_order",
            start=cfg["glare_brightness_start"],
            end=cfg["glare_brightness_end"],
        )
    if (
        cfg["close_above_temp"] is not None
        and cfg["close_below_temp"] is not None
        and cfg["close_below_temp"] >= cfg["close_above_temp"]
    ):
        add(
            "temp_limits_order",
            below=cfg["close_below_temp"],
            above=cfg["close_above_temp"],
        )
    needs(
        "missing_temperature",
        cfg["close_above_temp"] is not None or cfg["close_below_temp"] is not None,
        "outdoor_temperature_sensor",
    )
    needs(
        "missing_trigger_position",
        bool(cfg["trigger_entity"]),
        "trigger_position",
        "trigger_position2",
    )
    return sorted(found.items())


def _windows_overlap(cfg: Mapping[str, Any]) -> bool:
    """Evening window starts before the morning window ends (workday or day off)."""
    for day in ("workday", "free"):
        late_up = cfg[f"time_up_late_{day}"]
        early_down = cfg[f"time_down_early_{day}"]
        if late_up is not None and early_down is not None and early_down < late_up:
            return True
    return False
