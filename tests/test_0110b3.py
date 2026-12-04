"""1.1.0b3: FHEM import suggests the window contact (not the battery), import in the editor."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.autoshutterscontrol.engine import fhem
from custom_components.autoshutterscontrol.engine.fhem import Candidate

from .helpers import (
    COVER,
    COVER2,
    cover_subentry,
    mock_cover_services,
    set_cover,
    setup_entry,
    setup_hass,
)
from .test_091 import LIST_ONE, LIST_TWO

WINDOW = ("window_open_sensor",)


def test_suggest_window_contact_not_battery() -> None:
    candidates = {
        # Same device, the battery comes first and has the same name similarity
        "sensor.fenster_wz_battery": Candidate("Fenster WZ Batterie", "battery", "diagnostic"),
        "binary_sensor.fenster_wz_battery_low": Candidate("Fenster WZ Batterie schwach", "battery"),
        "sensor.fenster_wz_linkquality": Candidate("Fenster WZ Linkquality"),
        "binary_sensor.fenster_wz_contact": Candidate("Fenster WZ Kontakt", "window"),
    }
    assert fhem.suggest("Fenster_WZ", candidates, keys=WINDOW) == (
        "binary_sensor.fenster_wz_contact"
    )
    # Without device class: still not the battery
    plain = {
        "sensor.fenster_wz_batterie": Candidate("Fenster WZ Batterie"),
        "binary_sensor.fenster_wz_kontakt": Candidate("Fenster WZ Kontakt"),
    }
    assert fhem.suggest("Fenster_WZ", plain, keys=WINDOW) == "binary_sensor.fenster_wz_kontakt"
    # The device name matches exactly, the entity names not at all
    by_device = {
        "sensor.0x1234_battery": Candidate("Batterie", "battery", device="Fenster WZ"),
        "binary_sensor.0x1234_contact": Candidate("Tür", "door", device="Fenster WZ"),
    }
    assert fhem.suggest("Fenster_WZ", by_device, keys=WINDOW) == ("binary_sensor.0x1234_contact")
    # A field of another domain: a cover is never a window contact
    assert fhem.suggest("Fenster_WZ", {"cover.fenster_wz": "Fenster WZ"}, keys=WINDOW) is None
    # Brightness: the illuminance sensor
    light = {
        "sensor.aussen_temperature": Candidate("Aussen Temperatur", "temperature"),
        "sensor.aussen_illuminance": Candidate("Aussen Helligkeit", "illuminance"),
    }
    assert fhem.suggest("Aussen", light, minimum=0.3, keys=("brightness_sensor",)) == (
        "sensor.aussen_illuminance"
    )
    # Plain names (covers) still work as before
    assert fhem.suggest("Rollo_WZ", {"cover.rollo_wz": "Rollo WZ"}) == "cover.rollo_wz"


def test_reference_keys() -> None:
    values = fhem.convert(LIST_ONE, loose=True).shutters["EG_Wohnzimmer"]
    assert fhem.reference_keys(values) == {"Fenster_WZ": {"window_open_sensor"}}
    assert "sensor" in fhem.allowed_domains(WINDOW)


def _window_device(hass: HomeAssistant) -> None:
    """A Zigbee window contact: battery (diagnostic) and contact on one device."""
    source = MockConfigEntry(domain="mqtt")
    source.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=source.entry_id, identifiers={("mqtt", "0x1234")}, name="Fenster WZ"
    )
    registry = er.async_get(hass)
    registry.async_get_or_create(
        "sensor",
        "mqtt",
        "0x1234_battery",
        suggested_object_id="fenster_wz_battery",
        device_id=device.id,
        entity_category=er.EntityCategory.DIAGNOSTIC,
        original_device_class="battery",
    )
    registry.async_get_or_create(
        "binary_sensor",
        "mqtt",
        "0x1234_contact",
        suggested_object_id="fenster_wz_contact",
        device_id=device.id,
        original_device_class="window",
    )
    hass.states.async_set(
        "sensor.fenster_wz_battery", "90", {"friendly_name": "Fenster WZ Batterie"}
    )
    hass.states.async_set(
        "binary_sensor.fenster_wz_contact",
        "off",
        {"friendly_name": "Fenster WZ Kontakt", "device_class": "window"},
    )


async def _setup(hass: HomeAssistant):
    await setup_hass(hass)
    for entity_id in (COVER, COVER2):
        set_cover(hass, entity_id, position=100)
    mock_cover_services(hass)
    _window_device(hass)
    return await setup_entry(
        hass,
        {"pos_closed": 15},
        [cover_subentry(settings={"pos_closed": 40, "pos_sleep": 20})],
    )


async def _ws(client, **msg):
    await client.send_json_auto_id(msg)
    return await client.receive_json()


async def test_cover_flow_suggests_contact(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    result = await entry.start_subentry_reconfigure_flow(hass, "sub_cover")
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"next_step_id": "fhem_import"}
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"fhem_cfg": LIST_ONE}
    )
    suggested = {
        str(key): key.description["suggested_value"]
        for key in result["data_schema"].schema
        if key.description
    }
    assert suggested == {"Fenster_WZ": "binary_sensor.fenster_wz_contact"}


async def test_editor_fhem_import(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    await _setup(hass)
    client = await hass_ws_client(hass)
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/fhem_read",
        subentry_id="sub_cover",
        text="attr x room y",
    )
    assert msg["success"], msg
    assert msg["result"]["shutter"] is None
    msg = await _ws(
        client, type="autoshutterscontrol/editor/fhem_read", subentry_id="sub_cover", text=LIST_TWO
    )
    result = msg["result"]
    assert result["shutters"] == ["EG_Wohnzimmer", "OG_Bad"]
    assert result["shutter"] == "EG_Wohnzimmer"
    assert result["references"] == [
        {
            "device": "Fenster_WZ",
            "keys": ["window_open_sensor"],
            "domains": ["binary_sensor", "input_select", "select", "sensor"],
            "suggestion": "binary_sensor.fenster_wz_contact",
        }
    ]
    assert "ASC_Down (Perl)" in result["not_transferred"]
    # Other shutter of the text
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/fhem_read",
        subentry_id="sub_cover",
        text=LIST_TWO,
        shutter="OG_Bad",
    )
    assert msg["result"]["shutter"] == "OG_Bad"
    assert msg["result"]["references"] == []
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/fhem_values",
        subentry_id="sub_cover",
        text=LIST_ONE,
        shutter="EG_Wohnzimmer",
        entities={"Fenster_WZ": "binary_sensor.fenster_wz_contact"},
    )
    assert msg["success"], msg
    values = msg["result"]
    # 15 is the global value: inherit, the own 40 goes
    assert "pos_closed" in values["inherit"]
    # The report gets every value from FHEM, also the inherited one
    assert values["all"]["pos_closed"] == 15
    assert set(values["values"]) | set(values["inherit"]) <= set(values["all"])
    assert values["values"]["window_open_sensor"] == ["binary_sensor.fenster_wz_contact"]
    assert values["unmapped"] == []
    assert values["tilted_lost"] is False
    # Without entity: listed, not taken over
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/fhem_values",
        subentry_id="sub_cover",
        text=LIST_ONE,
        shutter="EG_Wohnzimmer",
    )
    assert msg["result"]["unmapped"] == ["Fenster_WZ"]
    assert "window_open_sensor" not in msg["result"]["values"]
    # Nothing is saved by the import itself
    msg = await _ws(client, type="autoshutterscontrol/editor/data")
    cover = next(c for c in msg["result"]["covers"] if c["subentry_id"] == "sub_cover")
    assert cover["settings"] == {"pos_closed": 40, "pos_sleep": 20}
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/fhem_values",
        subentry_id="sub_cover",
        text=LIST_ONE,
        shutter="Nope",
    )
    assert msg["error"]["code"] == "not_found"


async def test_editor_fhem_import_admin_only(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, hass_admin_user
) -> None:
    await _setup(hass)
    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    for kind in ("fhem_read", "fhem_values"):
        msg = await _ws(
            client,
            type=f"autoshutterscontrol/editor/{kind}",
            subentry_id="sub_cover",
            text=LIST_ONE,
            shutter="EG_Wohnzimmer",
        )
        assert msg["error"]["code"] == "unauthorized"
