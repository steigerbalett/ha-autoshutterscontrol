"""0.12.3: late reports on the way to the target are our own drive; manual detail."""

from __future__ import annotations

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import Context, HomeAssistant

from custom_components.autoshutterscontrol import runtime

from .helpers import local, mock_cover_services, set_cover, setup_entry, setup_hass
from .test_init import TIME_MODE, eid, tick


async def _opened(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    await setup_hass(hass)
    freezer.move_to(local(2026, 11, 25, 4, 0))
    set_cover(hass, position=0)
    calls = mock_cover_services(hass)
    entry = await setup_entry(hass, TIME_MODE)
    await tick(hass, freezer, local(2026, 11, 25, 5, 0, 1))
    assert calls[-1].data["position"] == 100
    controller = entry.runtime_data.controllers["sub_cover"]
    # The drive was sent 90 s ago (longer than the drive time of 60 s)
    target, _sent = controller._active_drive
    controller._active_drive = (target, runtime.monotonic_time.monotonic() - 90)
    return controller


async def test_slow_cover_on_the_way(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    await _opened(hass, freezer)
    manual = eid(hass, "binary_sensor", "manual_override")
    for position, state in ((40, "opening"), (80, "opening"), (97, "open")):
        set_cover(hass, position=position, state=state, context=Context())
        await hass.async_block_till_done()
        assert hass.states.get(manual).state == "off", position


async def test_reversal_is_manual(hass: HomeAssistant, freezer: FrozenDateTimeFactory) -> None:
    await _opened(hass, freezer)
    set_cover(hass, position=60, state="opening", context=Context())
    await hass.async_block_till_done()
    # Back down by hand
    set_cover(hass, position=30, state="closing", context=Context())
    await hass.async_block_till_done()
    assert hass.states.get(eid(hass, "binary_sensor", "manual_override")).state == "on"
    detail = hass.states.get(eid(hass, "sensor", "last_reason")).attributes["detail"]
    assert detail["position"] == 30
    assert detail["previous"] == 60
    assert detail["own_target"] == 100
    assert detail["by_user"] is False
    assert detail["seconds_since_own_drive"] >= 90


async def test_stopped_on_the_way_is_manual(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    await _opened(hass, freezer)
    set_cover(hass, position=50, state="open", context=Context())
    await hass.async_block_till_done()
    assert hass.states.get(eid(hass, "binary_sensor", "manual_override")).state == "on"
