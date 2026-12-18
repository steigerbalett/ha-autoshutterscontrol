"""0.12.1: cover types, slats only for blinds, fields only when needed, FHEM choice."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from custom_components.autoshutterscontrol.config_flow import build_schema
from custom_components.autoshutterscontrol.const import DOMAIN
from custom_components.autoshutterscontrol.engine import fhem
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.settings import LEVEL_COVER, LEVEL_GLOBAL

from .helpers import (
    cover_subentry,
    mock_cover_services,
    schema_keys,
    set_cover,
    setup_entry,
    setup_hass,
)
from .test_091 import LIST_ONE, _open_import


def test_cover_types() -> None:
    curtain = resolve({"rain_protection": True}, None, {"cover_type": "curtain"})
    assert curtain["rain_protection"] is False
    assert curtain.source("rain_protection") == "type"
    assert curtain["self_defense_mode"] == "off"
    # Own values on the cover go first
    own = resolve({}, None, {"cover_type": "curtain", "rain_protection": True})
    assert own["rain_protection"] is True
    door = resolve({"pos_open": 90}, None, {"cover_type": "door_ground"})
    assert door["lockout"] == "soft"
    assert door["pos_ventilate"] == 90
    assert door["self_defense_all"] is True
    # A window preset goes before the type
    preset = resolve({}, None, {"cover_type": "door", "window_preset": "vent_window"})
    assert preset["lockout"] == "off"
    assert resolve({}, None, {"cover_type": "roof_window"})["rain_protection"] is True
    assert resolve({}, None, {})["rain_protection"] is False


def test_fhem_place_and_slats() -> None:
    imp = fhem.convert(
        "defmod R dummy\nattr R ASC 1\nattr R ASC_ShuttersPlace EG_window\n"
        "defmod T dummy\nattr T ASC 1\nattr T ASC_ShuttersPlace terrace\n"
        "defmod J dummy\nattr J ASC 1\nattr J ASC_SlatPosCmd_SlatDevice SlatPos:J_Lamelle\nattr J ASC_Shading_Pos 30\n"
    )
    assert imp.shutters["R"]["cover_type"] == "window_ground"
    assert imp.shutters["T"]["cover_type"] == "door"
    assert imp.shutters["J"]["cover_type"] == "blind"


def _keys(schema) -> set[str]:
    return schema_keys(schema)


def test_fields_only_when_needed() -> None:
    plain = build_schema(LEVEL_GLOBAL, "sensors", {}, resolve({}))
    assert "forecast_sensor" in _keys(plain)
    weather = {"weather_entity": "weather.home"}
    keys = _keys(build_schema(LEVEL_GLOBAL, "sensors", weather, resolve(weather)))
    assert "forecast_sensor" not in keys and "forecast_low_sensor" not in keys
    # An own value stays visible
    both = {**weather, "forecast_sensor": "sensor.max"}
    assert "forecast_sensor" in _keys(build_schema(LEVEL_GLOBAL, "sensors", both, resolve(both)))
    # Switched off on the cover: details hidden; globally always shown
    assert "rain_threshold" in _keys(build_schema(LEVEL_GLOBAL, "protection", {}, resolve({})))
    cover = _keys(build_schema(LEVEL_COVER, "protection", {}, resolve({})))
    assert "rain_threshold" not in cover and "rain_protection" in cover
    on = {"rain_protection": True}
    assert "rain_threshold" in _keys(
        build_schema(LEVEL_COVER, "protection", on, resolve({}, None, on))
    )
    # Texts of the 3-state sensor only with that sensor (globally always)
    assert "window_value_open" in _keys(build_schema(LEVEL_GLOBAL, "window", {}, resolve({})))
    assert "window_value_open" not in _keys(build_schema(LEVEL_COVER, "window", {}, resolve({})))


async def test_slats_only_for_blinds(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=0)
    set_cover(hass, "cover.kitchen", position=0)
    entry = await setup_entry(
        hass,
        {"setting_entities": True},
        [
            cover_subentry(),
            cover_subentry("cover.kitchen", {"tilt_shading": 40}, sub_id="sub_k"),
        ],
    )
    ent_reg = er.async_get(hass)
    assert not ent_reg.async_get_entity_id("number", DOMAIN, "sub_cover_tilt_shading")
    # Slat settings of older versions: the cover became a blind
    assert entry.subentries["sub_k"].data["settings"]["cover_type"] == "blind"
    assert ent_reg.async_get_entity_id("number", DOMAIN, "sub_k_tilt_shading")
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover")
    assert "tilt" not in result["menu_options"]
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_k")
    assert "tilt" in result["menu_options"]
    # Becomes a blind: reload, the slat entities appear
    sub = entry.subentries["sub_cover"]
    hass.config_entries.async_update_subentry(
        entry, sub, data={**sub.data, "settings": {"cover_type": "blind"}}
    )
    await hass.async_block_till_done()
    assert er.async_get(hass).async_get_entity_id("number", DOMAIN, "sub_cover_tilt_shading")
    # Back to a window: the slat entities and their device are removed
    sub = entry.subentries["sub_cover"]
    hass.config_entries.async_update_subentry(
        entry, sub, data={**sub.data, "settings": {"cover_type": "shutter"}}
    )
    await hass.async_block_till_done()
    assert not er.async_get(hass).async_get_entity_id("number", DOMAIN, "sub_cover_tilt_shading")
    assert not er.async_get(hass).async_get_entity_id("button", DOMAIN, "sub_cover_reset_tilt")
    devices = dr.async_get(hass)
    assert (
        devices.async_get_device_by_identifier((DOMAIN, "sub_cover_tilt"), entry.entry_id) is None
    )
    assert devices.async_get_device_by_identifier((DOMAIN, "sub_cover_shading"), entry.entry_id)


async def test_fhem_choose_values(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=100)
    mock_cover_services(hass)
    entry = await setup_entry(hass, {}, [cover_subentry()])
    result = await _open_import(hass, entry)
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"fhem_cfg": LIST_ONE}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"Fenster_WZ": "binary_sensor.fenster_wz"}
    )
    assert result["step_id"] == "fhem_done"
    # Only the closed position, not the window sensor
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"take": ["pos_closed"]}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"next_step_id": "save"}
    )
    await hass.async_block_till_done()
    assert entry.subentries["sub_cover"].data["settings"] == {"pos_closed": 15}
