"""2026.12.2-beta.7: easy and expert view of the settings."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.autoshutterscontrol.config_flow import apply_section, build_schema
from custom_components.autoshutterscontrol.editor import editor_data
from custom_components.autoshutterscontrol.engine.settings import (
    BASIC,
    BY_KEY,
    LEVEL_COVER,
    LEVEL_GLOBAL,
    easy_sections,
    expert_only,
    sections_for,
    view_easy,
)

from .helpers import cover_subentry, nested, schema_keys, set_cover, setup_entry, setup_hass

EASY_PAGES = [
    "schedule",
    "light",
    "sensors",
    "positions",
    "window",
    "shading",
    "privacy",
    "protection",
    "override",
]


def test_easy_view_registry() -> None:
    assert len(BASIC) == 42
    assert BASIC <= set(BY_KEY)
    assert view_easy({}) is True
    assert view_easy({"view_mode": "expert"}) is False
    assert easy_sections(LEVEL_GLOBAL, sections_for(LEVEL_GLOBAL), {}) == EASY_PAGES
    # A value equal to the default on the global level is no own value
    assert expert_only(BY_KEY["drive_time"], LEVEL_GLOBAL, {"drive_time": 60})
    assert not expert_only(BY_KEY["drive_time"], LEVEL_GLOBAL, {"drive_time": 30})
    # An own value on a cover shows the page
    pages = easy_sections(LEVEL_COVER, sections_for(LEVEL_COVER), {"sleep_close": False})
    assert "residents" in pages


def test_easy_form_and_hidden_values_kept() -> None:
    own = {"glare": True, "shading_delay_start": 10}
    keys = schema_keys(build_schema(LEVEL_GLOBAL, "shading", own, None, easy=True))
    assert "shading_mode" in keys and "shading_azimuth_start" in keys
    # Changed value stays visible, a default value and the others not
    assert "glare" in keys
    assert "shading_delay_start" not in keys and "shading_strategy" not in keys
    expert = schema_keys(build_schema(LEVEL_GLOBAL, "shading", own, None))
    assert "shading_strategy" in expert
    result = apply_section(
        LEVEL_GLOBAL, "shading", own, nested({"shading_mode": "always"}), easy=True
    )
    assert result["shading_mode"] == "always"
    assert result["shading_delay_start"] == 10  # not in the form: kept
    assert "glare" not in result  # shown and left empty


async def test_easy_options_menu_and_switch(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.MENU
    menu = result["menu_options"]
    assert [m for m in menu if m in sections_for(LEVEL_GLOBAL)] == EASY_PAGES
    assert "view_expert" in menu and "fhem_import" not in menu
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "view_expert"}
    )
    menu = result["menu_options"]
    assert {"residents", "tilt", "special", "drive", "extra", "fhem_import"} <= set(menu)
    assert "view_easy" in menu
    assert entry.options["settings"]["view_mode"] == "expert"


async def test_easy_cover_menu(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {}, [cover_subentry(settings={"drive_time": 30})])
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover")
    menu = result["menu_options"]
    assert "drive" in menu  # own value
    assert "residents" not in menu and "fhem_import" not in menu
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"next_step_id": "view_expert"}
    )
    assert "residents" in result["menu_options"] and "fhem_import" in result["menu_options"]
    assert entry.options["settings"]["view_mode"] == "expert"


async def test_easy_editor_data(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {})
    data = editor_data(entry)
    assert data["view"] == "easy"
    basic = {f["key"] for f in data["fields"] if f["basic"]}
    assert "pos_open" in basic and "drive_time" not in basic
