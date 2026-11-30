"""0.11.3: smart shading by the temperature of the day."""

from __future__ import annotations

from homeassistant.core import HomeAssistant

from custom_components.autoshutterscontrol.engine.shading import smart_heat

from .helpers import local, setup_entry
from .test_stage3 import (
    LUX,
    SHADING,
    TEMP,
    eid,
    noon as noon,  # noqa: F401
    state,
    tick,
)

HIGH = "sensor.forecast_high"
LOW = "sensor.forecast_low"
CFG = {"shading_smart_temp": 23.0, "shading_smart_low": 10.0, "shading_temp_hysteresis": 1.0}


def test_smart_heat() -> None:
    assert smart_heat(CFG, 24, None, None, False) is True  # warm now
    assert smart_heat(CFG, 22.5, None, None, False) is False
    assert smart_heat(CFG, 22.5, None, None, True) is True  # hysteresis while shading
    assert smart_heat(CFG, 15, 26, 12, False) is True  # hot day, warm night
    assert smart_heat(CFG, 15, 26, 5, False) is False  # cold night: sun warms first
    assert smart_heat(CFG, 15, 26, None, False) is True  # no minimum known
    assert smart_heat({**CFG, "shading_smart_low": None}, 15, 26, 5, False) is True
    assert smart_heat(CFG, 15, 20, 12, False) is False
    assert smart_heat(CFG, None, None, None, False) is None


async def test_smart_shading(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    state(hass, LUX, "50000")
    state(hass, TEMP, "20")
    state(hass, HIGH, "21")
    state(hass, LOW, "12")
    await setup_entry(
        hass,
        {
            **SHADING,
            "shading_delay_start": 0,
            "shading_strategy": "smart",
            "forecast_sensor": HIGH,
            "forecast_low_sensor": LOW,
        },
    )
    shading = eid(hass, "sensor", "shading_state")
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 1))
    assert calls == []  # 20 °C, only 21 °C forecast: the sun may warm the room
    assert hass.states.get(shading).attributes["smart_heat"] is False
    state(hass, HIGH, "26")
    state(hass, LOW, "5")
    await tick(hass, freezer, local(2026, 6, 17, 13, 1, 1))
    assert calls == []  # hot day but cold night
    state(hass, LOW, "12")
    await tick(hass, freezer, local(2026, 6, 17, 13, 2, 1))
    assert calls[-1].data["position"] == 30


async def test_smart_shading_by_outdoor_temperature(hass: HomeAssistant, noon, freezer) -> None:
    calls = noon
    state(hass, LUX, "50000")
    state(hass, TEMP, "20")
    await setup_entry(hass, {**SHADING, "shading_delay_start": 0, "shading_strategy": "smart"})
    await tick(hass, freezer, local(2026, 6, 17, 13, 0, 1))
    assert calls == []
    state(hass, TEMP, "23.5")
    await tick(hass, freezer, local(2026, 6, 17, 13, 1, 1))
    assert calls[-1].data["position"] == 30


def test_fhem_more_attributes() -> None:
    from datetime import time

    from custom_components.autoshutterscontrol.engine import fhem

    imp = fhem.convert(
        "defmod R dummy\nattr R ASC 1\nattr R ASC_Self_Defense_AbsentDelay 600\n"
        "attr R ASC_Shading_BetweenTheTime 09:00-13:00 14:00-18:30\n"
        "attr R ASC_WindowRec_PosAfterDayClosed lastManual\n"
    )
    assert imp.shutters["R"]["self_defense_delay"] == 10
    assert imp.shutters["R"]["shading_time_start"] in (time(9, 0), "09:00:00")
    assert imp.shutters["R"]["shading_time_end"] in (time(18, 30), "18:30:00")
    assert imp.shutters["R"]["window_close_return"] == "previous"
