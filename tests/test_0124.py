"""0.12.4: diagnosis entities off by default, FHEM display of one brightness sensor."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.autoshutterscontrol.config_flow import _display
from custom_components.autoshutterscontrol.const import DOMAIN
from custom_components.autoshutterscontrol.engine import fhem
from custom_components.autoshutterscontrol.engine.settings import BY_KEY, LEVEL_GLOBAL

from .helpers import set_cover, setup_entry, setup_hass


def test_fhem_one_brightness_sensor() -> None:
    values, _unmapped = fhem.resolve(
        {"brightness_sensor": fhem.Ref("Lux_S")}, {"Lux_S": "sensor.lux_s"}, LEVEL_GLOBAL
    )
    assert values["brightness_sensor"] == ["sensor.lux_s"]
    assert _display(BY_KEY["brightness_sensor"], ["sensor.lux_s"]) == "sensor.lux_s"
    assert _display(BY_KEY["brightness_sensor"], "sensor.lux_s") == "sensor.lux_s"


async def test_debug_default_off(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=0)
    entry = await setup_entry(hass)
    ent_reg = er.async_get(hass)
    target = ent_reg.async_get_entity_id("sensor", DOMAIN, "sub_cover_target")
    assert ent_reg.async_get(target).disabled_by is er.RegistryEntryDisabler.INTEGRATION
    assert hass.states.get(target) is None
    sun = ent_reg.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_sun_azimuth")
    assert ent_reg.async_get(sun).disabled_by is not None
    last = ent_reg.async_get_entity_id("sensor", DOMAIN, "sub_cover_last_reason")
    assert ent_reg.async_get(last).disabled_by is None


async def test_debug_existing_switched_off_once(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=0)
    ent_reg = er.async_get(hass)
    entry = await setup_entry(hass)
    target = ent_reg.async_get_entity_id("sensor", DOMAIN, "sub_cover_target")
    assert hass.states.get(target) is not None  # all enabled in this test
    # An installation of an older version: the flag is not stored yet
    manager = entry.runtime_data
    manager.data["global"].pop("debug_entities_off")
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert ent_reg.async_get(target).disabled_by is er.RegistryEntryDisabler.INTEGRATION
    # Turned on again by the user: stays on
    ent_reg.async_update_entity(target, disabled_by=None)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert ent_reg.async_get(target).disabled_by is None


def test_fhem_window_contact_by_entity() -> None:
    imp = fhem.convert("defmod R dummy\nattr R ASC 1\nattr R ASC_WindowRec F1,F2\n")
    values, _unmapped = fhem.resolve(
        imp.shutters["R"], {"F1": "binary_sensor.f1", "F2": "sensor.f2"}, "cover"
    )
    # Two states: a contact "open"; a sensor with texts: three states
    assert values["window_open_sensor"] == ["binary_sensor.f1"]
    assert values["window_state_sensor"] == ["sensor.f2"]
