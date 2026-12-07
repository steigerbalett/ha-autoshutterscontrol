"""1.1.1-beta.11: fields of a settings page in collapsed groups."""

from __future__ import annotations

import json
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType, section
import voluptuous as vol

from custom_components.autoshutterscontrol.config_flow import apply_section, build_schema
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.settings import (
    BY_KEY,
    GROUP_EXPERT,
    GROUP_NAMES,
    GROUPS,
    LEVEL_COVER,
    LEVEL_GLOBAL,
    LEVEL_PROFILE,
    grouped,
    sections_for,
    settings_for,
)

from .helpers import cover_subentry, nested, schema_keys, set_cover, setup_entry, setup_hass

TRANSLATIONS = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "autoshutterscontrol"
    / "translations"
)


def test_groups_are_valid() -> None:
    assert not GROUP_NAMES & set(BY_KEY)
    seen: set[str] = set()
    for sec, groups in GROUPS.items():
        if GROUP_EXPERT in groups:
            assert list(groups)[-1] == GROUP_EXPERT
        for keys in groups.values():
            for key in keys:
                assert BY_KEY[key].section == sec
                assert key not in seen
                seen.add(key)
    # Every field of every page is shown exactly once, basics first
    for level in (LEVEL_GLOBAL, LEVEL_PROFILE, LEVEL_COVER):
        for sec in sections_for(level):
            parts = grouped(level, sec)
            assert parts[0][0] is None
            keys = [s.key for _group, members in parts for s in members]
            assert sorted(keys) == sorted(s.key for s in settings_for(level, sec))


def test_shading_page_is_short() -> None:
    schema = build_schema(LEVEL_GLOBAL, "shading", {}, resolve({}))
    top = [k for k, v in schema.schema.items() if not isinstance(v, section)]
    groups = {str(k): v for k, v in schema.schema.items() if isinstance(v, section)}
    assert len(top) <= 8
    assert list(groups)[-1] == GROUP_EXPERT
    assert all(g.options["collapsed"] for g in groups.values())
    # No default on a group: with one the frontend skips the stored values inside
    # and sends an empty group, which would clear them
    for key, value in schema.schema.items():
        if isinstance(value, section):
            assert key.default is vol.UNDEFINED
    assert "shading_min_open" in {str(k) for k in groups[GROUP_EXPERT].schema.schema}


def test_group_with_own_value_is_open() -> None:
    own = {"glare": "on"}
    schema = build_schema(LEVEL_COVER, "shading", own, resolve({}, None, own))
    groups = {str(k): v for k, v in schema.schema.items() if isinstance(v, section)}
    assert groups["anti_glare"].options["collapsed"] is False
    assert groups["sun"].options["collapsed"] is True


def test_apply_nested_and_flat_input() -> None:
    values = resolve({})
    flat = apply_section(LEVEL_GLOBAL, "drive", {}, {"command_gap": 3, "delay_fixed": 5}, values)
    deep = apply_section(
        LEVEL_GLOBAL, "drive", {}, nested({"command_gap": 3, "delay_fixed": 5}), values
    )
    assert flat == deep
    assert deep["command_gap"] == 3


def test_translations_have_group_texts() -> None:
    for path in TRANSLATIONS.glob("*.json"):
        data = json.loads(path.read_text(encoding="utf-8"))
        for sec, groups in GROUPS.items():
            step = data["options"]["step"][sec]
            for group in groups:
                assert step["sections"][group]["name"], (path.name, sec, group)
            for setting in settings_for(LEVEL_COVER, sec):
                group = next((g for g, keys in groups.items() if setting.key in keys), None)
                cover = data["config_subentries"]["cover"]["step"][sec]
                where = cover["sections"][group] if group else cover
                assert setting.key in where["data"], (path.name, setting.key)


async def test_expert_value_saved_from_group(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {}, [cover_subentry()])
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover")
    flow_id = result["flow_id"]
    result = await hass.config_entries.subentries.async_configure(
        flow_id, {"next_step_id": "drive"}
    )
    assert "drive_min_interval" in schema_keys(result["data_schema"])
    result = await hass.config_entries.subentries.async_configure(
        flow_id, nested({"drive_min_interval": 4, "quiet_window": "inherit"})
    )
    assert result["type"] is FlowResultType.MENU
    assert entry.subentries["sub_cover"].data["settings"]["drive_min_interval"] == 4


async def test_quick_start_window_and_direction(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    set_cover(hass, "cover.kitchen")
    set_cover(hass, "cover.bath")
    set_cover(hass, "cover.office")
    entry = await setup_entry(hass)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "cover"), context={"source": "user"}
    )
    # A window contact fits only one cover
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "cover_entity": ["cover.kitchen", "cover.bath"],
            "window_open_sensor": ["binary_sensor.window"],
        },
    )
    assert result["errors"] == {"window_open_sensor": "window_one_cover"}
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {"cover_entity": ["cover.kitchen", "cover.bath"], "window_direction": 180},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    covers = {
        s.data["cover_entity"]: s.data["settings"]
        for s in entry.subentries.values()
        if s.subentry_type == "cover"
    }
    sun = {"shading_azimuth_start": 95, "shading_azimuth_end": 265}
    assert covers["cover.kitchen"] == sun
    assert covers["cover.bath"] == sun
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "cover"), context={"source": "user"}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {"cover_entity": ["cover.office"], "window_open_sensor": ["binary_sensor.window"]},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    living = next(
        s for s in entry.subentries.values() if s.data.get("cover_entity") == "cover.office"
    )
    assert living.data["settings"] == {"window_open_sensor": ["binary_sensor.window"]}
