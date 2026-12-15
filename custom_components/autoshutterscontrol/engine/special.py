"""Advent, external trigger, wiggle."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date, datetime, time, timedelta, tzinfo
import math
import random
from typing import Any

from .period import in_period, parse_day
from .settings import ADVENT_CANDLEMAS, ADVENT_DATE, ADVENT_DEAD_SUNDAY


def first_advent(year: int) -> date:
    """First Sunday of Advent (fourth Sunday before Christmas)."""
    christmas = date(year, 12, 25)
    # Sunday before Christmas (or Christmas Eve's Sunday)
    days_back = (christmas.weekday() + 1) % 7 or 7
    fourth = christmas - timedelta(days=days_back)
    return fourth - timedelta(weeks=3)


def advent_start(cfg: Mapping[str, Any], year: int) -> tuple[int, int]:
    """(month, day) Advent starts in a year: first Sunday of Advent or a fixed day."""
    if cfg.get("advent_start") == ADVENT_DATE:
        fixed = parse_day(cfg.get("advent_start_date"))
        if fixed is not None:
            return fixed
    first = first_advent(year)
    if cfg.get("advent_start") == ADVENT_DEAD_SUNDAY:
        first -= timedelta(weeks=1)
    return first.month, first.day


def advent_end(cfg: Mapping[str, Any]) -> tuple[int, int]:
    """(month, day) Advent ends: 6 January, 2 February or a fixed day."""
    if cfg["advent_end"] == ADVENT_DATE:
        fixed = parse_day(cfg.get("advent_end_date"))
        if fixed is not None:
            return fixed
    if cfg["advent_end"] == ADVENT_CANDLEMAS:
        return 2, 2
    return 1, 6


def advent_active(cfg: Mapping[str, Any], day: date) -> bool:
    """From the start (first Sunday of Advent or a day) until the end, across the new year.

    The first Sunday of Advent is taken from the year in which the period starts.
    """
    end = advent_end(cfg)
    start = advent_start(cfg, day.year)
    if start > end and (day.month, day.day) <= end:
        # Across the new year: these days belong to the period that started last year
        start = advent_start(cfg, day.year - 1)
    return in_period(day, start, end)


def trigger_position(cfg: Mapping[str, Any], state: str | None) -> int | None:
    """Position for the state of the external trigger entity (two active values)."""
    if state is None or not cfg["trigger_entity"]:
        return None
    value = str(state).strip().lower()
    for key, pos_key in (
        ("trigger_value", "trigger_position"),
        ("trigger_value2", "trigger_position2"),
    ):
        wanted = cfg[key]
        if wanted is not None and cfg[pos_key] is not None and value == str(wanted).strip().lower():
            return cfg[pos_key]
    return None


def wiggle_target(cfg: Mapping[str, Any], current: float) -> int:
    """Position for a short wiggle: down by the value, up near the bottom."""
    step = cfg["wiggle_value"]
    if current - step >= 0:
        return int(round(current - step))
    return int(round(min(100, current + step)))


# Media player states that mean the screen is off
_TV_OFF_STATES = frozenset({"off", "standby", "unavailable", "unknown", ""})
# Without a brightness sensor TV privacy starts below this sun elevation
TV_SUN_ELEVATION = 3.0


def tv_entity_on(domain: str, state: str | None, power_limit: float) -> bool:
    """One TV entity: on (media player not off/standby, switch on, power above the limit)."""
    if state is None:
        return False
    value = str(state).strip().lower()
    if domain == "media_player":
        return value not in _TV_OFF_STATES
    if domain == "sensor":
        try:
            return float(value) >= power_limit
        except ValueError:
            return False
    return value == "on"


def tv_dark(cfg: Mapping[str, Any], brightness: float | None, elevation: float | None) -> bool:
    """Dark enough that the screen can be seen from outside.

    Brightness at or below the limit; without a brightness value the sun below
    a few degrees (about the same light on a clear day).
    """
    if brightness is not None:
        return brightness <= cfg["tv_brightness"]
    return elevation is not None and elevation < TV_SUN_ELEVATION


# Inputs that report a press (their state is the time of the last press)
PRESS_DOMAINS = frozenset({"button", "input_button", "event"})


def alarm_entity_on(domain: str, state: str | None) -> bool:
    """Smoke alarm or panic input on (an alarm panel counts when triggered)."""
    if state is None:
        return False
    value = str(state).strip().lower()
    if domain == "alarm_control_panel":
        return value == "triggered"
    if domain in PRESS_DOMAINS:
        return False
    return value == "on"


def pressed(old: str | None, new: str | None) -> bool:
    """A button, input button or event entity was pressed (not restored, not unavailable)."""
    unusable = (None, "unavailable", "unknown")
    return old not in unusable and new not in unusable and old != new


def parse_alarm(state: str | None, now: datetime, tz: tzinfo) -> datetime | None:
    """Time of the next alarm: a timestamp sensor (phone) or an input_datetime.

    A time without a date (input_datetime with time only) is the next one from now.
    """
    if state is None or str(state).strip().lower() in ("", "unavailable", "unknown", "none"):
        return None
    text = str(state).strip()
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        try:
            clock = time.fromisoformat(text)
        except ValueError:
            return None
        local = now.astimezone(tz)
        moment = datetime.combine(local.date(), clock, tzinfo=tz)
        if moment < local - timedelta(hours=3):
            # Long past today: tomorrow's alarm
            moment += timedelta(days=1)
        return moment
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=tz)
    return moment


def wake_level(now: datetime, alarm: datetime | None, minutes: int, steps: int) -> float | None:
    """How far the wake-up light is (0..1 in ``steps`` steps) before the alarm, else None."""
    if alarm is None or now >= alarm:
        return None
    if minutes <= 0:
        return None
    start = alarm - timedelta(minutes=minutes)
    if now < start:
        return None
    steps = max(1, steps)
    done = (now - start) / (alarm - start)
    return min(steps, math.floor(done * steps) + 1) / steps


def warning_on(domain: str, state: str | None, level: float) -> bool:
    """A weather warning is on: binary sensor / switch on, or a warning level from ``level``."""
    if state is None:
        return False
    value = str(state).strip().lower()
    if value in ("on", "true", "triggered"):
        return True
    if domain in ("binary_sensor", "input_boolean", "switch"):
        return False
    try:
        return float(value) >= level
    except ValueError:
        return False


# Presence simulation: how long a cover stays at its random position (minutes)
PRESENCE_MINUTES = (15, 45)
PRESENCE_POSITIONS = (20, 70)


def presence_plan(
    key: str, start: datetime, end: datetime, count: int
) -> list[tuple[datetime, datetime, int]]:
    """Random drives of one cover on one day (the same after a restart).

    Up to ``count`` periods between ``start`` and ``end`` (local day time) with a
    position between 20 and 70 %; periods do not overlap.
    """
    rng = random.Random(key)  # noqa: S311
    out: list[tuple[datetime, datetime, int]] = []
    if end <= start or count <= 0:
        return out
    span = (end - start).total_seconds()
    for _ in range(count):
        minutes = rng.randint(*PRESENCE_MINUTES)
        if span <= minutes * 60:
            break
        begin = start + timedelta(seconds=rng.uniform(0, span - minutes * 60))
        begin = begin.replace(second=0, microsecond=0)
        finish = begin + timedelta(minutes=minutes)
        position = rng.randrange(PRESENCE_POSITIONS[0], PRESENCE_POSITIONS[1] + 1, 5)
        if all(finish <= a or begin >= b for a, b, _ in out):
            out.append((begin, finish, position))
    return sorted(out)


def presence_now(plan: list[tuple[datetime, datetime, int]], now: datetime) -> int | None:
    """Position of the presence simulation at ``now``, None outside its periods."""
    for begin, finish, position in plan:
        if begin <= now < finish:
            return position
    return None
