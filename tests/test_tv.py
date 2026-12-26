"""TV privacy: a TV on in the dark sends the cover down to the TV position."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.core import Context, HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.autoshutterscontrol.engine.arbiter import (
    BLOCK_DIRECTION,
    PRIO_SCHEDULE,
    REASON_TV,
    TRIGGER_TV,
    Situation,
    Wish,
    build_wishes,
    decide,
    tv_wish,
    weather_wishes,
)
from custom_components.autoshutterscontrol.engine.resolve import resolve
from custom_components.autoshutterscontrol.engine.settings import KIND_CLOSE, KIND_OPEN
from custom_components.autoshutterscontrol.engine.special import tv_dark, tv_entity_on

from .helpers import cover_subentry, local, set_cover, setup_entry
from .test_stage4 import TIME_MODE, follow, noon, put, reason, tick  # noqa: F401

TV = "media_player.tv"


async def confirm(hass: HomeAssistant, freezer, seconds: int = 61) -> None:
    """Next check of the minute tick: the TV is still on, the privacy may start."""
    await tick(hass, freezer, dt_util.utcnow() + timedelta(seconds=seconds))


POWER = "sensor.tv_power"
LUX = "sensor.lux"


def _cfg(**values):
    return resolve(values)


def test_tv_entity_on() -> None:
    assert tv_entity_on("media_player", "playing", 20)
    assert tv_entity_on("media_player", "idle", 20)
    assert not tv_entity_on("media_player", "standby", 20)
    assert not tv_entity_on("media_player", "off", 20)
    assert tv_entity_on("sensor", "85.3", 20)
    assert not tv_entity_on("sensor", "1.2", 20)
    assert not tv_entity_on("sensor", "unknown", 20)
    assert tv_entity_on("switch", "on", 20)
    assert not tv_entity_on("binary_sensor", "off", 20)
    assert not tv_entity_on("switch", None, 20)


def test_tv_dark() -> None:
    cfg = _cfg()
    assert cfg["tv_brightness"] == 1000
    assert tv_dark(cfg, 999, 30)
    assert not tv_dark(cfg, 5000, -5)
    # Without a brightness value: the sun
    assert tv_dark(cfg, None, 1)
    assert not tv_dark(cfg, None, 10)


def test_tv_wish_only_closes() -> None:
    cfg = _cfg(pos_tv=30)
    open_ = Wish(PRIO_SCHEDULE, "schedule", KIND_OPEN, 100, "day_open")
    closed = Wish(PRIO_SCHEDULE, "schedule", KIND_CLOSE, 0, "night_close")
    wish = tv_wish(cfg, True, open_)
    assert (wish.position, wish.reason, wish.kind) == (30, REASON_TV, KIND_CLOSE)
    # The evening drive closes further: no TV wish
    assert tv_wish(cfg, True, closed) is None
    assert tv_wish(cfg, False, open_) is None
    # Without an own TV position: the privacy position
    assert tv_wish(_cfg(), True, open_).position == _cfg()["pos_privacy"]


def test_tv_never_opens() -> None:
    cfg = _cfg(pos_tv=30)
    wish = tv_wish(cfg, True, Wish(PRIO_SCHEDULE, "schedule", KIND_OPEN, 100, "day_open"))
    situation = Situation(trigger=TRIGGER_TV, current_position=10)
    assert decide(cfg, situation, [wish]).blocked_by == BLOCK_DIRECTION


def test_waterdrop_lets_closing_through() -> None:
    cfg = _cfg(pos_rain=40)
    assert weather_wishes(cfg, False, True, wanted=0)[0].position == 0
    assert weather_wishes(cfg, False, True, wanted=100)[0].position == 40


async def test_tv_privacy(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(LUX, "5000")
    hass.states.async_set(TV, "off")
    await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30})],
    )
    # Bright: the TV alone does nothing
    await put(hass, TV, "playing")
    await confirm(hass, freezer)
    assert calls == []
    # Dark: down to the TV position
    await put(hass, LUX, "800")
    assert calls[-1].data["position"] == 30
    follow(hass, calls, 30)
    await hass.async_block_till_done()
    assert reason(hass) == "tv"
    # Brighter again: stays until the TV is off
    await put(hass, LUX, "1500")
    assert calls[-1].data["position"] == 30
    await put(hass, TV, "off")
    assert calls[-1].data["position"] == 100
    follow(hass, calls, 100)
    await hass.async_block_till_done()
    # TV on in the dark, then the evening drive closes as usual
    await put(hass, LUX, "500")
    await put(hass, TV, "on")
    await confirm(hass, freezer)
    assert calls[-1].data["position"] == 30
    follow(hass, calls, 30)
    await tick(hass, freezer, local(2026, 11, 25, 16, 0, 1))
    assert calls[-1].data["position"] == 0
    follow(hass, calls, 0)
    await hass.async_block_till_done()
    count = len(calls)
    # TV off at night: stays closed
    await put(hass, TV, "off")
    assert len(calls) == count


async def test_tv_power_sensor_and_lower_cover(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    calls = noon
    hass.states.async_set(LUX, "200")
    hass.states.async_set(POWER, "1.5")
    await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [POWER], "pos_tv": 30})],
    )
    await put(hass, POWER, "95")
    assert calls == []
    # The value changes all the time: on since the first value above the limit counts
    await put(hass, POWER, "96")
    await confirm(hass, freezer)
    assert calls[-1].data["position"] == 30
    follow(hass, calls, 30)
    await hass.async_block_till_done()
    await put(hass, POWER, "1.0")
    assert calls[-1].data["position"] == 100


async def test_tv_leaves_a_lower_cover(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(LUX, "200")
    hass.states.async_set(TV, "off")
    await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30})],
    )
    set_cover(hass, position=10)
    await hass.async_block_till_done()
    count = len(calls)
    await put(hass, TV, "on")
    assert len(calls) == count


async def test_tv_off_unavailable(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(LUX, "200")
    hass.states.async_set(TV, "off")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30})],
    )
    controller = next(iter(entry.runtime_data.controllers.values()))
    for state in ("unavailable", "off", "unavailable", "off", "unavailable"):
        await put(hass, TV, state)
        assert not controller.tv_active, state
    assert calls == []


async def test_tv_unavailable_keeps_last_state(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    calls = noon
    hass.states.async_set(LUX, "200")
    hass.states.async_set(TV, "off")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30})],
    )
    controller = next(iter(entry.runtime_data.controllers.values()))
    await put(hass, TV, "playing")
    assert not controller.tv_active
    await confirm(hass, freezer)
    assert controller.tv_active
    follow(hass, calls, 30)
    await hass.async_block_till_done()
    count = len(calls)
    # Short network loss while watching: the last known state (playing) counts
    await put(hass, TV, "unavailable")
    assert controller.tv_active
    assert len(calls) == count
    await put(hass, TV, "playing")
    # Switched off: off first, then it drops off the network, stays off
    await put(hass, TV, "off")
    assert not controller.tv_active
    assert calls[-1].data["position"] == 100
    follow(hass, calls, 100)
    await hass.async_block_till_done()
    count = len(calls)
    await put(hass, TV, "unavailable")
    assert not controller.tv_active
    assert len(calls) == count


async def test_tv_brief_playing_starts_nothing(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    """A TV that reconnects reports its old "playing" for a moment, then "off"."""
    calls = noon
    hass.states.async_set(LUX, "200")
    hass.states.async_set(TV, "unavailable")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30})],
    )
    controller = next(iter(entry.runtime_data.controllers.values()))
    await put(hass, TV, "playing")
    await confirm(hass, freezer, 20)
    await put(hass, TV, "off")
    await confirm(hass, freezer)
    assert not controller.tv_active
    assert calls == []


async def test_tv_unavailable_too_long_counts_as_off(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    """Playing, then gone from the network without "off": off after 10 minutes."""
    calls = noon
    hass.states.async_set(LUX, "200")
    hass.states.async_set(TV, "off")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30})],
    )
    controller = next(iter(entry.runtime_data.controllers.values()))
    await put(hass, TV, "playing")
    await confirm(hass, freezer)
    assert controller.tv_active
    follow(hass, calls, 30)
    await hass.async_block_till_done()
    await put(hass, TV, "unavailable")
    await confirm(hass, freezer, 9 * 60)
    assert controller.tv_active
    await confirm(hass, freezer, 2 * 60)
    assert not controller.tv_active
    assert calls[-1].data["position"] == 100


async def test_tv_privacy_kept_over_a_restart(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    """After a restart the TV integration may still be starting: the privacy stays."""
    calls = noon
    hass.states.async_set(LUX, "200")
    hass.states.async_set(TV, "off")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30})],
    )
    await put(hass, TV, "playing")
    await confirm(hass, freezer)
    follow(hass, calls, 30)
    await hass.async_block_till_done()
    count = len(calls)
    hass.states.async_set(TV, "unavailable")
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    controller = next(iter(entry.runtime_data.controllers.values()))
    assert controller.tv_active
    assert len(calls) == count
    # The TV reports again: off ends it
    await put(hass, TV, "off")
    assert not controller.tv_active
    assert calls[-1].data["position"] == 100


def _tv_decision(cfg, current: float, *, tv: bool, **wishes):
    built = build_wishes(cfg, trigger=TRIGGER_TV, current=current, tv=tv, **wishes)
    return decide(cfg, Situation(trigger=TRIGGER_TV, current_position=current), built)


def test_tv_start_never_lifts_for_another_function() -> None:
    cfg = _cfg(pos_tv=30, pos_ventilate=50, close_never_up=False, shading_only_down=False)
    # Open window: not up to the ventilation position
    window = _tv_decision(cfg, 20, tv=True, is_day=True, window=(50, "ventilate"))
    assert (window.source, window.blocked_by) == ("window", BLOCK_DIRECTION)
    # ... but down to it
    assert _tv_decision(cfg, 100, tv=True, is_day=True, window=(50, "ventilate")).drive
    # Shading further down than the TV position
    cfg = {**cfg, "pos_shading": 25}
    assert _tv_decision(cfg, 10, tv=True, is_day=True, shaded=True).blocked_by == BLOCK_DIRECTION
    # Evening position above the cover
    cfg = {**cfg, "pos_closed": 15}
    assert _tv_decision(cfg, 0, tv=True, is_day=False).blocked_by == BLOCK_DIRECTION


async def _tv_setup(hass: HomeAssistant, **settings):
    hass.states.async_set(LUX, "200")
    hass.states.async_set(TV, "off")
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "brightness_sensor": [LUX]},
        [cover_subentry(settings={"tv_entities": [TV], "pos_tv": 30, **settings})],
    )
    return next(iter(entry.runtime_data.controllers.values()))


async def test_tv_off_leaves_a_cover_closed_by_hand(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    calls = noon
    controller = await _tv_setup(hass)
    set_cover(hass, position=10, context=Context(user_id="user"))
    await hass.async_block_till_done()
    await put(hass, TV, "playing")
    await confirm(hass, freezer)
    assert controller.tv_active
    await put(hass, TV, "off")
    assert not controller.tv_active
    assert calls == []


async def test_tv_off_leaves_a_cover_closed_further_by_hand(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    calls = noon
    await _tv_setup(hass)
    await put(hass, TV, "playing")
    await confirm(hass, freezer)
    assert calls[-1].data["position"] == 30
    follow(hass, calls, 30)
    await hass.async_block_till_done()
    set_cover(hass, position=0, context=Context(user_id="user"))
    await hass.async_block_till_done()
    count = len(calls)
    await put(hass, TV, "off")
    assert len(calls) == count


async def test_tv_return_off_stays_down(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    calls = noon
    controller = await _tv_setup(hass, tv_return=False)
    await put(hass, TV, "playing")
    await confirm(hass, freezer)
    assert calls[-1].data["position"] == 30
    follow(hass, calls, 30)
    await hass.async_block_till_done()
    count = len(calls)
    await put(hass, TV, "off")
    assert not controller.tv_active
    assert len(calls) == count
    # The evening drive closes, the next morning opens as usual
    await tick(hass, freezer, local(2026, 11, 25, 16, 0, 1))
    assert calls[-1].data["position"] == 0
    follow(hass, calls, 0)
    await hass.async_block_till_done()
    # Past midnight first: its recalculation would drop a drive that is due in the same jump
    await tick(hass, freezer, local(2026, 11, 26, 3, 0))
    await tick(hass, freezer, controller.next_up + timedelta(seconds=1))
    assert calls[-1].data["position"] == 100


async def test_tv_off_makes_up_for_the_morning_drive(
    hass: HomeAssistant,
    noon,  # noqa: F811
    freezer,
) -> None:
    """Closed before the morning, TV on: the held back opening follows when the TV is off."""
    calls = noon
    set_cover(hass, position=0)
    freezer.move_to(local(2026, 11, 25, 4, 0))
    controller = await _tv_setup(hass)
    await put(hass, TV, "playing")
    await confirm(hass, freezer)
    assert controller.tv_active
    assert controller.next_up is not None
    await tick(hass, freezer, controller.next_up + timedelta(seconds=1))
    assert calls == []
    await put(hass, TV, "off")
    assert calls[-1].data["position"] == 100
