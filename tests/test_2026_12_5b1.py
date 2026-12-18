"""2026.12.5b1: the setting entities of the covers can be switched off."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .helpers import cover_subentry, mock_cover_services, set_cover, setup_entry, setup_hass


def _count(hass: HomeAssistant, entry_id: str) -> tuple[int, int]:
    ents = er.async_entries_for_config_entry(er.async_get(hass), entry_id)
    devs = dr.async_entries_for_config_entry(dr.async_get(hass), entry_id)
    return len(ents), len(devs)


async def test_setting_entities_off_and_on(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=100)
    mock_cover_services(hass)
    entry = await setup_entry(hass, {"setting_entities": True}, [cover_subentry()])
    entities_on, devices_on = _count(hass, entry.entry_id)
    assert entities_on > 200

    hass.config_entries.async_update_entry(entry, options={"settings": {"setting_entities": False}})
    await hass.async_block_till_done()
    entities_off, devices_off = _count(hass, entry.entry_id)
    # Only the status entities, buttons and the cover group stay; no device per page
    assert entities_off < 100 < entities_on
    assert devices_off <= 2 < devices_on
    ent_reg = er.async_get(hass)
    assert not [
        e
        for e in er.async_entries_for_config_entry(ent_reg, entry.entry_id)
        if e.domain in ("number", "time", "text")
    ]
    controller = next(iter(entry.runtime_data.controllers.values()))
    assert controller.cfg["pos_open"] is not None

    hass.config_entries.async_update_entry(entry, options={"settings": {"setting_entities": True}})
    await hass.async_block_till_done()
    assert _count(hass, entry.entry_id) == (entities_on, devices_on)


async def test_setting_entities_in_the_overview_form(hass: HomeAssistant) -> None:
    """The option is on the page Overview of the settings dialog."""
    await setup_hass(hass)
    set_cover(hass, position=100)
    mock_cover_services(hass)
    entry = await setup_entry(hass, {}, [cover_subentry()])
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "summary"}
    )
    assert "setting_entities" in {str(k) for k in result["data_schema"].schema}
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"panel": False, "debug_log": False, "setting_entities": True}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "save"}
    )
    await hass.async_block_till_done()
    assert entry.options["settings"]["setting_entities"] is True
    assert _count(hass, entry.entry_id)[1] > 2


async def test_setting_entities_off_by_default(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=100)
    mock_cover_services(hass)
    entry = await setup_entry(hass, {}, [cover_subentry()])
    entities, devices = _count(hass, entry.entry_id)
    assert entities < 100
    assert devices <= 2
