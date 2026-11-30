"""0.11.4: blocking before the scheduled drives, shading time slots, lock action, FHEM."""

from __future__ import annotations

from datetime import time

from custom_components.autoshutterscontrol.engine import fhem
from custom_components.autoshutterscontrol.engine.arbiter import (
    BLOCK_BEFORE_DRIVE,
    KIND_CLOSE,
    KIND_OPEN,
    KIND_SHADING,
    PRIO_SCHEDULE,
    PRIO_SHADING,
    PRIO_WIND_RAIN,
    TRIGGER_PROTECTION,
    TRIGGER_SCHEDULE_UP,
    TRIGGER_SHADING,
    TRIGGER_SHADING_END,
    Situation,
    Wish,
    decide,
)
from custom_components.autoshutterscontrol.engine.shading import in_time_window, time_slots

from .test_engine import cfg


def test_block_before_scheduled_drive() -> None:
    c = cfg()
    shade = Wish(PRIO_SHADING, "shading", KIND_SHADING, 30, "shading")
    before_up = Situation(TRIGGER_SHADING, current_position=100, before_up=True)
    assert decide(c, before_up, [shade]).blocked_by == BLOCK_BEFORE_DRIVE
    assert decide(c, Situation(TRIGGER_SHADING, current_position=100), [shade]).drive
    # Protections still drive
    wind = Wish(PRIO_WIND_RAIN, "wind", KIND_CLOSE, 0, "wind")
    protection = Situation(TRIGGER_PROTECTION, current_position=100, before_up=True)
    assert decide(c, protection, [wind]).drive
    # Shortly before the evening closing: no opening at the end of the shading
    up = Wish(PRIO_SCHEDULE, "schedule", KIND_OPEN, 100, "open")
    end = Situation(TRIGGER_SHADING_END, current_position=30, before_down=True)
    assert decide(cfg(shading_end_open=True), end, [up]).blocked_by == BLOCK_BEFORE_DRIVE
    # The scheduled drive itself is not held back
    morning = Situation(TRIGGER_SCHEDULE_UP, current_position=0, before_down=True)
    assert decide(c, morning, [up]).drive


def test_time_slots() -> None:
    assert time_slots("09:00-13:00 14:00-18:30") == [
        (time(9), time(13)),
        (time(14), time(18, 30)),
    ]
    assert time_slots("9:00-13:00") == [(time(9), time(13))]
    assert time_slots("09:00-25:00") == []
    c = cfg(shading_time_slots="09:00-13:00 14:00-18:00")
    assert in_time_window(c, time(10))
    assert not in_time_window(c, time(13, 30))
    assert in_time_window(c, time(17))
    assert in_time_window(cfg(), time(13, 30))


def test_fhem_blocking_and_manual() -> None:
    imp = fhem.convert(
        "defmod ASC AutoShuttersControl\nattr ASC ASC_blockAscDrivesAfterManual 1\n"
        "defmod R dummy\nattr R ASC 1\nattr R ASC_BlockingTime_beforDayOpen 3600\n"
        "attr R ASC_BlockingTime_beforeNightClose 1800\n"
    )
    assert imp.shutters["R"]["block_before_up"] == 60
    assert imp.shutters["R"]["block_before_down"] == 30
    assert set(imp.global_settings["override_blocks"]) == {"open", "close", "ventilate", "shading"}
    assert imp.global_settings["manual_known"] is True
