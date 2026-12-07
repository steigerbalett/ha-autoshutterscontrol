"""1.1.1-beta.10: every page of the settings dialogs is saved with Submit."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from .helpers import cover_subentry, nested, profile_subentry, set_cover, setup_entry, setup_hass


async def test_options_page_saved_without_done(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {"pos_open": 90})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    flow_id = result["flow_id"]
    result = await hass.config_entries.options.async_configure(
        flow_id, {"next_step_id": "schedule"}
    )
    user_input = {
        str(k): k.description["suggested_value"]
        for k in result["data_schema"].schema
        if k.description
    }
    user_input["up_mode"] = "time"
    result = await hass.config_entries.options.async_configure(flow_id, user_input)
    assert result["type"] is FlowResultType.MENU
    # stored before "Done"
    assert entry.options["settings"]["up_mode"] == "time"
    assert entry.options["settings"]["pos_open"] == 90
    result = await hass.config_entries.options.async_configure(flow_id, {"next_step_id": "reset"})
    result = await hass.config_entries.options.async_configure(flow_id, {"keys": ["pos_open"]})
    assert "pos_open" not in entry.options["settings"]
    # closing with the X loses nothing
    hass.config_entries.options.async_abort(flow_id)
    await hass.async_block_till_done()
    assert entry.options["settings"]["up_mode"] == "time"
    assert entry.runtime_data.controllers["sub_cover"].cfg["up_mode"] == "time"


async def test_options_done_without_changes(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {"pos_open": 90})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "save"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["settings"] == {"pos_open": 90}


async def test_reconfigure_cover_page_saved(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(
        hass,
        {"pos_open": 90},
        [profile_subentry("South", {"pos_open": 80}), cover_subentry(settings={"tolerance": 5})],
    )
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover")
    flow_id = result["flow_id"]
    result = await hass.config_entries.subentries.async_configure(
        flow_id, {"next_step_id": "positions"}
    )
    result = await hass.config_entries.subentries.async_configure(
        flow_id, nested({"pos_open": 75, "tolerance": 5})
    )
    assert result["type"] is FlowResultType.MENU
    assert entry.subentries["sub_cover"].data["settings"]["pos_open"] == 75
    result = await hass.config_entries.subentries.async_configure(flow_id, {"next_step_id": "base"})
    result = await hass.config_entries.subentries.async_configure(
        flow_id, {"name": "Living", "profile": "sub_profile"}
    )
    assert entry.subentries["sub_cover"].title == "Living"
    assert entry.subentries["sub_cover"].data["profile"] == "sub_profile"
    hass.config_entries.subentries.async_abort(flow_id)
    await hass.async_block_till_done()
    cfg = entry.runtime_data.controllers["sub_cover"].cfg
    assert cfg["pos_open"] == 75


async def test_reconfigure_done_still_aborts(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {}, [cover_subentry(settings={"tolerance": 5})])
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover")
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"next_step_id": "save"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.subentries["sub_cover"].data["settings"] == {"tolerance": 5}


async def test_new_profile_only_with_done(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass)
    entry = await setup_entry(hass, {})
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "profile"), context={"source": SOURCE_USER}
    )
    flow_id = result["flow_id"]
    result = await hass.config_entries.subentries.async_configure(flow_id, {"name": "Bedrooms"})
    result = await hass.config_entries.subentries.async_configure(
        flow_id, {"next_step_id": "schedule"}
    )
    result = await hass.config_entries.subentries.async_configure(
        flow_id, {"up_mode": "time", "time_up_early_workday": "07:15:00"}
    )
    assert not [s for s in entry.subentries.values() if s.subentry_type == "profile"]
    result = await hass.config_entries.subentries.async_configure(flow_id, {"next_step_id": "save"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    profiles = [s for s in entry.subentries.values() if s.subentry_type == "profile"]
    assert profiles[0].data["settings"]["up_mode"] == "time"


def test_menu_texts() -> None:
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent / "custom_components" / "autoshutterscontrol"
    for lang, label in (("en", "✔ Done"), ("de", "✔ Fertig")):
        text = (root / "translations" / f"{lang}.json").read_text(encoding="utf-8")
        data = json.loads(text)
        assert data["options"]["step"]["init"]["menu_options"]["save"] == label
        assert "Save and close" not in text and "Speichern und schließen" not in text
