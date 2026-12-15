"""Notifications with buttons: rain at the open window, stuck cover, emergency, panic, warnings."""

from __future__ import annotations

from unittest.mock import PropertyMock, patch

from homeassistant.components import persistent_notification
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.autoshutterscontrol.runtime.notify import notify_services, parse_action

from .helpers import (
    COVER,
    cover_subentry,
    local,
    mock_cover_services,
    set_cover,
    setup_entry,
    setup_hass,
)
from .test_stage4 import RAIN, TIME_MODE, WINDOW, follow, noon, put, reason, tick  # noqa: F401

PHONE = "notify.mobile_app_phone"
SMOKE = "binary_sensor.smoke"
PANIC = "input_boolean.panic"


def test_notify_services() -> None:
    assert notify_services("notify.mobile_app_a, mobile_app_b;notify.mobile_app_a") == [
        "mobile_app_a",
        "mobile_app_b",
    ]
    assert notify_services("") == []
    assert notify_services(None) == []
    assert notify_services("notify.bad name, notify.") == []


def test_parse_action() -> None:
    assert parse_action("ASC_RETRY_sub_cover") == ("RETRY", "sub_cover")
    assert parse_action("ASC_AUTO_OFF_01JABC") == ("AUTO_OFF", "01JABC")
    assert parse_action("ASC_CLEAR_EMERGENCY") == ("CLEAR_EMERGENCY", None)
    assert parse_action("ASC_CLOSE_x_y") == ("CLOSE", "x_y")
    assert parse_action("OTHER_ACTION") is None
    assert parse_action("ASC_UNKNOWN") is None
    assert parse_action(None) is None


async def test_rain_window_message_and_close_button(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    calls = noon
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    await setup_entry(
        hass,
        {
            **TIME_MODE,
            "rain_sensor": RAIN,
            "pos_rain_window": 30,
            "rain_window_trigger": "always",
            "notify_services": PHONE,
            "notify_persistent": True,
        },
        [cover_subentry(settings={"window_open_sensor": WINDOW, "ventilate_enabled": False})],
    )
    # A button event without an open notification of ASC (fired by hand) does nothing
    count = len(calls)
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_CLOSE_sub_cover"})
    await hass.async_block_till_done()
    assert len(calls) == count
    await put(hass, RAIN, "on")
    await put(hass, WINDOW, "on")
    await hass.async_block_till_done()
    assert len(sent) == 1
    data = sent[0].data
    assert "living_room" in data["message"]
    assert data["data"]["actions"][0]["action"] == "ASC_CLOSE_sub_cover"
    notes = persistent_notification._async_get_or_create_notifications(hass)
    assert "autoshutterscontrol_rain_window_sub_cover" in notes
    follow(hass, calls, 30)
    # Button Close on the phone
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_CLOSE_sub_cover"})
    await hass.async_block_till_done()
    assert calls[-1].data == {ATTR_ENTITY_ID: COVER, "position": 0}
    follow(hass, calls, 0)
    await hass.async_block_till_done()
    await put(hass, WINDOW, "off")
    await put(hass, RAIN, "off")
    # The rain protection ends after its wait
    await tick(hass, freezer, local(2026, 11, 25, 12, 30))
    assert reason(hass) != "rain_window"
    assert "autoshutterscontrol_rain_window_sub_cover" not in (
        persistent_notification._async_get_or_create_notifications(hass)
    )


@pytest.fixture
async def june(hass: HomeAssistant, freezer):
    """Wednesday 17 June 2026, 12:00, cover open."""
    await setup_hass(hass)
    freezer.move_to(local(2026, 6, 17, 12, 0))
    set_cover(hass, position=100)
    return mock_cover_services(hass)


async def test_drive_check_stuck_message_and_buttons(hass: HomeAssistant, june, freezer) -> None:
    calls = june
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    entry = await setup_entry(hass, {**TIME_MODE, "notify_services": PHONE})
    await tick(hass, freezer, local(2026, 6, 17, 16, 0, 1))
    await tick(hass, freezer, local(2026, 6, 17, 16, 1, 15))
    await tick(hass, freezer, local(2026, 6, 17, 16, 2, 30))
    assert len(calls) == 2
    assert len(sent) == 1
    actions = [a["action"] for a in sent[0].data["data"]["actions"]]
    assert actions == ["ASC_RETRY_sub_cover", "ASC_AUTO_OFF_sub_cover"]
    count = len(calls)
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_RETRY_sub_cover"})
    await hass.async_block_till_done()
    assert len(calls) == count + 1
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_AUTO_OFF_sub_cover"})
    await hass.async_block_till_done()
    controller = entry.runtime_data.controllers["sub_cover"]
    assert controller.switches["automatic"] is False
    # Unknown covers and foreign actions are ignored
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_RETRY_nobody"})
    hass.bus.async_fire("mobile_app_notification_action", {"action": "SOMETHING_ELSE"})
    await hass.async_block_till_done()


async def test_emergency_panic_and_switched_off(hass: HomeAssistant, noon) -> None:  # noqa: F811
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    hass.states.async_set(SMOKE, "off")
    hass.states.async_set(PANIC, "off")
    entry = await setup_entry(
        hass,
        {
            **TIME_MODE,
            "notify_services": PHONE,
            "emergency_entities": [SMOKE],
            "panic_entities": [PANIC],
            "notify_alarm": True,
        },
    )
    manager = entry.runtime_data
    await put(hass, SMOKE, "on")
    assert manager.emergency
    assert sent[-1].data["data"]["actions"][0]["action"] == "ASC_CLEAR_EMERGENCY"
    await put(hass, SMOKE, "off")
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_CLEAR_EMERGENCY"})
    await hass.async_block_till_done()
    assert not manager.emergency
    # The emergency notification is gone: its button no longer works
    assert "ASC_CLEAR_EMERGENCY" not in manager.notifier.offered
    await put(hass, PANIC, "on")
    assert manager.panic
    assert sent[-1].data["data"]["actions"][0]["action"] == "ASC_CLEAR_PANIC"
    await put(hass, PANIC, "off")
    hass.bus.async_fire("mobile_app_notification_action", {"action": "ASC_CLEAR_PANIC"})
    await hass.async_block_till_done()
    assert not manager.panic
    # Without services and without the Home Assistant notification: nothing is sent
    count = len(sent)
    for changed in ({"notify_services": ""}, {"notify_warning": False}):
        cfg = {**dict(manager.global_cfg), **changed}
        with patch.object(type(manager), "global_cfg", new_callable=PropertyMock) as prop:
            prop.return_value = cfg
            manager.notifier.send("storm")
    assert len(sent) == count
    manager.notifier.send("storm")
    assert len(sent) == count + 1
