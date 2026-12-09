"""2026.12.2-beta.1: water protection options (trigger, tilted, lock-out)."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
import pytest

from custom_components.autoshutterscontrol.engine.arbiter import rain_window_wish
from custom_components.autoshutterscontrol.engine.settings import BY_KEY, rain_window_values

from .helpers import cover_subentry, local, setup_entry
from .test_stage4 import RAIN, TIME_MODE, WINDOW, follow, noon, put, reason, tick  # noqa: F401

TILT = "binary_sensor.tilt"
DEFAULTS = {k: s.default for k, s in BY_KEY.items()}


def test_defaults() -> None:
    assert DEFAULTS["rain_window_trigger"] == "rain_start"
    assert DEFAULTS["rain_window_tilted"] == "open"
    assert DEFAULTS["rain_window_lockout"] == "lockout"
    assert DEFAULTS["rain_window_lockout_min"] == 20
    assert "rain_window_states" not in BY_KEY
    assert "rain_window_over_lockout" not in BY_KEY


def test_wish_lockout() -> None:
    cfg = {**DEFAULTS, "pos_rain_window": 0}
    assert rain_window_wish(cfg, True, lockout=True) is None
    cfg["rain_window_lockout"] = "limited"
    assert rain_window_wish(cfg, True, lockout=True).position == 20
    cfg["pos_rain_window"] = 30
    assert rain_window_wish(cfg, True, lockout=True).position == 30
    cfg["pos_rain_window"] = 0
    assert rain_window_wish(cfg, True, lockout=False).position == 0


def test_migration_values() -> None:
    assert rain_window_values({"x": 1}) is None
    assert rain_window_values(
        {"rain_window_states": ["open"], "rain_window_over_lockout": True}
    ) == {
        "rain_window_tilted": "closed",
        "rain_window_lockout": "limited",
    }
    assert rain_window_values({"rain_window_states": ["open", "tilted"]}) == {}
    assert rain_window_values({"rain_window_over_lockout": False}) == {}


async def _setup(hass: HomeAssistant, settings: dict | None = None, cover: dict | None = None):
    await setup_entry(
        hass,
        {**TIME_MODE, "rain_sensor": RAIN, "pos_rain_window": 10, **(settings or {})},
        [
            cover_subentry(
                settings={
                    "window_open_sensor": WINDOW,
                    "window_tilted_sensor": TILT,
                    "ventilate_enabled": False,
                    **(cover or {}),
                }
            )
        ],
    )


async def test_rain_start_window_open(hass: HomeAssistant, noon, freezer) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(TILT, "off")
    await _setup(hass)
    await put(hass, WINDOW, "on")
    assert calls == []
    await put(hass, RAIN, "on")
    assert calls[-1].data["position"] == 10
    assert reason(hass) == "rain_window"
    follow(hass, calls, 10)
    await put(hass, WINDOW, "off")
    assert calls[-1].data["position"] == 100
    follow(hass, calls, 100)
    count = len(calls)
    # Opened again while it still rains: on purpose, no drive
    await put(hass, WINDOW, "on")
    assert len(calls) == count
    # Next rain (after the end delay) with the window open drives again
    await put(hass, RAIN, "off")
    await tick(hass, freezer, local(2026, 11, 25, 12, 16))
    await put(hass, RAIN, "on")
    assert calls[-1].data["position"] == 10


async def test_rain_start_window_opened_later(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(TILT, "off")
    await _setup(hass)
    await put(hass, RAIN, "on")
    await put(hass, WINDOW, "on")
    assert calls == []


async def test_always_window_opened_later(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(TILT, "off")
    await _setup(hass, {"rain_window_trigger": "always"})
    await put(hass, RAIN, "on")
    await put(hass, WINDOW, "on")
    assert calls[-1].data["position"] == 10


@pytest.mark.parametrize(("tilted", "drives"), [("open", True), ("closed", False)])
async def test_tilted(hass: HomeAssistant, noon, tilted: str, drives: bool) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(TILT, "on")
    await _setup(hass, {"rain_window_tilted": tilted})
    await put(hass, RAIN, "on")
    assert bool(calls) is drives


@pytest.mark.parametrize(("mode", "position"), [("lockout", None), ("limited", 25)])
async def test_lockout(hass: HomeAssistant, noon, mode: str, position) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(TILT, "off")
    await _setup(
        hass,
        {"rain_window_lockout": mode, "rain_window_lockout_min": 25, "pos_rain_window": 0},
        {"lockout": "soft"},
    )
    await put(hass, WINDOW, "on")
    await put(hass, RAIN, "on")
    if position is None:
        assert calls == []
    else:
        assert calls[-1].data["position"] == position
        assert reason(hass) == "rain_window"


def test_backup_old_keys() -> None:
    from custom_components.autoshutterscontrol.engine.backup import settings_from

    skipped: list[str] = []
    out = settings_from(
        {"rain_window_states": ["open"], "rain_window_over_lockout": True}, "global", "g", skipped
    )
    assert skipped == []
    assert out == {"rain_window_tilted": "closed", "rain_window_lockout": "limited"}
