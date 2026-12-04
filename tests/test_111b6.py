"""1.1.1-beta.6: move or remove a linked entity from the overview."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from .helpers import (
    COVER,
    cover_subentry,
    mock_cover_services,
    profile_subentry,
    set_cover,
    setup_entry,
    setup_hass,
)


async def _ws(client, **msg):
    await client.send_json_auto_id(msg)
    return await client.receive_json()


async def test_link_move(hass: HomeAssistant, hass_ws_client) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    mock_cover_services(hass)
    hass.states.async_set("binary_sensor.fenster", "off")
    entry = await setup_entry(
        hass,
        {},
        [
            cover_subentry(settings={"window_open_sensor": ["binary_sensor.fenster"]}),
        ],
    )
    client = await hass_ws_client(hass)
    data = (await _ws(client, type="autoshutterscontrol/summary"))["result"]
    row = next(e for e in data["entities"] if e["entity_id"] == "binary_sensor.fenster")
    targets = [t["setting"] for t in row["settings"][0]["targets"]]
    # Same page, a binary sensor: the tilted contacts, not the state sensors
    assert targets == ["window_tilted_sensor"]
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/link_move",
        entity_id="binary_sensor.fenster",
        setting="window_open_sensor",
        to="window_tilted_sensor",
    )
    assert msg["result"] == {"changed": 1}
    await hass.async_block_till_done()
    sub = next(s for s in entry.subentries.values() if s.subentry_type == "cover")
    assert sub.data["settings"] == {"window_tilted_sensor": ["binary_sensor.fenster"]}
    ctl = next(iter(entry.runtime_data.controllers.values()))
    assert list(ctl.cfg["window_tilted_sensor"]) == ["binary_sensor.fenster"]
    # Wrong domain
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/link_move",
        entity_id="binary_sensor.fenster",
        setting="window_tilted_sensor",
        to="window_state_sensor",
    )
    assert msg["error"]["code"] == "invalid_format"
    # Remove
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/link_move",
        entity_id="binary_sensor.fenster",
        setting="window_tilted_sensor",
    )
    assert msg["result"] == {"changed": 1}
    sub = next(s for s in entry.subentries.values() if s.subentry_type == "cover")
    assert sub.data["settings"] == {}


async def test_link_move_global_and_profile(hass: HomeAssistant, hass_ws_client) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    mock_cover_services(hass)
    entry = await setup_entry(
        hass,
        {"brightness_sensor": ["sensor.lux"]},
        [
            profile_subentry(
                "Sommer", settings={"brightness_sensor": ["sensor.lux", "sensor.lux2"]}
            ),
            cover_subentry(),
        ],
    )
    client = await hass_ws_client(hass)
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/link_move",
        entity_id="sensor.lux",
        setting="brightness_sensor",
    )
    assert msg["result"] == {"changed": 2}
    assert "brightness_sensor" not in entry.options["settings"]
    prof = next(s for s in entry.subentries.values() if s.subentry_type == "profile")
    assert prof.data["settings"]["brightness_sensor"] == ["sensor.lux2"]


async def test_link_move_admin_only(hass: HomeAssistant, hass_ws_client, hass_admin_user) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    await setup_entry(hass, {}, [cover_subentry()])
    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/link_move",
        entity_id="sensor.lux",
        setting="brightness_sensor",
    )
    assert msg["error"]["code"] == "unauthorized"


async def test_switch_entities_in_summary(hass: HomeAssistant, hass_ws_client) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    await setup_entry(hass, {}, [cover_subentry()])
    client = await hass_ws_client(hass)
    data = (await _ws(client, type="autoshutterscontrol/summary"))["result"]
    ids = data["global"]["switch_entities"]
    assert set(ids) == set(data["global"]["switches"])
    for key, entity_id in ids.items():
        assert entity_id and entity_id.startswith("switch."), key
        state = hass.states.get(entity_id)
        assert (state.state == "on") == data["global"]["switches"][key], key
