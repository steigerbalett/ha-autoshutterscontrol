"""2026.12.2-beta.3: DWD Precipitation as rain source (states dry / soon / rain)."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
import pytest

from custom_components.autoshutterscontrol.engine.protection import (
    RAIN,
    RAIN_SOON,
    RAIN_WINDOW,
    as_value,
)
from custom_components.autoshutterscontrol.engine.settings import BY_KEY
from custom_components.autoshutterscontrol.runtime.common import protection_raw

from .helpers import cover_subentry, setup_entry
from .test_stage4 import RAIN as RAIN_ENTITY, TIME_MODE, WINDOW, follow, noon, put, reason  # noqa: F401

DEFAULTS = {k: s.default for k, s in BY_KEY.items()}


def test_states() -> None:
    assert as_value("rain") is True
    assert as_value("dry") is False
    assert as_value("soon") == RAIN_SOON
    assert as_value("0.4") == 0.4


@pytest.mark.parametrize(
    ("soon", "window_soon", "rain", "window"),
    [(False, False, None, None), (True, False, True, None), (False, True, None, True)],
)
def test_soon(soon: bool, window_soon: bool, rain, window) -> None:
    cfg = {**DEFAULTS, "rain_soon": soon, "rain_window_soon": window_soon}
    for active in (False, True):
        assert protection_raw(cfg, RAIN, RAIN_SOON, None, None, active) is rain
        assert protection_raw(cfg, RAIN_WINDOW, RAIN_SOON, None, None, active) is window


async def test_dwd_status_rain_protection(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(RAIN_ENTITY, "dry")
    await setup_entry(
        hass,
        {**TIME_MODE, "rain_sensor": RAIN_ENTITY, "pos_rain": 30, "rain_window": False},
        [cover_subentry(settings={"rain_protection": True})],
    )
    await put(hass, RAIN_ENTITY, "soon")
    assert calls == []
    await put(hass, RAIN_ENTITY, "rain")
    assert calls[-1].data["position"] == 30
    assert reason(hass) == "rain"


async def test_dwd_soon_water_protection(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(RAIN_ENTITY, "dry")
    await setup_entry(
        hass,
        {**TIME_MODE, "rain_sensor": RAIN_ENTITY, "pos_rain_window": 10, "rain_window_soon": True},
        [cover_subentry(settings={"window_open_sensor": WINDOW, "ventilate_enabled": False})],
    )
    await put(hass, WINDOW, "on")
    assert calls == []
    await put(hass, RAIN_ENTITY, "soon")
    assert calls[-1].data["position"] == 10
    assert reason(hass) == "rain_window"
    follow(hass, calls, 10)
    count = len(calls)
    await put(hass, RAIN_ENTITY, "rain")
    assert len(calls) == count


async def test_dwd_intensity(hass: HomeAssistant, noon) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(RAIN_ENTITY, "0.0", {"unit_of_measurement": "mm/h"})
    await setup_entry(
        hass,
        {**TIME_MODE, "rain_sensor": RAIN_ENTITY, "pos_rain": 30, "rain_window": False},
        [cover_subentry(settings={"rain_protection": True})],
    )
    await put(hass, RAIN_ENTITY, "0.6")
    assert calls[-1].data["position"] == 30


async def test_header_water_and_brightness(hass: HomeAssistant, noon) -> None:  # noqa: F811
    """2026.12.2-beta.4: header shows water instead of rain, and the brightness."""
    hass.states.async_set(RAIN_ENTITY, "rain")
    hass.states.async_set("sensor.lux", "12345.4", {"unit_of_measurement": "lx"})
    hass.states.async_set("sensor.wm2", "100", {"unit_of_measurement": "W/m²"})
    await setup_entry(
        hass,
        {
            **TIME_MODE,
            "rain_sensor": RAIN_ENTITY,
            "brightness_sensor": ["sensor.lux", "sensor.wm2"],
        },
        [cover_subentry(settings={"window_open_sensor": WINDOW})],
    )
    manager = hass.config_entries.async_loaded_entries("autoshutterscontrol")[0].runtime_data
    head = manager.summary()["global"]
    assert "rain" not in head["protections"]
    assert head["protections"]["rain_window"] is False
    assert head["brightness"] == 12345
    rows = {r["key"]: r for s in manager.globals_summary() for r in s["rows"]}
    assert rows["rain_window"]["help"]
    assert "{" not in rows["rain_sensor"]["help"]
