"""2026.12.3: protection page order, new names, debug log."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.autoshutterscontrol.config_flow import build_schema
from custom_components.autoshutterscontrol.debuglog import PACKAGE, DebugLog
from custom_components.autoshutterscontrol.diagnostics import async_get_config_entry_diagnostics
from custom_components.autoshutterscontrol.engine.protection import PROTECTIONS
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.settings import (
    BY_KEY,
    GROUP_NAMES,
    LEVEL_COVER,
    LEVEL_GLOBAL,
    PRERELEASE,
    grouped,
)

from .helpers import cover_subentry, local, setup_entry
from .test_stage4 import RAIN, TIME_MODE, WINDOW, follow, noon, put, reason, tick  # noqa: F401

COMPONENT = Path(__file__).parent.parent / "custom_components" / "autoshutterscontrol"


def _top_keys(level: str) -> list[str]:
    schema = build_schema(level, "protection", {}, resolve({}), groups=True)
    return [str(k) for k in schema.schema]


def test_protection_order() -> None:
    """Rain at the open window first, then wind, frost and waterdrops."""
    assert PROTECTIONS == ("rain_window", "wind", "frost", "rain")
    assert "water" not in GROUP_NAMES
    for level in (LEVEL_GLOBAL, LEVEL_COVER):
        basics = [s.key for s in grouped(level, "protection")[0][1]]
        assert basics.index("rain_window") == 0
        assert (
            basics.index("rain_window_return")
            < basics.index("wind_protection")
            < basics.index("frost_mode")
            < basics.index("rain_protection")
        )
    keys = _top_keys(LEVEL_GLOBAL)
    assert keys[0] == "rain_window"
    assert keys.index("wind_protection") < keys.index("frost_mode") < keys.index("rain_protection")


def test_new_names() -> None:
    """Water protection is called rain protection, rain protection waterdrop protection."""
    texts = {
        lang: json.loads((COMPONENT / "translations" / f"{lang}.json").read_text("utf-8"))
        for lang in ("en", "de")
    }
    en = texts["en"]["options"]["step"]["protection"]["data"]
    de = texts["de"]["options"]["step"]["protection"]["data"]
    assert en["rain_window"] == "Rain protection at the open window"
    assert en["rain_protection"] == "Waterdrop protection"
    assert de["rain_window"] == "Regenschutz bei offenem Fenster"
    assert de["rain_protection"] == "Wassertropfenschutz"
    for lang, words in (("en", ("water protection",)), ("de", ("Wasserschutz",))):
        raw = (COMPONENT / "translations" / f"{lang}.json").read_text("utf-8")
        for word in words:
            assert word.lower() not in raw.lower(), (lang, word)


def test_debug_log_buffer() -> None:
    log = DebugLog()
    log.log("cover.x", "ignored")
    assert log.as_list() == []
    logger = logging.getLogger(PACKAGE)
    before = logger.level
    log.set_enabled(True)
    assert logger.isEnabledFor(logging.DEBUG)
    log.log("cover.x", "decision", position=10, value=1.23456)
    lines = log.as_list()
    assert lines[0]["event"] == "debug_log_on"
    assert lines[1]["who"] == "cover.x"
    assert lines[1]["position"] == 10
    assert lines[1]["value"] == 1.235
    log.set_enabled(False)
    assert logger.level == before
    log.log("cover.x", "ignored")
    assert log.as_list()[-1]["event"] == "debug_log_off"
    assert BY_KEY["debug_log"].default is PRERELEASE


def test_debug_log_default_by_version() -> None:
    """On by default in betas, off in releases (by the version in the manifest)."""
    manifest = json.loads((COMPONENT / "manifest.json").read_text("utf-8"))
    assert PRERELEASE is ("-" in manifest["version"])


async def _setup(hass: HomeAssistant, debug: bool):
    return await setup_entry(
        hass,
        {
            **TIME_MODE,
            "rain_sensor": RAIN,
            "pos_rain_window": 10,
            "debug_log": debug,
        },
        [cover_subentry(settings={"window_open_sensor": WINDOW, "ventilate_enabled": False})],
    )


async def test_debug_log_off_records_nothing(hass: HomeAssistant, noon) -> None:  # noqa: F811
    entry = await _setup(hass, debug=False)
    await put(hass, WINDOW, "on")
    await put(hass, RAIN, "on")
    assert reason(hass) == "rain_window"
    diag = await async_get_config_entry_diagnostics(hass, entry)
    assert diag["debug_log"] == {"enabled": False, "lines": []}


async def test_debug_log_rain_after_the_end_wait(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    """The case of the report: the rain ended (after the wait), the window was
    opened, the next rain counts as a new start and drives. The debug log shows why."""
    calls = noon
    entry = await _setup(hass, debug=True)
    await put(hass, RAIN, "on")
    await put(hass, RAIN, "off")
    # 15 minutes without rain: the rain is over for ASC
    await tick(hass, freezer, local(2026, 11, 25, 12, 16))
    await put(hass, WINDOW, "on")
    assert calls == []
    await put(hass, RAIN, "on")
    assert calls[-1].data["position"] == 10
    follow(hass, calls, 10)
    lines = (await async_get_config_entry_diagnostics(hass, entry))["debug_log"]["lines"]
    events = [(line["who"], line["event"]) for line in lines]
    cover = "cover.living_room"
    assert ("asc", "debug_log_on") in events
    assert (cover, "start") in events
    assert (cover, "window_changed") in events
    rain_window = [
        line for line in lines if line["who"] == cover and line["event"] == "protection_rain_window"
    ]
    # on, end wait running, off after the wait, on again (armed: window open)
    assert [line["active"] for line in rain_window] == [True, True, False, True]
    assert rain_window[-1]["armed"] is True
    assert rain_window[-1]["window"] == "open"
    drive = [line for line in lines if line["event"] == "drive"]
    assert drive[-1]["position"] == 10
    assert drive[-1]["reason"] == "rain_window"


async def test_window_opened_during_the_end_wait(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    """Opened while the wait after the rain still runs: the rain goes on, no drive."""
    calls = noon
    await _setup(hass, debug=False)
    await put(hass, RAIN, "on")
    await put(hass, RAIN, "off")
    await tick(hass, freezer, local(2026, 11, 25, 12, 10))
    await put(hass, WINDOW, "on")
    await put(hass, RAIN, "on")
    assert calls == []


async def test_summary_switches_debug_log(hass: HomeAssistant, noon) -> None:  # noqa: F811
    entry = await _setup(hass, debug=False)
    manager = entry.runtime_data
    assert not manager.debug.enabled
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "summary"}
    )
    assert "debug_log" in {str(k) for k in result["data_schema"].schema}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"panel": False, "debug_log": True}
    )
    assert result["type"] is FlowResultType.MENU
    await hass.async_block_till_done()
    assert entry.options["settings"].get("debug_log", PRERELEASE) is True
    assert entry.runtime_data.debug.enabled
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "summary"}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"panel": False, "debug_log": False}
    )
    await hass.async_block_till_done()
    # Off differs from the default in betas: stored as off
    assert entry.options["settings"].get("debug_log", False) is False
    assert not entry.runtime_data.debug.enabled


async def test_options_keep_values_saved_meanwhile(hass: HomeAssistant, noon) -> None:  # noqa: F811
    """A value saved elsewhere while the dialog is open is not overwritten."""
    entry = await _setup(hass, debug=False)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    flow = result["flow_id"]
    result = await hass.config_entries.options.async_configure(flow, {"next_step_id": "summary"})
    # Meanwhile: the view is switched in a cover dialog, a value set on the overview page
    hass.config_entries.async_update_entry(
        entry,
        options={
            **entry.options,
            "settings": {**entry.options["settings"], "view_mode": "expert", "pos_open": 90},
        },
    )
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_configure(
        flow, {"panel": True, "debug_log": False}
    )
    assert result["type"] is FlowResultType.MENU
    settings = entry.options["settings"]
    assert settings["panel"] is True
    assert settings["view_mode"] == "expert"
    assert settings["pos_open"] == 90
    result = await hass.config_entries.options.async_configure(flow, {"next_step_id": "save"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["settings"]["pos_open"] == 90


# --- easy view simpler (2026.12.3-beta.2) -----------------------------------


def _easy_keys(section: str, own: dict, others: list | None) -> set[str]:
    from .helpers import schema_keys

    return schema_keys(
        build_schema(LEVEL_GLOBAL, section, own, resolve(own), easy=True, others=others)
    )


def test_easy_free_day_times_only_when_changed() -> None:
    keys = _easy_keys("schedule", {}, [])
    assert "time_up_early_workday" in keys and "time_down_late_workday" in keys
    assert "time_up_early_free" not in keys and "time_down_late_free" not in keys
    keys = _easy_keys("schedule", {"time_up_early_free": "08:30:00"}, [])
    assert "time_up_early_free" in keys


def test_easy_details_hidden_while_no_cover_uses_them() -> None:
    off = [resolve({})]
    keys = _easy_keys("protection", {}, off)
    assert "wind_threshold" not in keys and "frost_temp" not in keys
    assert "wind_protection" in keys
    assert "wind_sensor" not in _easy_keys("sensors", {}, off)
    # A cover with wind protection: the global threshold and sensor are needed
    on = [resolve({}, None, {"wind_protection": True})]
    assert "wind_threshold" in _easy_keys("protection", {}, on)
    assert "wind_sensor" in _easy_keys("sensors", {}, on)
    # Expert view (others None): shown as before
    keys = {str(k) for k in build_schema(LEVEL_GLOBAL, "sensors", {}, resolve({})).schema}
    assert "wind_sensor" in keys


async def test_easy_menu_without_tools(hass: HomeAssistant, noon) -> None:  # noqa: F811
    entry = await _setup(hass, debug=False)
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert not {"export", "import", "reset"} & set(result["menu_options"])
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "view_expert"}
    )
    assert {"export", "import", "reset"} <= set(result["menu_options"])


async def test_easy_hidden_details_keep_their_value(hass: HomeAssistant, noon) -> None:  # noqa: F811
    entry = await _setup(hass, debug=False)
    hass.config_entries.async_update_entry(
        entry, options={"settings": {**entry.options["settings"], "frost_temp": 3.0}}
    )
    await hass.async_block_till_done()
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "protection"}
    )
    keys = {str(k) for k in result["data_schema"].schema}
    # frost_temp has an own value: shown; wind threshold not (no wind protection anywhere)
    assert "frost_temp" in keys and "wind_threshold" not in keys
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"rain_window": True, "frost_mode": "off", "frost_temp": 3.0}
    )
    assert entry.options["settings"]["frost_temp"] == 3.0
