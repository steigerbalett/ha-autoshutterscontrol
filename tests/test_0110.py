"""0.11.0: brightness by season, low sun, look through, export/import, heat build-up,
winter sun, facade groups, covers without a position."""

from __future__ import annotations

from datetime import date

from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.autoshutterscontrol.engine import backup
from custom_components.autoshutterscontrol.engine.arbiter import (
    REASON_SOLAR_GAIN,
    build_wishes,
    shading_wish,
)
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.shading import (
    adaptive_threshold,
    brightness_limits,
    season_factor,
)

from .helpers import (
    COVER,
    COVER2,
    cover_subentry,
    local,
    mock_cover_services,
    profile_subentry,
    set_cover,
    setup_entry,
    setup_hass,
)
from .test_090 import controller, eid, minutes, reason, tick

TIME_MODE = {"up_mode": "time", "down_mode": "time"}
LUX = "sensor.lux"
TEMP = "sensor.outdoor"
ROOM = "sensor.room"
SHADING = {
    **TIME_MODE,
    "shading_mode": "always",
    "brightness_sensor": LUX,
    "outdoor_temperature_sensor": TEMP,
}


@pytest.fixture
async def noon(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    """Wednesday 17 June 2026, 12:00, cover open."""
    await setup_hass(hass)
    freezer.move_to(local(2026, 6, 17, 12, 0))
    set_cover(hass, position=100)
    return mock_cover_services(hass)


# --- 1 + 2: brightness thresholds --------------------------------------------------


def test_season_factor() -> None:
    assert season_factor(date(2026, 6, 21)) == 1
    assert season_factor(date(2026, 12, 21)) < 0.01
    assert 0.45 < season_factor(date(2026, 3, 21)) < 0.55
    assert season_factor(date(2026, 12, 21), southern=True) == 1
    # Just after the winter solstice: close to 0 again
    assert season_factor(date(2026, 12, 31)) < 0.07


def test_adaptive_threshold() -> None:
    assert adaptive_threshold(30000, 50000, 20000, 1.0, 0.5) == 50000
    assert adaptive_threshold(30000, 50000, 20000, 0.0, 0.5) == 30000
    assert adaptive_threshold(30000, 50000, 20000, 1.0, 0.0) == 20000
    assert adaptive_threshold(30000, 50000, 20000, 1.0, None) == 20000
    # A minimum above the maximum of the day: the maximum
    assert adaptive_threshold(10000, 50000, 20000, 0.0, 0.5) == 10000


def test_brightness_limits() -> None:
    cfg = resolve(
        {
            "shading_brightness_summer": 60000,
            "shading_brightness_min": 20000,
            "shading_low_sun_elevation": 15,
            "shading_low_sun_brightness": 4000,
        }
    )
    # Summer noon: the summer threshold, the end keeps the ratio 20000/35000
    start, end = brightness_limits(cfg, 35000, 20000, 60, adaptive=(1.0, 0.5))
    assert start == 60000 and round(end) == round(60000 * 20000 / 35000)
    # Low sun: the lower threshold
    assert brightness_limits(cfg, 35000, 20000, 10) == (4000, 4000 * 20000 / 35000)
    assert brightness_limits(cfg, 35000, 20000, 20) == (35000, 20000)


async def test_adaptive_threshold_in_the_controller(hass: HomeAssistant, noon, freezer) -> None:
    await setup_entry(
        hass,
        {
            **SHADING,
            "shading_brightness_adaptive": True,
            "shading_brightness_start": 30000,
            "shading_brightness_summer": 50000,
        },
    )
    ctrl = controller(hass)
    june = ctrl.brightness_limits(local(2026, 6, 17, 13, 30))
    assert june["shading_brightness_start"] > 48000
    december = ctrl.brightness_limits(local(2026, 12, 17, 12, 20))
    assert 29000 < december["shading_brightness_start"] <= 30500
    evening = ctrl.brightness_limits(local(2026, 6, 17, 21, 0))
    assert evening["shading_brightness_start"] < 26000


async def test_low_sun_starts_shading(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    hass.states.async_set(LUX, "6000")
    hass.states.async_set(TEMP, "25")
    await setup_entry(
        hass,
        {
            **SHADING,
            "shading_azimuth_start": 200,
            "shading_azimuth_end": 320,
            "shading_elevation_min": 3,
            "shading_delay_start": 0,
            "shading_low_sun_elevation": 15,
            "shading_low_sun_brightness": 5000,
            "down_mode": "time",
            "time_down_early_workday": "22:30",
            "time_down_late_workday": "22:30",
        },
    )
    await tick(hass, freezer, local(2026, 6, 17, 17, 0, 1))
    assert calls == []  # sun still high, 6000 lx is below 35000
    await tick(hass, freezer, local(2026, 6, 17, 19, 30, 1))
    assert calls == []  # 17.6°: not low yet
    await tick(hass, freezer, local(2026, 6, 17, 20, 0, 1))
    assert calls[-1].data["position"] == 30
    assert reason(hass) == "shading"


# --- 3: look through ---------------------------------------------------------------


async def test_look_through(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    tilt_calls = async_mock_service(hass, "cover", "set_cover_tilt_position")
    attrs = {"current_position": 100, "current_tilt_position": 100, "supported_features": 255}
    hass.states.async_set(COVER, "open", attrs)
    hass.states.async_set(LUX, "50000")
    hass.states.async_set(TEMP, "25")
    await setup_entry(
        hass,
        {
            **SHADING,
            "shading_delay_start": 0,
            "tilt_shading": 40,
            "tilt_mode": "after",
            "tilt_delay": 0,
            "tilt_look_through": 5,
        },
        [cover_subentry(settings={"cover_type": "blind"})],
    )
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 1))
    assert calls[-1].data["position"] == 30
    hass.states.async_set(
        COVER,
        "open",
        {**attrs, "current_position": 30, "current_tilt_position": 40},
        context=calls[-1].context,
    )
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 5))
    assert tilt_calls[-1].data["tilt_position"] == 40
    hass.states.async_set(LUX, "5000")
    await tick(hass, freezer, local(2026, 6, 17, 13, 10, 1))
    assert hass.states.get(eid(hass, "sensor", "shading_state")).state == "out_reserved"
    count = len(tilt_calls)
    await minutes(hass, freezer, local(2026, 6, 17, 13, 11), 3)
    assert len(tilt_calls) == count
    await minutes(hass, freezer, local(2026, 6, 17, 13, 15), 2)
    # Slats horizontal, the cover stays at the shading position
    assert tilt_calls[-1].data["tilt_position"] == 100
    assert calls[-1].data["position"] == 30
    await tick(hass, freezer, local(2026, 6, 17, 13, 31, 1))
    assert calls[-1].data["position"] == 100


# --- 4: export and import -------------------------------------------------------------


async def test_export_import_all(hass: HomeAssistant, noon) -> None:
    set_cover(hass, COVER2, position=100)
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "pos_shading": 25},
        [
            profile_subentry("Süd", {"pos_sleep": 15}),
            cover_subentry(settings={"pos_closed": 10}, profile="sub_profile"),
        ],
    )
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert {"export", "import"} <= set(result["menu_options"])
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "export"}
    )
    text = result["description_placeholders"]["text"]
    assert text.startswith("```yaml") and "format: autoshutterscontrol/1" in text
    body = text.removeprefix("```yaml\n").removesuffix("\n```")
    data = backup.parse(body)
    assert data.global_settings["pos_shading"] == 25
    assert data.profiles[0].name == "Süd"
    assert data.covers[0].cover == COVER and data.covers[0].profile == "Süd"
    # Changed text back in: one value different, a second cover, one invalid value
    body = body.replace("pos_shading: 25", "pos_shading: 35").replace(
        "pos_closed: 10", "pos_closed: 10\n    pos_sleep: 500"
    )
    body += (
        f"\n- name: Küche\n  cover: {COVER2}\n  profile: Nord\n  settings:\n    pos_open: 90\n"
        "- name: Garage\n  cover: cover.garage\n  settings: {}\n"
    )
    body = body.replace("profiles:\n", "profiles:\n- name: Nord\n  settings:\n    pos_open: 80\n")
    result = await hass.config_entries.options.async_configure(result["flow_id"], {})
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "import"}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"text": "kein export"}
    )
    assert result["errors"] == {"text": "backup_invalid"}
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"text": body})
    assert result["step_id"] == "import_done"
    placeholders = result["description_placeholders"]
    assert placeholders["profiles_new"] == "Nord"
    assert placeholders["covers_new"] == COVER2
    assert placeholders["covers_changed"] == COVER
    assert placeholders["covers_missing"] == "cover.garage"
    assert "pos_sleep = 500" in placeholders["skipped"]
    result = await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["settings"]["pos_shading"] == 35
    subs = {s.title: s for s in entry.subentries.values()}
    nord = subs["Nord"]
    assert nord.data["settings"] == {"pos_open": 80}
    kitchen = next(s for s in entry.subentries.values() if s.data.get("cover_entity") == COVER2)
    assert kitchen.title == "Küche"
    assert kitchen.data["profile"] == nord.subentry_id
    assert kitchen.data["settings"] == {"pos_open": 90}
    assert entry.subentries["sub_cover"].data["settings"] == {"pos_closed": 10}


async def test_export_import_one_cover(hass: HomeAssistant, noon) -> None:
    set_cover(hass, COVER2, position=100)
    entry = await setup_entry(
        hass,
        TIME_MODE,
        [
            cover_subentry(settings={"pos_closed": 10, "pos_sleep": 20}),
            cover_subentry(COVER2, settings={"pos_open": 90}, sub_id="sub_cover2"),
        ],
    )
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover")
    assert {"fhem_import", "export", "import"} <= set(result["menu_options"])
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"next_step_id": "export"}
    )
    body = result["description_placeholders"]["text"].removeprefix("```yaml\n")
    body = body.removesuffix("\n```")
    assert "kind: cover" in body
    # Into the other cover, replacing its own values
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover2")
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"next_step_id": "import"}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"text": body, "replace": True}
    )
    assert result["step_id"] == "import_done"
    assert result["description_placeholders"]["count"] == "2"
    result = await hass.config_entries.subentries.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.MENU
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"next_step_id": "save"}
    )
    await hass.async_block_till_done()
    assert entry.subentries["sub_cover2"].data["settings"] == {"pos_closed": 10, "pos_sleep": 20}
    assert entry.subentries["sub_cover2"].data["cover_entity"] == COVER2


def test_backup_pick() -> None:
    text = backup.dump(
        None,
        [("A", {"pos_open": 90}), ("B", {})],
        [("Küche", {"cover": COVER2, "settings": {"pos_closed": 5}})],
    )
    data = backup.parse(text)
    assert backup.pick(data, "profile", "B").name == "B"
    assert backup.pick(data, "profile", "C") is None
    assert backup.pick(data, "cover", "x", COVER).name == "Küche"  # the only cover
    # Cover-only setting in a profile is not taken over
    data = backup.parse(
        "format: autoshutterscontrol/1\nprofiles:\n- name: A\n  settings:\n    horizon: '1:2'\n"
    )
    assert data.profiles[0].settings == {}
    assert data.skipped == ["A: horizon"]


# --- 5: heat build-up ------------------------------------------------------------------


def test_min_open() -> None:
    cfg = resolve({"pos_shading": 0, "shading_min_open": 10})
    assert shading_wish(cfg, True).position == 10
    assert shading_wish(resolve({"pos_shading": 0}), True).position == 0
    # The schedule still closes completely
    wishes = build_wishes(cfg, trigger="schedule_down", is_day=False)
    assert wishes[0].position == 0


# --- 6: winter sun ------------------------------------------------------------------------


def test_solar_gain_wishes() -> None:
    cfg = resolve({})
    wishes = build_wishes(cfg, trigger="solar_gain", is_day=True, temp_limit="low", solar_gain=True)
    assert wishes[0].reason == REASON_SOLAR_GAIN and wishes[0].position == 100
    # Shading wins, and by night nothing happens
    wishes = build_wishes(cfg, trigger="x", is_day=True, shaded=True, solar_gain=True)
    assert wishes[0].source == "shading"
    assert all(
        w.reason != REASON_SOLAR_GAIN
        for w in build_wishes(cfg, trigger="x", is_day=False, solar_gain=True)
    )


async def test_solar_gain_opens(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    set_cover(hass, position=0)
    hass.states.async_set(LUX, "50000")
    hass.states.async_set(TEMP, "5")
    hass.states.async_set(ROOM, "23")
    await setup_entry(
        hass,
        {
            **TIME_MODE,
            "brightness_sensor": LUX,
            "outdoor_temperature_sensor": TEMP,
            "indoor_temperature_sensor": ROOM,
            "close_below_temp": 8,
            "solar_gain": True,
        },
    )
    await tick(hass, freezer, local(2026, 6, 17, 12, 1, 1))
    assert calls == []  # the room is warm enough
    hass.states.async_set(ROOM, "19")
    await tick(hass, freezer, local(2026, 6, 17, 12, 2, 1))
    assert calls[-1].data["position"] == 100
    assert reason(hass) == "solar_gain"
    set_cover(hass, position=100, context=calls[-1].context)
    # The room is warm: back below the temperature limit (closed)
    hass.states.async_set(ROOM, "23")
    await tick(hass, freezer, local(2026, 6, 17, 12, 3, 1))
    assert calls[-1].data["position"] == 0
    assert reason(hass) == "temp_low"


# --- 7: facade groups ---------------------------------------------------------------------


async def test_facade_group(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    set_cover(hass, COVER2, position=100)
    hass.states.async_set(LUX, "50000")
    hass.states.async_set(TEMP, "25")
    await setup_entry(
        hass,
        {**SHADING, "shading_delay_start": 0},
        [
            cover_subentry(settings={"shading_group": "Süd", "pos_shading": 50}),
            cover_subentry(
                COVER2, settings={"shading_group": "Süd", "pos_shading": 30}, sub_id="sub_cover2"
            ),
        ],
    )
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 1))
    await hass.async_block_till_done()
    last = {c.data[ATTR_ENTITY_ID]: c.data["position"] for c in calls}
    assert last == {COVER: 30, COVER2: 30}


# --- 8: covers without a position ------------------------------------------------------------


async def test_timed_position(hass: HomeAssistant, noon, freezer) -> None:
    closes = async_mock_service(hass, "cover", "close_cover")
    opens = async_mock_service(hass, "cover", "open_cover")
    stops = async_mock_service(hass, "cover", "stop_cover")
    hass.states.async_set(COVER, "open", {"supported_features": 11})
    await setup_entry(hass, {**TIME_MODE, "timed_position": True, "travel_time_down": 20})
    ctrl = controller(hass)
    assert ctrl.current_position() == 100
    ctrl.drive_to(40, respect_rules=False)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(closes) == 1 and stops == []
    await tick(hass, freezer, local(2026, 6, 17, 12, 0, 11))
    assert stops == []
    await tick(hass, freezer, local(2026, 6, 17, 12, 0, 13))
    assert len(stops) == 1 and stops[0].context.id == closes[0].context.id
    assert ctrl.current_position() == 40
    # Up again: 20 % of the drive time (60 s) = 12 s
    ctrl.drive_to(60, respect_rules=False)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(opens) == 1
    await tick(hass, freezer, local(2026, 6, 17, 12, 0, 26))
    assert len(stops) == 2 and ctrl.current_position() == 60
    # Full positions without stop
    ctrl.drive_to(0, respect_rules=False)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(closes) == 2
    await tick(hass, freezer, local(2026, 6, 17, 12, 2, 0))
    assert len(stops) == 2
    hass.states.async_set(COVER, "closed", {"supported_features": 11}, context=closes[-1].context)
    await hass.async_block_till_done()
    assert ctrl.current_position() == 0


async def test_without_timed_position_full_drive(hass: HomeAssistant, noon) -> None:
    closes = async_mock_service(hass, "cover", "close_cover")
    stops = async_mock_service(hass, "cover", "stop_cover")
    hass.states.async_set(COVER, "open", {"supported_features": 11})
    await setup_entry(hass, TIME_MODE)
    controller(hass).drive_to(40, respect_rules=False)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert len(closes) == 1 and stops == []
