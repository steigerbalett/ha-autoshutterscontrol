"""1.1.1-beta.3: covers are added and removed without a reload of the whole entry."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from custom_components.autoshutterscontrol.const import DOMAIN

from .helpers import cover_subentry, mock_cover_services, set_cover, setup_entry, setup_hass
from .test_0110b4 import _ws

COVERS = [f"cover.c{i}" for i in range(4)]


async def _setup(hass: HomeAssistant, n: int = 2):
    await setup_hass(hass)
    for cover in COVERS:
        set_cover(hass, cover, position=100)
    mock_cover_services(hass)
    return await setup_entry(
        hass, {}, [cover_subentry(c, sub_id=f"s{i}") for i, c in enumerate(COVERS[:n])]
    )


def _entities(hass: HomeAssistant, entry, sub_id: str) -> list[er.RegistryEntry]:
    return [
        e
        for e in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
        if e.config_subentry_id == sub_id
    ]


async def test_add_and_remove_without_reload(hass: HomeAssistant, hass_ws_client) -> None:
    entry = await _setup(hass)
    manager = entry.runtime_data
    old = manager.controllers["s0"]
    before = len(_entities(hass, entry, "s0"))
    client = await hass_ws_client(hass)
    reloads: list[str] = []

    async def counting(entry_id):
        reloads.append(entry_id)

    with patch.object(hass.config_entries, "async_reload", counting):
        msg = await _ws(client, type="autoshutterscontrol/editor/add", cover_entities=[COVERS[2]])
        assert msg["success"]
        await hass.async_block_till_done()
        assert reloads == []
        assert entry.runtime_data is manager
        # The running covers stay the same objects
        assert manager.controllers["s0"] is old
        new_id = next(s for s in manager.controllers if s not in ("s0", "s1"))
        new = manager.controllers[new_id]
        assert new.cfg is not None
        entities = _entities(hass, entry, new_id)
        assert len(entities) == before
        # The new entities are live, not only registered
        assert all(hass.states.get(e.entity_id) for e in entities if not e.disabled_by)

        msg = await _ws(client, type="autoshutterscontrol/editor/delete", subentry_ids=[new_id])
        assert msg["success"], msg
        await hass.async_block_till_done()
        assert reloads == []
        assert new_id not in manager.controllers
        assert new_id not in manager.data["covers"]
        assert _entities(hass, entry, new_id) == []
        assert not [
            s
            for s in hass.states.async_all()
            if s.entity_id in {e.entity_id for e in entities} and s.state != "unavailable"
        ]
        assert new._unsub_listeners == []
    assert manager.controllers["s0"] is old
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1


async def test_profile_added_still_reloads(hass: HomeAssistant) -> None:
    from homeassistant.config_entries import ConfigSubentry

    entry = await _setup(hass)
    manager = entry.runtime_data
    hass.config_entries.async_add_subentry(
        entry,
        ConfigSubentry(data={"settings": {}}, subentry_type="profile", title="P", unique_id=None),
    )
    await hass.async_block_till_done()
    assert entry.runtime_data is not manager


async def test_shading_off_reason(hass: HomeAssistant) -> None:
    from .test_0110b4 import _setup as setup_b4

    entry = await setup_b4(
        hass,
        {"shading_mode": "always", "shading_brightness_sensor": "sensor.brightness"},
        [cover_subentry()],
    )
    manager = entry.runtime_data
    ctrl = manager.controllers["sub_cover"]
    ctrl.is_day = lambda now=None: True
    assert ctrl.summary()["shading_info"]["off"] is None
    manager.set_switch("shading", False)
    info = ctrl.summary()["shading_info"]
    # Globally off wins; the brightness and the sun are still shown
    assert info["off"] == "global"
    assert info["brightness"] == 23000
    manager.set_switch("shading", True)
    ctrl.is_day = lambda now=None: False
    assert ctrl.summary()["shading_info"]["off"] == "night"


async def test_shading_off_for_cover(hass: HomeAssistant) -> None:
    from .test_0110b4 import _setup as setup_b4

    entry = await setup_b4(hass, {"shading_mode": "off"}, [cover_subentry()])
    ctrl = entry.runtime_data.controllers["sub_cover"]
    assert ctrl.summary()["shading_info"] == {"off": "cover"}
