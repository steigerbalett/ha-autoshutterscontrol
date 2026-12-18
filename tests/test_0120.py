"""0.12.0: all cover settings as entities, grouped in one sub-device per page."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from custom_components.autoshutterscontrol.const import DOMAIN

from .helpers import cover_subentry, set_cover, setup_entry, setup_hass
from .test_init import eid


async def test_sub_devices_per_page(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=0)
    entry = await setup_entry(
        hass, {"setting_entities": True}, [cover_subentry(settings={"shading_azimuth_start": 120})]
    )
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    main = dev_reg.async_get_device_by_identifier((DOMAIN, "sub_cover"), entry.entry_id)
    shading = dev_reg.async_get_device_by_identifier((DOMAIN, "sub_cover_shading"), entry.entry_id)
    assert main is not None and shading is not None
    assert shading.via_device_id == main.id
    assert shading.name == "living_room · Shading"
    # Every setting is on the device of its page (1.1.0b4)
    assert ent_reg.async_get(eid(hass, "number", "shading_azimuth_start")).device_id == shading.id
    assert ent_reg.async_get(eid(hass, "number", "shading_azimuth_end")).device_id == shading.id
    light = dev_reg.async_get_device_by_identifier((DOMAIN, "sub_cover_light"), entry.entry_id)
    assert ent_reg.async_get(eid(hass, "number", "brightness_up")).device_id == light.id
    assert ent_reg.async_get(eid(hass, "switch", "party")).device_id != main.id
    slots = ent_reg.async_get(eid(hass, "text", "shading_time_slots"))
    assert slots.device_id == shading.id
    assert float(hass.states.get(eid(hass, "number", "shading_azimuth_start")).state) == 120
    assert shading.config_entry_id == entry.entry_id


async def test_write_text_switch_number(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=0)
    entry = await setup_entry(hass, {"setting_entities": True})
    text = eid(hass, "text", "shading_time_slots")
    await hass.services.async_call(
        "text", "set_value", {"entity_id": text, "value": "09:00-13:00"}, blocking=True
    )
    await hass.async_block_till_done()
    sub = entry.subentries["sub_cover"]
    assert sub.data["settings"]["shading_time_slots"] == "09:00-13:00"
    assert hass.states.get(text).state == "09:00-13:00"
    assert hass.states.get(text).attributes["source"] == "cover"
    # Empty: inherit again
    await hass.services.async_call(
        "text", "set_value", {"entity_id": text, "value": ""}, blocking=True
    )
    await hass.async_block_till_done()
    assert "shading_time_slots" not in entry.subentries["sub_cover"].data["settings"]

    party = eid(hass, "switch", "party")
    before = hass.states.get(party).state
    service = "turn_off" if before == "on" else "turn_on"
    await hass.services.async_call("switch", service, {"entity_id": party}, blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get(party).state != before
    assert "party" in entry.subentries["sub_cover"].data["settings"]

    light = eid(hass, "number", "brightness_up")
    await hass.services.async_call(
        "number", "set_value", {"entity_id": light, "value": 750}, blocking=True
    )
    await hass.async_block_till_done()
    assert entry.subentries["sub_cover"].data["settings"]["brightness_up"] == 750
    assert float(hass.states.get(light).state) == 750


async def test_reset_section(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=0)
    entry = await setup_entry(
        hass,
        {"setting_entities": True},
        [cover_subentry(settings={"shading_time_slots": "09:00-12:00", "brightness_up": 500})],
    )
    reset = er.async_get(hass).async_get_entity_id("button", DOMAIN, "sub_cover_reset_shading")
    assert reset
    await hass.services.async_call("button", "press", {"entity_id": reset}, blocking=True)
    await hass.async_block_till_done()
    # Only the values of this page; the light page keeps its value
    assert entry.subentries["sub_cover"].data["settings"] == {"brightness_up": 500}
