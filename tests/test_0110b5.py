"""1.1.0b5: holiday calendar (days with an event drive like the weekend)."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.helpers import entity_registry as er
import pytest

from custom_components.autoshutterscontrol.const import DOMAIN
from custom_components.autoshutterscontrol.engine.calendar import holiday_days

from .helpers import (
    COVER2,
    cover_subentry,
    local,
    mock_cover_services,
    profile_subentry,
    set_cover,
    setup_entry,
    setup_hass,
)

TZ = ZoneInfo("Europe/Berlin")
TIME_MODE = {"up_mode": "time", "down_mode": "time"}
CAL = "calendar.school"
WORKDAY_UP = "2026-11-25T04:00:00+00:00"  # 05:00 local
FREE_UP = "2026-11-25T07:00:00+00:00"  # 08:00 local


def test_holiday_days_all_day_and_multi_day() -> None:
    events = [
        {"start": "2026-12-21", "end": "2026-12-24", "summary": "Weihnachtsferien"},
        {"start": "2026-11-25", "end": "2026-11-26", "summary": "Buß- und Bettag"},
    ]
    assert holiday_days(events, "", TZ) == {
        date(2026, 12, 21),
        date(2026, 12, 22),
        date(2026, 12, 23),
        date(2026, 11, 25),
    }
    assert holiday_days(events, "FERIEN", TZ) == {
        date(2026, 12, 21),
        date(2026, 12, 22),
        date(2026, 12, 23),
    }


def test_holiday_days_timed_events() -> None:
    events = [
        # Short appointment: no holiday
        {"start": "2026-11-25T08:00:00+01:00", "end": "2026-11-25T12:00:00+01:00", "summary": "x"},
        # Whole day as times, ends at midnight: only the 26th
        {"start": "2026-11-26T00:00:00+01:00", "end": "2026-11-27T00:00:00+01:00", "summary": "x"},
        # Several days, ends in the afternoon: that day counts too
        {
            "start": datetime(2026, 11, 28, 0, 0, tzinfo=TZ),
            "end": datetime(2026, 11, 29, 15, 0, tzinfo=TZ),
            "summary": "x",
        },
        {"start": "broken", "end": "2026-11-30", "summary": "x"},
    ]
    assert holiday_days(events, "", TZ) == {
        date(2026, 11, 26),
        date(2026, 11, 28),
        date(2026, 11, 29),
    }


@pytest.fixture
async def night(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    """Wednesday 2026-11-25 04:00 local; the calendar has the day as holiday."""
    await setup_hass(hass)
    freezer.move_to(local(2026, 11, 25, 3, 30))
    set_cover(hass)
    set_cover(hass, COVER2)
    calls: list[ServiceCall] = []

    async def get_events(call: ServiceCall):
        calls.append(call)
        return {
            CAL: {"events": [{"start": "2026-11-25", "end": "2026-11-26", "summary": "Ferien"}]}
        }

    hass.services.async_register(
        "calendar", "get_events", get_events, supports_response=SupportsResponse.ONLY
    )
    hass.states.async_set(CAL, "off")
    mock_cover_services(hass)
    return calls


def next_up(hass: HomeAssistant, sub: str = "sub_cover") -> str:
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{sub}_next_up")
    assert entity_id
    return hass.states.get(entity_id).state


async def test_global_holiday_calendar(hass: HomeAssistant, night) -> None:
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "holiday_calendar": [CAL]},
        [cover_subentry(), cover_subentry(COVER2, sub_id="sub_cover2")],
    )
    await hass.async_block_till_done()
    assert next_up(hass) == FREE_UP
    assert next_up(hass, "sub_cover2") == FREE_UP
    # The calendar is read once for both covers
    assert len(night) == 1
    assert night[0].data["start_date_time"].startswith("2026-11-24T00:00:00")
    summary = entry.runtime_data.controllers["sub_cover"].summary()
    assert summary["holiday_day"] is True


async def test_holiday_calendar_per_cover(hass: HomeAssistant, night) -> None:
    await setup_entry(
        hass,
        TIME_MODE,
        [
            cover_subentry(settings={"holiday_calendar": [CAL]}),
            cover_subentry(COVER2, sub_id="sub_cover2"),
        ],
    )
    await hass.async_block_till_done()
    assert next_up(hass) == FREE_UP
    assert next_up(hass, "sub_cover2") == WORKDAY_UP


async def test_holiday_calendar_per_profile(hass: HomeAssistant, night) -> None:
    await setup_entry(
        hass,
        TIME_MODE,
        [
            profile_subentry("Kinderzimmer", {"holiday_calendar": [CAL]}),
            cover_subentry(profile="sub_profile"),
            cover_subentry(COVER2, sub_id="sub_cover2"),
        ],
    )
    await hass.async_block_till_done()
    assert next_up(hass) == FREE_UP
    assert next_up(hass, "sub_cover2") == WORKDAY_UP


async def test_holiday_title_filter(hass: HomeAssistant, night) -> None:
    await setup_entry(hass, {**TIME_MODE, "holiday_calendar": [CAL], "holiday_title": "Urlaub"})
    await hass.async_block_till_done()
    assert next_up(hass) == WORKDAY_UP


async def test_holiday_beats_workday_sensor(hass: HomeAssistant, night) -> None:
    hass.states.async_set("binary_sensor.workday", "on")
    await setup_entry(
        hass,
        {**TIME_MODE, "holiday_calendar": [CAL], "workday_sensor": "binary_sensor.workday"},
    )
    await hass.async_block_till_done()
    assert next_up(hass) == FREE_UP


async def test_holiday_calendar_unavailable(hass: HomeAssistant, night) -> None:
    await setup_entry(hass, {**TIME_MODE, "holiday_calendar": ["calendar.missing"]})
    await hass.async_block_till_done()
    assert next_up(hass) == WORKDAY_UP


async def test_holiday_calendar_change_reads_again(
    hass: HomeAssistant, night, freezer: FrozenDateTimeFactory
) -> None:
    await setup_entry(hass, {**TIME_MODE, "holiday_calendar": [CAL]})
    await hass.async_block_till_done()
    assert len(night) == 1
    hass.states.async_set(CAL, "on")
    await hass.async_block_till_done()
    assert len(night) == 2
    # Within the cache time no new read on a recalculation
    controller = hass.config_entries.async_entries(DOMAIN)[0].runtime_data.controllers["sub_cover"]
    controller.recalculate()
    await hass.async_block_till_done()
    assert len(night) == 2
    freezer.tick(timedelta(minutes=20))
    controller.recalculate()
    await hass.async_block_till_done()
    assert len(night) == 3
