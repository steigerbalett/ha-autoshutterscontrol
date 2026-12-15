"""Presence simulation on holiday, statistics, maintenance and calibration."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.autoshutterscontrol.engine.arbiter import (
    REASON_PRESENCE,
    TRIGGER_PRESENCE,
    Situation,
    build_wishes,
    decide,
)
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.special import presence_now, presence_plan

from .helpers import COVER, cover_subentry, local, setup_entry
from .test_stage4 import TIME_MODE, eid, follow, noon, put, switch, tick  # noqa: F401


def test_presence_plan() -> None:
    start = local(2026, 11, 25, 9, 0)
    end = local(2026, 11, 25, 15, 0)
    plan = presence_plan("seed-a", start, end, 3)
    assert plan == presence_plan("seed-a", start, end, 3)
    assert plan != presence_plan("seed-b", start, end, 3)
    assert 1 <= len(plan) <= 3
    for begin, finish, position in plan:
        assert start <= begin < finish <= end
        assert 15 <= (finish - begin).total_seconds() / 60 <= 45
        assert 20 <= position <= 70
    # No overlaps
    for (_, a_end, _), (b_start, _, _) in zip(plan, plan[1:], strict=False):
        assert a_end <= b_start
    begin, _finish, position = plan[0]
    assert presence_now(plan, begin + timedelta(minutes=1)) == position
    assert presence_now(plan, start - timedelta(minutes=1)) is None
    assert presence_plan("x", end, start, 3) == []


def test_presence_wish_only_instead_of_open() -> None:
    cfg = resolve({})
    wishes = build_wishes(cfg, trigger=TRIGGER_PRESENCE, is_day=True, presence=40)
    decision = decide(cfg, Situation(trigger=TRIGGER_PRESENCE, current_position=100), wishes)
    assert (decision.position, decision.reason) == (40, REASON_PRESENCE)
    # Shading wins
    wishes = build_wishes(cfg, trigger=TRIGGER_PRESENCE, is_day=True, shaded=True, presence=40)
    assert min(wishes, key=lambda w: w.priority).source == "shading"
    # At night nothing
    wishes = build_wishes(cfg, trigger=TRIGGER_PRESENCE, is_day=False, presence=40)
    assert all(w.source != "presence" for w in wishes)


async def test_presence_simulation_on_holiday(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    calls = noon
    entry = await setup_entry(
        hass, TIME_MODE, [cover_subentry(settings={"holiday_simulation": True})]
    )
    controller = entry.runtime_data.controllers["sub_cover"]
    assert controller.presence_plan(local(2026, 11, 25, 12, 0))
    # A known plan for the test (the plan itself is random per installation)
    begin, finish, position = local(2026, 11, 25, 12, 10), local(2026, 11, 25, 12, 40), 40
    controller._presence_plan = (begin.date(), [(begin, finish, position)])
    # Without the switch Holiday: nothing
    await tick(hass, freezer, begin + timedelta(minutes=1))
    assert calls == []
    await switch(hass, "global_holiday")
    await tick(hass, freezer, begin + timedelta(minutes=2))
    assert calls[-1].data["position"] == position
    follow(hass, calls, position)
    await hass.async_block_till_done()
    await tick(hass, freezer, finish + timedelta(minutes=1))
    assert calls[-1].data["position"] == 100


async def test_statistics_and_maintenance(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "notify_services": "notify.mobile_app_phone"},
        [cover_subentry(settings={"maintenance_drives": 2, "drive_time": 30})],
    )
    controller = entry.runtime_data.controllers["sub_cover"]
    for position in (50, 0):
        controller.drive_to(position, respect_rules=False)
        await hass.async_block_till_done()
        follow(hass, calls, position)
        await hass.async_block_till_done()
    drives = hass.states.get(eid(hass, "sensor", "drives"))
    assert drives.state == "2"
    assert drives.attributes["today"] == 2
    # 100 -> 50 -> 0 at 30 s for the whole way: 30 s
    assert drives.attributes["motor_runtime_h"] == round(30 / 3600, 2)
    assert hass.states.get(eid(hass, "binary_sensor", "maintenance")).state == "on"
    assert sent[-1].data["data"]["actions"][0]["action"] == "ASC_SERVICE_DONE_sub_cover"
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_SERVICE_DONE_sub_cover"})
    await hass.async_block_till_done()
    assert hass.states.get(eid(hass, "binary_sensor", "maintenance")).state == "off"
    assert hass.states.get(eid(hass, "sensor", "drives")).state == "2"
    await hass.services.async_call(
        "button", "press", {"entity_id": eid(hass, "button", "maintenance_done")}, blocking=True
    )


async def test_calibration_of_timed_cover(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    closes = async_mock_service(hass, "cover", "close_cover")
    hass.states.async_set(COVER, "open", {"supported_features": 11})
    entry = await setup_entry(
        hass,
        TIME_MODE,
        [cover_subentry(settings={"timed_position": True, "calibrate_days": 7})],
    )
    controller = entry.runtime_data.controllers["sub_cover"]
    # Evening: closes to the end (a calibration by itself)
    await tick(hass, freezer, local(2026, 11, 25, 16, 0, 1))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(closes) == 1
    hass.states.async_set(COVER, "closed", {"supported_features": 11}, context=closes[-1].context)
    await hass.async_block_till_done()
    assert controller.stats.get("end_run")
    await tick(hass, freezer, local(2026, 11, 25, 23, 0))
    assert len(closes) == 1
    # A week without an end stop: one more close at night
    controller.stats["end_run"] = (local(2026, 11, 17, 12, 0)).isoformat()
    await tick(hass, freezer, local(2026, 11, 25, 23, 30))
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(closes) == 2
    assert controller.stats.get("calibrated")
    await tick(hass, freezer, local(2026, 11, 26, 0, 30))
    assert len(closes) == 2
