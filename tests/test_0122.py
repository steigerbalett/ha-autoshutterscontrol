"""0.12.2: several window contacts and brightness sensors, late reports of own drives."""

from __future__ import annotations

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import Context, HomeAssistant

from custom_components.autoshutterscontrol import runtime
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.settings import combine
from custom_components.autoshutterscontrol.engine.window import window_state_all

from .helpers import cover_subentry, local, mock_cover_services, set_cover, setup_entry, setup_hass
from .test_init import TIME_MODE, eid, tick


def test_combine() -> None:
    assert combine([100, 300, 200], "max") == 300
    assert combine([100, 300, 200], "min") == 100
    assert combine([100, 300, 200], "average") == 200
    assert combine([], "max") is None


def test_several_windows() -> None:
    cfg = resolve({})
    assert window_state_all(cfg, ["off", "on"], [], []) == "open"
    assert window_state_all(cfg, ["off"], ["on"], []) == "tilted"
    assert window_state_all(cfg, ["off"], [], ["closed", "tilted"]) == "tilted"
    assert window_state_all(cfg, [], [], []) is None
    # One entity stored by an older version
    assert resolve({"brightness_sensor": "sensor.lux"})["brightness_sensor"] == ("sensor.lux",)


async def test_migration_and_sensors(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, position=0)
    hass.states.async_set("binary_sensor.w1", "off")
    hass.states.async_set("binary_sensor.w2", "on")
    hass.states.async_set("sensor.east", "800")
    hass.states.async_set("sensor.west", "200")
    entry = await setup_entry(
        hass,
        {"brightness_sensor": "sensor.east", "brightness_combine": "min"},
        [cover_subentry(settings={"window_open_sensor": "binary_sensor.w1"})],
    )
    assert entry.options["settings"]["brightness_sensor"] == ["sensor.east"]
    assert entry.subentries["sub_cover"].data["settings"]["window_open_sensor"] == [
        "binary_sensor.w1"
    ]
    controller = entry.runtime_data.controllers["sub_cover"]
    assert controller.window_state == "closed"
    sub = entry.subentries["sub_cover"]
    hass.config_entries.async_update_subentry(
        entry,
        sub,
        data={
            **sub.data,
            "settings": {
                "window_open_sensor": ["binary_sensor.w1", "binary_sensor.w2"],
                "brightness_sensor": ["sensor.east", "sensor.west"],
            },
        },
    )
    await hass.async_block_till_done()
    controller = entry.runtime_data.controllers["sub_cover"]
    assert controller.window_state == "open"
    assert controller.brightness(controller.cfg["brightness_sensor"]) == 200
    hass.states.async_set("binary_sensor.w2", "off")
    await hass.async_block_till_done()
    assert controller.window_state == "closed"


async def test_late_report_of_own_drive(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
) -> None:
    await setup_hass(hass)
    freezer.move_to(local(2026, 11, 25, 4, 0))
    set_cover(hass, position=0)
    calls = mock_cover_services(hass)
    entry = await setup_entry(hass, TIME_MODE)
    await tick(hass, freezer, local(2026, 11, 25, 5, 0, 1))
    assert calls[-1].data["position"] == 100
    controller = entry.runtime_data.controllers["sub_cover"]
    # The actuator reports the end position 90 s later, with its own context
    target, _sent = controller._active_drive
    controller._active_drive = (target, runtime.monotonic_time.monotonic() - 90)
    set_cover(hass, position=100, context=Context())
    await hass.async_block_till_done()
    assert hass.states.get(eid(hass, "binary_sensor", "manual_override")).state == "off"
    # Somewhere else: a manual drive
    set_cover(hass, position=50, context=Context())
    await hass.async_block_till_done()
    assert hass.states.get(eid(hass, "binary_sensor", "manual_override")).state == "on"
