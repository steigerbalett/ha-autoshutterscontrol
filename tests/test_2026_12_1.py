"""2026.12.1: morning privacy by time, brightness, time and brightness, time or brightness."""

from __future__ import annotations

from datetime import timedelta

from custom_components.autoshutterscontrol.engine import fhem
from custom_components.autoshutterscontrol.engine.daynight import (
    PRIVACY_UP,
    DayMarks,
    privacy_times,
    privacy_up_by_brightness,
)
from custom_components.autoshutterscontrol.engine.schedule import day_schedule, default_workday
from custom_components.autoshutterscontrol.engine.settings import BY_KEY, LEVEL_GLOBAL, hidden

from .test_engine_stage2 import DAY, SUN, TZ, at, cfg


def _cfg(mode: str):
    return cfg(
        up_mode="brightness",
        brightness_up=1500,
        privacy_up_minutes=30,
        privacy_up_brightness=600,
        privacy_up_mode=mode,
    )


def test_default_is_time_and_brightness() -> None:
    assert BY_KEY["privacy_up_mode"].default == "time_and_brightness"


def test_by_time_ignores_brightness() -> None:
    c = _cfg("time")
    s = day_schedule(c, DAY, SUN, TZ, default_workday)
    assert PRIVACY_UP in privacy_times(c, s, DayMarks())
    assert not privacy_up_by_brightness(c, s, DayMarks(), at(5, 10), 800)


def test_by_brightness_ignores_time() -> None:
    c = _cfg("brightness")
    s = day_schedule(c, DAY, SUN, TZ, default_workday)
    assert PRIVACY_UP not in privacy_times(c, s, DayMarks())
    assert privacy_up_by_brightness(c, s, DayMarks(), at(5, 10), 800)
    # A brightness mark of the day starts it
    times = privacy_times(c, s, DayMarks(privacy_up=at(5, 10)))
    assert times[PRIVACY_UP] == at(5, 10)


def test_time_or_brightness_whichever_first() -> None:
    c = _cfg("time_or_brightness")
    s = day_schedule(c, DAY, SUN, TZ, default_workday)
    by_time = privacy_times(c, s, DayMarks())[PRIVACY_UP]
    assert by_time == s.up - timedelta(minutes=30)
    # Bright enough long before the minutes: starts at once
    assert privacy_up_by_brightness(c, s, DayMarks(), at(5, 10), 800)
    assert privacy_times(c, s, DayMarks(privacy_up=at(5, 10)))[PRIVACY_UP] == at(5, 10)


def test_time_and_brightness_both_needed() -> None:
    c = _cfg("time_and_brightness")
    s = day_schedule(c, DAY, SUN, TZ, default_workday)
    window = s.up - timedelta(minutes=30)
    # The time alone does not start it
    assert PRIVACY_UP not in privacy_times(c, s, DayMarks())
    # Bright enough, but before the minutes: not yet
    assert window > at(5, 10)
    assert not privacy_up_by_brightness(c, s, DayMarks(), at(5, 10), 800)
    # Within the minutes but too dark: not yet
    assert not privacy_up_by_brightness(c, s, DayMarks(), window, 500)
    # Within the minutes and bright enough
    assert privacy_up_by_brightness(c, s, DayMarks(), window, 800)


def test_time_and_brightness_with_one_value() -> None:
    # Without a brightness value the time alone counts, without minutes the brightness
    c = cfg(up_mode="brightness", brightness_up=1500, privacy_up_minutes=30)
    s = day_schedule(c, DAY, SUN, TZ, default_workday)
    assert PRIVACY_UP in privacy_times(c, s, DayMarks())
    c = cfg(up_mode="brightness", brightness_up=1500, privacy_up_brightness=600)
    s = day_schedule(c, DAY, SUN, TZ, default_workday)
    assert privacy_up_by_brightness(c, s, DayMarks(), at(5, 10), 800)


def _shown(key: str, mode: str) -> bool:
    return not hidden(BY_KEY[key], LEVEL_GLOBAL, {}, {"privacy_up_mode": mode})


def test_fields_follow_the_mode() -> None:
    assert _shown("privacy_up_minutes", "time")
    assert not _shown("privacy_up_brightness", "time")
    assert not _shown("privacy_up_minutes", "brightness")
    assert _shown("privacy_up_brightness", "brightness")
    for mode in ("time_and_brightness", "time_or_brightness"):
        assert _shown("privacy_up_minutes", mode)
        assert _shown("privacy_up_brightness", mode)


def test_fhem_import_sets_the_mode() -> None:
    imp = fhem.convert(
        "defmod A dummy\nattr A ASC 2\nattr A ASC_PrivacyUpValue_beforeDayOpen 1800\n"
        "defmod B dummy\nattr B ASC 2\nattr B ASC_PrivacyUpValue_beforeDayOpen 1800:600\n"
        "defmod C dummy\nattr C ASC 2\nattr C ASC_PrivacyUpValue_beforeDayOpen -1:600\n"
    )
    assert imp.shutters["A"]["privacy_up_mode"] == "time"
    # FHEM: whichever comes first
    assert imp.shutters["B"]["privacy_up_mode"] == "time_or_brightness"
    assert imp.shutters["C"]["privacy_up_mode"] == "brightness"
