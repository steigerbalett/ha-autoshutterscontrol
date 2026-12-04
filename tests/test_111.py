"""1.1.1: one save of many subentries reacts once; only changed covers set up again."""

from __future__ import annotations

from unittest.mock import patch

from homeassistant.core import HomeAssistant
from homeassistant.helpers import issue_registry as ir

from custom_components.autoshutterscontrol.const import DOMAIN
from custom_components.autoshutterscontrol.runtime import CoverController

from .helpers import cover_subentry, mock_cover_services, set_cover, setup_entry, setup_hass
from .test_0110b4 import _ws

COVERS = [f"cover.c{i}" for i in range(5)]


async def _setup(hass: HomeAssistant, n: int = 4):
    await setup_hass(hass)
    for cover in COVERS:
        set_cover(hass, cover, position=100)
    mock_cover_services(hass)
    return await setup_entry(
        hass, {}, [cover_subentry(c, sub_id=f"s{i}") for i, c in enumerate(COVERS[:n])]
    )


async def test_save_many_reconfigures_once(hass: HomeAssistant, hass_ws_client) -> None:
    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    calls: list[str] = []
    original = CoverController.async_reconfigure

    def counting(self, cover_entity):
        calls.append(self.subentry_id)
        return original(self, cover_entity)

    with patch.object(CoverController, "async_reconfigure", counting):
        msg = await _ws(
            client,
            type="autoshutterscontrol/editor/update",
            subentry_ids=["s0", "s1", "s2", "s3"],
            set={"pos_sleep": 25},
            clear=[],
        )
        assert msg["success"]
        await hass.async_block_till_done()
        # Once per changed cover (before: every cover once per changed subentry)
        assert sorted(calls) == ["s0", "s1", "s2", "s3"]
        calls.clear()
        msg = await _ws(
            client,
            type="autoshutterscontrol/editor/update",
            subentry_ids=["s2"],
            set={"pos_sleep": 30},
            clear=[],
        )
        await hass.async_block_till_done()
        assert calls == ["s2"]
    assert entry.runtime_data.controllers["s2"].cfg["pos_sleep"] == 30
    assert entry.runtime_data.controllers["s1"].cfg["pos_sleep"] == 25


async def test_global_change_reaches_every_cover(hass: HomeAssistant) -> None:
    entry = await _setup(hass)
    hass.config_entries.async_update_entry(entry, options={"settings": {"pos_sleep": 40}})
    await hass.async_block_till_done()
    assert all(c.cfg["pos_sleep"] == 40 for c in entry.runtime_data.controllers.values())


async def test_adding_several_covers_no_reload(hass: HomeAssistant, hass_ws_client) -> None:
    await _setup(hass, n=2)
    client = await hass_ws_client(hass)
    reloads: list[str] = []
    original = hass.config_entries.async_reload

    async def counting(entry_id):
        reloads.append(entry_id)
        return await original(entry_id)

    with patch.object(hass.config_entries, "async_reload", counting):
        msg = await _ws(client, type="autoshutterscontrol/editor/add", cover_entities=COVERS[2:])
        assert msg["success"]
        await hass.async_block_till_done()
    # Since 1.1.1-beta.3 new covers are set up without a reload of the entry
    assert reloads == []
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert len(entry.runtime_data.controllers) == 5


async def test_stale_issue_removed_after_reload(hass: HomeAssistant) -> None:
    entry = await _setup(hass, n=1)
    ir.async_create_issue(
        hass,
        DOMAIN,
        "check_missing_rain_s0",
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key="check_missing_rain",
    )
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, "check_missing_rain_s0") is None
