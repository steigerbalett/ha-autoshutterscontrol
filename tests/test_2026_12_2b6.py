"""2026.12.2-beta.6: morning privacy on days off from the workday time (optional)."""

from __future__ import annotations

from datetime import time, timedelta

from custom_components.autoshutterscontrol.engine.daynight import (
    PRIVACY_UP,
    DayMarks,
    privacy_phase,
    privacy_times,
    privacy_up_by_brightness,
)
from custom_components.autoshutterscontrol.engine.schedule import day_schedule
from custom_components.autoshutterscontrol.engine.settings import BY_KEY

from .test_engine_stage2 import DAY, SUN, TZ, at, cfg


def _cfg(flag: bool, mode: str = "time"):
    return cfg(
        up_mode="time",
        time_up_early_workday=time(6, 30),
        time_up_early_free=time(9, 0),
        privacy_up_minutes=30,
        privacy_up_mode=mode,
        privacy_up_brightness=600,
        privacy_up_workday=flag,
    )


def _free(_day) -> bool:
    return False


def _work(_day) -> bool:
    return True


def test_default_off() -> None:
    assert BY_KEY["privacy_up_workday"].default is False


def test_off_starts_before_the_free_morning() -> None:
    c = _cfg(False)
    s = day_schedule(c, DAY, SUN, TZ, _free)
    assert s.workday_up is None
    assert privacy_times(c, s, DayMarks())[PRIVACY_UP] == at(8, 30)


def test_on_starts_at_the_workday_time_and_holds() -> None:
    c = _cfg(True)
    s = day_schedule(c, DAY, SUN, TZ, _free)
    assert s.up == at(9, 0)
    assert privacy_times(c, s, DayMarks())[PRIVACY_UP] == at(6, 0)
    assert privacy_phase(c, s, DayMarks(), at(5, 59)) is None
    assert privacy_phase(c, s, DayMarks(), at(6, 0)) == PRIVACY_UP
    assert privacy_phase(c, s, DayMarks(), at(8, 59)) == PRIVACY_UP
    assert privacy_phase(c, s, DayMarks(), at(9, 0)) is None


def test_on_workday_unchanged() -> None:
    c = _cfg(True)
    s = day_schedule(c, DAY, SUN, TZ, _work)
    assert s.workday_up is None
    assert privacy_times(c, s, DayMarks())[PRIVACY_UP] == at(6, 0)


def test_on_with_brightness_from_the_workday_minutes() -> None:
    c = _cfg(True, "time_and_brightness")
    s = day_schedule(c, DAY, SUN, TZ, _free)
    assert not privacy_up_by_brightness(c, s, DayMarks(), at(5, 50), 800)
    # Not before the earliest workday opening (6:30), then until the morning drive
    assert not privacy_up_by_brightness(c, s, DayMarks(), at(6, 10), 800)
    assert privacy_up_by_brightness(c, s, DayMarks(), at(6, 35), 800)
    assert privacy_up_by_brightness(c, s, DayMarks(), at(8, 50), 800)
    assert s.up - timedelta(minutes=1) == at(8, 59)
