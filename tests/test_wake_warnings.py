"""Wake-up light before the phone alarm, storm and hail warnings."""

from __future__ import annotations

from datetime import timedelta
from zoneinfo import ZoneInfo

from homeassistant.core import HomeAssistant

from custom_components.autoshutterscontrol.engine.arbiter import (
    PRIO_SCHEDULE,
    REASON_HAIL,
    REASON_WAKE,
    TRIGGER_WAKE,
    Situation,
    Wish,
    awning_wishes,
    build_wishes,
    decide,
    hail_wish,
    wake_wish,
)
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.settings import KIND_CLOSE
from custom_components.autoshutterscontrol.engine.special import parse_alarm, wake_level, warning_on

from .helpers import cover_subentry, local, setup_entry
from .test_stage4 import TIME_MODE, follow, noon, put, reason, tick  # noqa: F401

ALARM = "sensor.phone_next_alarm"
DWD = "sensor.dwd_warning_level"
HAIL = "binary_sensor.hail_warning"
TZ = ZoneInfo("Europe/Berlin")
CLOSED = Wish(PRIO_SCHEDULE, "schedule", KIND_CLOSE, 0, "night_close")


def test_parse_alarm() -> None:
    now = local(2026, 11, 26, 4, 0)
    assert parse_alarm("2026-11-26T04:30:00+00:00", now, TZ) == local(2026, 11, 26, 5, 30)
    assert parse_alarm("unavailable", now, TZ) is None
    assert parse_alarm(None, now, TZ) is None
    assert parse_alarm("nonsense", now, TZ) is None
    # input_datetime with time only: the next one
    assert parse_alarm("05:30:00", now, TZ) == local(2026, 11, 26, 5, 30)
    assert parse_alarm("05:30:00", local(2026, 11, 26, 22, 0), TZ) == local(2026, 11, 27, 5, 30)
    # input_datetime with date, without a time zone: local time
    assert parse_alarm("2026-11-26 05:30:00", now, TZ) == local(2026, 11, 26, 5, 30)


def test_wake_level() -> None:
    alarm = local(2026, 11, 26, 5, 30)
    assert wake_level(alarm - timedelta(minutes=16), alarm, 15, 3) is None
    assert wake_level(alarm - timedelta(minutes=15), alarm, 15, 3) == 1 / 3
    assert wake_level(alarm - timedelta(minutes=9), alarm, 15, 3) == 2 / 3
    assert wake_level(alarm - timedelta(minutes=1), alarm, 15, 3) == 1
    assert wake_level(alarm, alarm, 15, 3) is None
    assert wake_level(alarm - timedelta(minutes=5), alarm, 0, 3) is None
    assert wake_level(alarm - timedelta(minutes=5), None, 15, 3) is None


def test_wake_wish_only_opens() -> None:
    cfg = resolve({})
    wish = wake_wish(cfg, 1 / 3, CLOSED)
    assert (wish.position, wish.reason, wish.source) == (33, REASON_WAKE, "wake")
    assert wake_wish(resolve({"pos_wake": 60}), 1.0, CLOSED).position == 60
    open_ = Wish(PRIO_SCHEDULE, "schedule", "open", 100, "day_open")
    assert wake_wish(cfg, 1.0, open_) is None
    assert wake_wish(cfg, None, CLOSED) is None
    # Wins over the night and the sleeping residents, and over quiet hours
    wishes = build_wishes(cfg, trigger=TRIGGER_WAKE, is_day=False, sleeping=True, wake=0.5)
    decision = decide(cfg, Situation(trigger=TRIGGER_WAKE, current_position=0, quiet=True), wishes)
    assert (decision.drive, decision.position, decision.reason) == (True, 50, REASON_WAKE)


def test_warning_on() -> None:
    assert warning_on("binary_sensor", "on", 2)
    assert not warning_on("binary_sensor", "off", 2)
    assert not warning_on("binary_sensor", "3", 2)
    assert warning_on("sensor", "2", 2)
    assert warning_on("sensor", "3.0", 2)
    assert not warning_on("sensor", "1", 2)
    assert not warning_on("sensor", "unknown", 2)
    assert not warning_on("sensor", None, 2)


def test_hail_wishes() -> None:
    cfg = resolve({})
    assert hail_wish(cfg, True).position == cfg["pos_closed"]
    assert hail_wish(resolve({"pos_hail": 20}), True).position == 20
    assert hail_wish(cfg, False) is None
    awning = awning_wishes(cfg, is_day=True, shaded=True, hail=True)
    assert min(awning, key=lambda w: w.priority).reason == REASON_HAIL


async def test_wake_up_light(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(ALARM, "unknown")
    await setup_entry(
        hass,
        {**TIME_MODE, "time_up_early_workday": "07:00"},
        [cover_subentry(settings={"wake_entity": ALARM, "wake_minutes": 15, "wake_steps": 3})],
    )
    await tick(hass, freezer, local(2026, 11, 25, 23, 0))
    assert calls[-1].data["position"] == 0
    follow(hass, calls, 0)
    await put(hass, ALARM, "2026-11-26T04:30:00+00:00")
    count = len(calls)
    await tick(hass, freezer, local(2026, 11, 26, 5, 10))
    assert len(calls) == count
    await tick(hass, freezer, local(2026, 11, 26, 5, 15, 30))
    assert calls[-1].data["position"] == 33
    follow(hass, calls, 33)
    await tick(hass, freezer, local(2026, 11, 26, 5, 21))
    assert calls[-1].data["position"] == 67
    follow(hass, calls, 67)
    await tick(hass, freezer, local(2026, 11, 26, 5, 26))
    assert calls[-1].data["position"] == 100
    follow(hass, calls, 100)
    await hass.async_block_till_done()
    assert reason(hass) == "wake"
    # The alarm rang, the phone shows the next one: the cover stays open
    await tick(hass, freezer, local(2026, 11, 26, 5, 31))
    await put(hass, ALARM, "2026-11-27T04:30:00+00:00")
    count = len(calls)
    await tick(hass, freezer, local(2026, 11, 26, 6, 0))
    assert len(calls) == count


async def test_storm_and_hail_warning(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(DWD, "1")
    hass.states.async_set(HAIL, "off")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "storm_entities": [DWD], "hail_entities": [HAIL], "warning_level": 2},
        [cover_subentry(settings={"wind_protection": True, "pos_wind": 40})],
    )
    manager = entry.runtime_data
    assert calls == []
    # Storm warning: wind position before any gust
    await put(hass, DWD, "3")
    assert manager.warnings == {"storm": True, "hail": False}
    assert calls[-1].data["position"] == 40
    follow(hass, calls, 40)
    await hass.async_block_till_done()
    await put(hass, DWD, "0")
    assert calls[-1].data["position"] == 100
    follow(hass, calls, 100)
    await hass.async_block_till_done()
    # Hail warning: closed, back when it ends
    await put(hass, HAIL, "on")
    assert calls[-1].data["position"] == 0
    follow(hass, calls, 0)
    await hass.async_block_till_done()
    assert reason(hass) == "hail"
    controller = next(iter(manager.controllers.values()))
    assert controller.diagnostics()["warnings"]["hail"] is True
    await put(hass, HAIL, "off")
    assert calls[-1].data["position"] == 100
