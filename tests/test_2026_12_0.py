"""2026.12.0: morning/evening drive "not by ASC" and the preset "only shading"."""

from __future__ import annotations

from datetime import date
from zoneinfo import ZoneInfo

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.autoshutterscontrol.engine.arbiter import TRIGGER_SHADING_END, build_wishes
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.schedule import day_schedule
from custom_components.autoshutterscontrol.engine.settings import SETUP_PRESETS
from custom_components.autoshutterscontrol.engine.sun import Location, SunCalculator

from .helpers import COVER, cover_subentry, mock_cover_services, set_cover, setup_entry, setup_hass

OFF = {"up_mode": "off", "down_mode": "off"}


def _sources(wishes):
    return {w.source for w in wishes}


def test_no_schedule_wish_when_off() -> None:
    cfg = resolve({}, None, OFF)
    # Morning by day: nothing from the schedule
    assert "schedule" not in _sources(build_wishes(cfg, trigger="schedule_up", is_day=True))
    # Evening: nothing either
    assert "schedule" not in _sources(build_wishes(cfg, trigger="schedule_down", is_day=False))
    # The end of the shading by day still brings the cover up
    wishes = build_wishes(cfg, trigger=TRIGGER_SHADING_END, is_day=True)
    assert any(w.source == "schedule" and w.position == cfg["pos_open"] for w in wishes)
    # Shading works as usual
    wishes = build_wishes(cfg, trigger="shading", is_day=True, shaded=True)
    assert "shading" in _sources(wishes)
    # Only the morning off: the evening still closes
    cfg = resolve({}, None, {"up_mode": "off"})
    assert "schedule" in _sources(build_wishes(cfg, trigger="schedule_down", is_day=False))


def test_day_runs_by_the_sun_when_off() -> None:
    tz = ZoneInfo("Europe/Berlin")
    sun = SunCalculator(Location(51.35, 8.57, 450, tz))
    day = date(2026, 6, 21)
    off = day_schedule(resolve({}, None, OFF), day, sun, tz, lambda _d: True)
    astro = day_schedule(resolve({}, None, {}), day, sun, tz, lambda _d: True)
    assert (off.up, off.down) == (astro.up, astro.down)


async def test_summary_shows_no_drive_when_off(hass: HomeAssistant, hass_ws_client) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    mock_cover_services(hass)
    await setup_entry(hass, {}, [cover_subentry(settings=dict(OFF))])
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "autoshutterscontrol/summary"})
    cover = (await client.receive_json())["result"]["covers"][0]
    assert cover["next_up"] is None
    assert cover["next_down"] is None
    state = hass.states.get("sensor.living_room_next_morning_drive")
    assert state is None or state.state == "unknown"


async def test_add_covers_with_preset(hass: HomeAssistant, hass_ws_client) -> None:
    await setup_hass(hass)
    set_cover(hass)
    set_cover(hass, "cover.awning")
    set_cover(hass, "cover.terrace")
    entry = await setup_entry(hass)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "cover"), context={"source": "user"}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {"cover_entity": ["cover.awning"], "setup_preset": "shading_only", "window_direction": 180},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    awning = next(
        s for s in entry.subentries.values() if s.data.get("cover_entity") == "cover.awning"
    )
    settings = awning.data["settings"]
    for key, value in SETUP_PRESETS["shading_only"].items():
        assert settings[key] == value, key
    assert settings["shading_azimuth_start"] == 95
    # The editor page: same preset
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "autoshutterscontrol/editor/data"})
    data = (await client.receive_json())["result"]
    assert data["presets"]["shading_only"]["up_mode"] == "off"
    await client.send_json_auto_id(
        {
            "type": "autoshutterscontrol/editor/add",
            "cover_entities": ["cover.terrace"],
            "preset": "shading_only",
        }
    )
    msg = await client.receive_json()
    assert msg["success"], msg
    terrace = next(
        s for s in entry.subentries.values() if s.data.get("cover_entity") == "cover.terrace"
    )
    assert terrace.data["settings"]["down_mode"] == "off"
