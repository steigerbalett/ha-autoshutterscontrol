"""0.11.2: morning privacy by brightness, pause duration, device link."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from custom_components.autoshutterscontrol.engine import fhem
from custom_components.autoshutterscontrol.engine.daynight import DayMarks, privacy_up_by_brightness
from custom_components.autoshutterscontrol.engine.schedule import day_schedule, default_workday

from .helpers import cover_subentry, local, set_cover, setup_entry
from .test_engine_stage2 import DAY, SUN, TZ, at, cfg
from .test_stage2 import (
    LUX,
    eid,
    global_eid,
    minutes,
    night as night,  # noqa: F401
    tick,
)


def test_privacy_up_by_brightness() -> None:
    c = cfg(up_mode="brightness", brightness_up=1500, privacy_up_brightness=600)
    s = day_schedule(c, DAY, SUN, TZ, default_workday)
    assert not privacy_up_by_brightness(c, s, DayMarks(), at(4, 59), 800)  # before 5:00
    assert privacy_up_by_brightness(c, s, DayMarks(), at(5, 10), 800)
    assert not privacy_up_by_brightness(c, s, DayMarks(), at(5, 10), 500)
    assert not privacy_up_by_brightness(c, s, DayMarks(privacy_up=at(5, 5)), at(5, 10), 800)
    assert not privacy_up_by_brightness(cfg(up_mode="brightness"), s, DayMarks(), at(5, 10), 800)


def test_fhem_privacy_values() -> None:
    imp = fhem.convert(
        "defmod R dummy\nattr R ASC 1\nattr R ASC_PrivacyUpValue_beforeDayOpen 1800:600\n"
        "attr R ASC_PrivacyDownValue_beforeNightClose 900\n"
        "defmod S dummy\nattr S ASC 1\nattr S ASC_PrivacyUpValue_beforeDayOpen -1:400\n"
        "attr S ASC_PrivacyDownValue_beforeNightClose -\n"
    )
    assert imp.shutters["R"] == {
        "privacy_up_minutes": 30,
        "privacy_up_brightness": 600,
        "privacy_up_mode": "time_or_brightness",
        "privacy_down_minutes": 15,
    }
    assert imp.shutters["S"] == {
        "privacy_up_minutes": 0,
        "privacy_up_brightness": 400,
        "privacy_up_mode": "brightness",
    }
    assert imp.not_transferred == []


async def test_morning_privacy_then_open(hass: HomeAssistant, night, freezer) -> None:
    calls = night
    set_cover(hass, position=0)
    hass.states.async_set(LUX, "10")
    await setup_entry(
        hass,
        {
            "up_mode": "brightness",
            "down_mode": "time",
            "brightness_sensor": LUX,
            "brightness_up": 1500,
            "privacy_up_brightness": 600,
            "pos_privacy_up": 30,
        },
    )
    await tick(hass, freezer, local(2026, 11, 25, 5, 10))
    hass.states.async_set(LUX, "800")
    await hass.async_block_till_done()
    assert calls[-1].data["position"] == 30
    assert hass.states.get(eid(hass, "sensor", "last_reason")).state == "privacy_up"
    set_cover(hass, position=30, context=calls[-1].context)
    hass.states.async_set(LUX, "2000")
    await hass.async_block_till_done()
    await minutes(hass, freezer, local(2026, 11, 25, 5, 11), 3)
    assert calls[-1].data["position"] == 100
    assert hass.states.get(eid(hass, "sensor", "last_reason")).state == "day_open"


async def test_pause_ends_after_duration(hass: HomeAssistant, freezer) -> None:
    from homeassistant.const import ATTR_ENTITY_ID

    from .helpers import setup_hass

    await setup_hass(hass)
    start = local(2026, 11, 25, 12, 0)
    freezer.move_to(start)
    set_cover(hass, position=100)
    await setup_entry(
        hass, {"pause_duration": 30}, [cover_subentry(settings={"pause_duration": 10})]
    )
    glob = global_eid(hass, "switch", "global_pause")
    cover = eid(hass, "switch", "cover_pause")
    for entity_id in (glob, cover):
        await hass.services.async_call(
            "switch", "turn_on", {ATTR_ENTITY_ID: entity_id}, blocking=True
        )
    assert hass.states.get(glob).attributes["until"].startswith("2026-11-25T11:30")
    await tick(hass, freezer, local(2026, 11, 25, 12, 11))
    assert hass.states.get(cover).state == "off"
    assert hass.states.get(cover).attributes["until"] is None
    assert hass.states.get(glob).state == "on"
    await tick(hass, freezer, local(2026, 11, 25, 12, 31))
    assert hass.states.get(glob).state == "off"


async def test_pause_without_duration(hass: HomeAssistant, freezer) -> None:
    from homeassistant.const import ATTR_ENTITY_ID

    from .helpers import setup_hass

    await setup_hass(hass)
    freezer.move_to(local(2026, 11, 25, 12, 0))
    set_cover(hass, position=100)
    await setup_entry(hass, {})
    cover = eid(hass, "switch", "cover_pause")
    await hass.services.async_call("switch", "turn_on", {ATTR_ENTITY_ID: cover}, blocking=True)
    await tick(hass, freezer, local(2026, 11, 26, 12, 0))
    assert hass.states.get(cover).state == "on"


async def test_no_link_on_the_cover_device(hass: HomeAssistant, freezer) -> None:
    from homeassistant.helpers import device_registry as dr, entity_registry as er
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from custom_components.autoshutterscontrol import _unlink_cover_devices

    from .helpers import setup_hass

    await setup_hass(hass)
    freezer.move_to(local(2026, 11, 25, 12, 0))
    other = MockConfigEntry(domain="shelly")
    other.add_to_hass(hass)
    devices = dr.async_get(hass)
    link = "homeassistant://autoshutterscontrol?edit=sub_cover"
    device = devices.async_get_or_create(
        config_entry_id=other.entry_id,
        identifiers={("shelly", "abc")},
        name="Rollladen WZ",
        configuration_url=link,  # set by 0.11.2 to 0.12.5
    )
    er.async_get(hass).async_get_or_create(
        "cover", "shelly", "abc-cover", suggested_object_id="living_room", device_id=device.id
    )
    set_cover(hass, position=100)
    entry = await setup_entry(hass, {"setting_entities": True})
    manager = entry.runtime_data
    # Since 1.0.0 ASC does not change the device of another integration;
    # the link of an older version is removed once
    assert devices.async_get(device.id).configuration_url == link  # unknown to ASC: kept
    manager.data["global"]["device_links"] = {device.id: link}
    _unlink_cover_devices(hass, manager)
    device = devices.async_get(device.id)
    assert device.config_entry_id == other.entry_id
    assert device.configuration_url is None
    assert "device_links" not in manager.data["global"]
    # Config entities are enabled, also old ones disabled by the integration
    ent = er.async_get(hass)
    number = eid(hass, "number", "pos_open")
    ent.async_update_entity(number, disabled_by=er.RegistryEntryDisabler.INTEGRATION)
    await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert ent.async_get(number).disabled_by is None
    # Removed: the device stays with its own integration
    await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    device = devices.async_get(device.id)
    assert device is not None
    assert device.configuration_url is None


async def test_own_address_is_kept(hass: HomeAssistant, freezer) -> None:
    from homeassistant.helpers import device_registry as dr, entity_registry as er
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    from .helpers import setup_hass

    await setup_hass(hass)
    freezer.move_to(local(2026, 11, 25, 12, 0))
    other = MockConfigEntry(domain="shelly")
    other.add_to_hass(hass)
    devices = dr.async_get(hass)
    device = devices.async_get_or_create(
        config_entry_id=other.entry_id,
        identifiers={("shelly", "abc")},
        configuration_url="http://192.168.1.20",
    )
    er.async_get(hass).async_get_or_create(
        "cover", "shelly", "abc-cover", suggested_object_id="living_room", device_id=device.id
    )
    set_cover(hass, position=100)
    await setup_entry(hass, {})
    assert devices.async_get(device.id).configuration_url == "http://192.168.1.20"
