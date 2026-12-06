"""1.1.1-beta.9: the alive time no longer rewrites the state file every minute."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from custom_components.autoshutterscontrol.const import ALIVE_SAVE_SECONDS, TICK_SECONDS

from .helpers import local, mock_cover_services, set_cover, setup_entry, setup_hass


async def test_alive_saved_every_15_minutes(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    await setup_hass(hass)
    freezer.move_to(local(2026, 12, 7, 11, 0))
    set_cover(hass, position=100)
    mock_cover_services(hass)
    entry = await setup_entry(hass, {})
    manager = entry.runtime_data
    await hass.async_block_till_done()

    with patch.object(manager.store, "async_delay_save") as save:
        now = dt_util.utcnow()
        minutes = ALIVE_SAVE_SECONDS // TICK_SECONDS
        for _ in range(minutes - 1):
            now += timedelta(seconds=TICK_SECONDS)
            freezer.move_to(now)
            async_fire_time_changed(hass, now)
            await hass.async_block_till_done()
        # the alive time in memory follows every tick, the file is not written
        assert save.call_count == 0
        assert manager.data["global"]["alive"] == now.isoformat()

        now += timedelta(seconds=TICK_SECONDS + 1)
        freezer.move_to(now)
        async_fire_time_changed(hass, now)
        await hass.async_block_till_done()
        assert save.call_count == 1

        # shutdown: the exact time is saved (the store writes it at its final write)
        now += timedelta(seconds=30)
        freezer.move_to(now)
        hass.bus.async_fire(EVENT_HOMEASSISTANT_STOP)
        await hass.async_block_till_done()
        assert save.call_count == 2
        assert manager.data["global"]["alive"] == now.isoformat()
