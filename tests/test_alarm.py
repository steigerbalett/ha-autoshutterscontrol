"""Smoke alarm (with a delay) and panic."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.autoshutterscontrol.engine.arbiter import (
    BLOCK_LOCKOUT,
    PRIO_PANIC,
    TRIGGER_PANIC,
    Situation,
    decide,
    panic_wish,
)
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.special import alarm_entity_on, pressed

from .helpers import COVER, cover_subentry, set_cover, setup_entry
from .test_stage4 import TIME_MODE, WINDOW, global_eid, noon, reason, tick  # noqa: F401

SMOKE = "binary_sensor.smoke"
PANIC = "input_boolean.panic"
BUTTON = "input_button.panic"


async def _press(hass: HomeAssistant, entity_id: str) -> None:
    await hass.services.async_call("button", "press", {ATTR_ENTITY_ID: entity_id}, blocking=True)
    await hass.async_block_till_done()


def test_alarm_inputs() -> None:
    assert alarm_entity_on("binary_sensor", "on")
    assert not alarm_entity_on("binary_sensor", "off")
    assert alarm_entity_on("alarm_control_panel", "triggered")
    assert not alarm_entity_on("alarm_control_panel", "armed_away")
    assert alarm_entity_on("siren", "on")
    assert not alarm_entity_on("input_button", "2026-12-14T20:00:00+00:00")
    assert pressed("2026-12-14T20:00:00+00:00", "2026-12-14T21:00:00+00:00")
    assert not pressed(None, "2026-12-14T21:00:00+00:00")
    assert not pressed("unknown", "2026-12-14T21:00:00+00:00")
    assert not pressed("2026-12-14T21:00:00+00:00", "unavailable")


def test_panic_wish_respects_lockout() -> None:
    cfg = resolve({})
    wish = panic_wish(cfg, True)
    assert wish.priority == PRIO_PANIC and wish.position == cfg["pos_closed"]
    assert panic_wish(cfg, True, awning=True).position == 0
    assert panic_wish(cfg, False) is None
    situation = Situation(trigger=TRIGGER_PANIC, current_position=100, lockout=True)
    assert decide(cfg, situation, [wish]).blocked_by == BLOCK_LOCKOUT
    # The automatic off does not stop it
    situation = Situation(trigger=TRIGGER_PANIC, current_position=100, automatic=False)
    assert decide(cfg, situation, [wish]).drive


async def test_smoke_alarm_after_the_delay(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    calls = noon
    set_cover(hass, position=0)
    hass.states.async_set(SMOKE, "off")
    await setup_entry(hass, {**TIME_MODE, "smoke_entities": [SMOKE]}, [cover_subentry()])
    assert resolve({})["smoke_delay"] == 3
    assert resolve({})["emergency_delay"] == 0
    sensor = global_eid(hass, "binary_sensor", "emergency")
    # Silent again within the 3 minutes: nothing happens
    hass.states.async_set(SMOKE, "on")
    await hass.async_block_till_done()
    assert hass.states.get(sensor).attributes["pending_until"]
    await tick(hass, freezer, dt_util.utcnow() + timedelta(minutes=2))
    hass.states.async_set(SMOKE, "off")
    await hass.async_block_till_done()
    await tick(hass, freezer, dt_util.utcnow() + timedelta(minutes=5))
    assert [c for c in calls if c.data["position"] == 100] == []
    assert hass.states.get(sensor).state == "off"
    assert hass.states.get(sensor).attributes["pending_until"] is None
    # On for 3 minutes: all covers open
    hass.states.async_set(SMOKE, "on")
    await hass.async_block_till_done()
    await tick(hass, freezer, dt_util.utcnow() + timedelta(minutes=3, seconds=1))
    assert calls[-1].data == {ATTR_ENTITY_ID: COVER, "position": 100}
    assert reason(hass) == "emergency"
    assert hass.states.get(sensor).state == "on"


async def test_panic_switch(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(PANIC, "off")
    await setup_entry(hass, {**TIME_MODE, "panic_entities": [PANIC]}, [cover_subentry()])
    sensor = global_eid(hass, "binary_sensor", "panic")
    hass.states.async_set(PANIC, "on")
    await hass.async_block_till_done()
    assert calls[-1].data == {ATTR_ENTITY_ID: COVER, "position": 0}
    assert reason(hass) == "panic"
    assert hass.states.get(sensor).state == "on"
    set_cover(hass, position=0, context=calls[-1].context)
    hass.states.async_set(PANIC, "off")
    await hass.async_block_till_done()
    # Latched until reset
    assert hass.states.get(sensor).state == "on"
    await _press(hass, global_eid(hass, "button", "global_clear_panic"))
    assert hass.states.get(sensor).state == "off"
    assert calls[-1].data["position"] == 100


async def test_panic_button_and_open_door(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(BUTTON, "2026-11-25T10:00:00+00:00")
    hass.states.async_set(WINDOW, "on")
    await setup_entry(
        hass,
        {**TIME_MODE, "panic_entities": [BUTTON]},
        [cover_subentry(settings={"window_open_sensor": WINDOW, "lockout": "soft"})],
    )
    hass.states.async_set(BUTTON, "2026-11-25T11:00:00+00:00")
    await hass.async_block_till_done()
    assert hass.states.get(global_eid(hass, "binary_sensor", "panic")).state == "on"
    # The door is open: nobody is shut out
    assert [c for c in calls if c.data["position"] == 0] == []
    hass.states.async_set(WINDOW, "off")
    await hass.async_block_till_done()
    assert calls[-1].data["position"] == 0


async def test_emergency_input_with_own_delay(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    calls = noon
    set_cover(hass, position=0)
    hass.states.async_set(PANIC, "off")
    await setup_entry(
        hass,
        {**TIME_MODE, "emergency_entities": [PANIC], "emergency_delay": 1},
        [cover_subentry()],
    )
    hass.states.async_set(PANIC, "on")
    await hass.async_block_till_done()
    assert [c for c in calls if c.data["position"] == 100] == []
    await tick(hass, freezer, dt_util.utcnow() + timedelta(minutes=1, seconds=1))
    assert calls[-1].data["position"] == 100
