"""1.1.1-beta.4: schedule helper, fallback without alarm, W/m² sensors, minimum interval."""

from __future__ import annotations

from datetime import date, datetime, time
import json
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
import pytest

from custom_components.autoshutterscontrol.engine.checks import check
from custom_components.autoshutterscontrol.engine.schedule import day_schedule
from custom_components.autoshutterscontrol.runtime import schedule_plan, schedule_time

from .helpers import local, setup_entry
from .test_073 import state as entity_state
from .test_engine_073 import SUN, TZ, cfg
from .test_stage3 import (
    LUX,
    SHADING,
    TEMP,
    eid,
    follow,
    minutes,
    noon as noon,  # noqa: F401
    state,
    tick,
)

ALARM_CFG = {
    "up_mode": "entity",
    "down_mode": "time",
    "time_up_early_workday": time(5, 0),
    "time_up_late_workday": time(8, 30),
}


def test_fallback_without_alarm() -> None:
    day = date(2026, 11, 25)
    none = {"entity_time": lambda _d, _day: None}
    # Default as before: the latest morning time
    sched = day_schedule(cfg(**ALARM_CFG), day, SUN, TZ, lambda _d: True, **none)
    assert sched.up == datetime(2026, 11, 25, 8, 30, tzinfo=TZ)
    sched = day_schedule(
        cfg(**ALARM_CFG, up_fallback="time"), day, SUN, TZ, lambda _d: True, **none
    )
    assert sched.up == datetime(2026, 11, 25, 5, 0, tzinfo=TZ)
    sched = day_schedule(
        cfg(**ALARM_CFG, up_fallback="astro"), day, SUN, TZ, lambda _d: True, **none
    )
    sunrise = SUN.morning(day, "real", 0)
    assert sched.up == min(max(sunrise, sched.up_early), datetime(2026, 11, 25, 8, 30, tzinfo=TZ))
    assert sched.up.hour == 7
    # An alarm with offset: 10 minutes before
    alarm = datetime(2026, 11, 25, 6, 0, tzinfo=TZ)
    sched = day_schedule(
        cfg(**ALARM_CFG, offset_up=-10),
        day,
        SUN,
        TZ,
        lambda _d: True,
        entity_time=lambda _d, _day: alarm,
    )
    assert sched.up == datetime(2026, 11, 25, 5, 50, tzinfo=TZ)


def test_schedule_mode_not_clamped() -> None:
    plan = schedule_plan(
        {
            "friday": [{"from": "06:30:00", "to": "12:00:00"}, {"from": "14:00", "to": "23:15"}],
            "monday": [{"from": time(6, 0), "to": time(21, 0)}],
        }
    )
    c = cfg(up_mode="schedule", down_mode="schedule", schedule_entity="schedule.plan")
    friday = date(2026, 11, 27)

    def times(direction, day):
        return schedule_time(plan, direction, day, TZ)

    sched = day_schedule(c, friday, SUN, TZ, lambda _d: True, entity_time=times)
    assert sched.up == datetime(2026, 11, 27, 6, 30, tzinfo=TZ)
    # After the latest time 22:00: the schedule is the weekly plan
    assert sched.down == datetime(2026, 11, 27, 23, 15, tzinfo=TZ)
    assert sched.down_late == sched.down
    # No block on Tuesday: fallback
    sched = day_schedule(c, date(2026, 11, 24), SUN, TZ, lambda _d: True, entity_time=times)
    assert sched.up.time() == time(8, 30)


def test_missing_schedule_entity_check() -> None:
    codes = [code for code, _ in check(cfg(down_mode="schedule"))]
    assert "missing_schedule_entity" in codes
    codes = [code for code, _ in check(cfg(down_mode="schedule", schedule_entity="schedule.plan"))]
    assert "missing_schedule_entity" not in codes


# The schedule helper keeps its own timer for the next block
@pytest.mark.parametrize("expected_lingering_timers", [True])
async def test_schedule_helper_live(hass: HomeAssistant, noon, freezer) -> None:
    assert await async_setup_component(
        hass,
        "schedule",
        {
            "schedule": {
                "plan": {
                    "name": "Plan",
                    "thursday": [{"from": "06:45:00", "to": "21:30:00"}],
                }
            }
        },
    )
    await hass.async_block_till_done()
    await setup_entry(
        hass,
        {"up_mode": "schedule", "down_mode": "schedule", "schedule_entity": "schedule.plan"},
    )
    await hass.async_block_till_done()
    # Wednesday 17 June 12:00, no block today: fallback (earliest evening time 16:00)
    assert entity_state(hass, eid(hass, "sensor", "next_down")) == "2026-06-17T14:00:00+00:00"
    # Thursday from the block
    assert entity_state(hass, eid(hass, "sensor", "next_up")) == "2026-06-18T04:45:00+00:00"


async def test_irradiance_counts_as_lux(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    # 420 W/m² x 120 = 50 400 lx: above the start threshold of 35 000 lx
    state(hass, LUX, "420", unit_of_measurement="W/m²")
    state(hass, TEMP, "25")
    entry = await setup_entry(hass, {**SHADING, "shading_delay_start": 0})
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 1))
    assert calls[-1].data["position"] == 30
    info = entry.runtime_data.controllers["sub_cover"].summary()["shading_info"]
    assert info["brightness"] == 50400
    assert entry.runtime_data.controllers["sub_cover"].brightness([LUX]) == 50400


async def test_minimum_interval(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    state(hass, LUX, "50000")
    state(hass, TEMP, "25")
    entry = await setup_entry(
        hass,
        {**SHADING, "shading_delay_start": 0, "shading_delay_end": 0, "drive_min_interval": 60},
    )
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 1))
    assert calls[-1].data["position"] == 30
    follow(hass, calls, 30)
    count = len(calls)
    # Clouds: shading ends, but the cover waits for the minimum interval
    await tick(hass, freezer, local(2026, 6, 17, 13, 20))
    state(hass, LUX, "5000")
    await hass.async_block_till_done()
    await tick(hass, freezer, local(2026, 6, 17, 13, 21))
    assert len(calls) == count
    ctrl = entry.runtime_data.controllers["sub_cover"]
    assert ctrl.interval_until() is not None
    assert ctrl.summary()["interval_until"] is not None
    await minutes(hass, freezer, local(2026, 6, 17, 13, 40), 15)
    assert len(calls) == count
    await tick(hass, freezer, local(2026, 6, 17, 14, 0, 30))
    assert calls[-1].data["position"] == 100


async def test_minimum_interval_never_holds_window(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    state(hass, LUX, "50000")
    state(hass, TEMP, "25")
    entry = await setup_entry(hass, {**SHADING, "shading_delay_start": 0, "drive_min_interval": 60})
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 1))
    assert calls[-1].data["position"] == 30
    ctrl = entry.runtime_data.controllers["sub_cover"]
    # The own button (apply target) is a user command: never held back
    from custom_components.autoshutterscontrol.engine.arbiter import TRIGGER_APPLY_TARGET

    decision = ctrl.target(TRIGGER_APPLY_TARGET)
    assert ctrl._interval_wait(TRIGGER_APPLY_TARGET, decision) == 0


def test_time_entity_names() -> None:
    root = Path(__file__).parent.parent / "custom_components" / "autoshutterscontrol"
    de = json.loads((root / "translations" / "de.json").read_text())["entity"]["time"]
    assert de["time_down_late_free"]["name"] == "Schließen spätestens (freier Tag)"
    en = json.loads((root / "translations" / "en.json").read_text())["entity"]["time"]
    assert en["time_up_early_workday"]["name"] == "Morning earliest (workday)"
