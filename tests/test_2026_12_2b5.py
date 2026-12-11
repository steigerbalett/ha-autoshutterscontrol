"""2026.12.2-beta.5: tilted window = water protection half way."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
import pytest

from custom_components.autoshutterscontrol.engine.arbiter import rain_window_wish
from custom_components.autoshutterscontrol.engine.settings import BY_KEY

from .helpers import cover_subentry, setup_entry
from .test_2026_12_2b1 import TILT
from .test_stage4 import RAIN, TIME_MODE, WINDOW, noon, put, reason  # noqa: F401

DEFAULTS = {k: s.default for k, s in BY_KEY.items()}


@pytest.mark.parametrize(
    ("pos", "half", "wanted", "result"),
    [
        (0, True, None, 50),
        (0, True, 100, 50),
        (20, True, 100, 60),
        (0, False, 100, 0),
        (0, True, 0, 0),  # never opens a closed cover (night)
        (30, False, 10, 10),
    ],
)
def test_wish(pos: int, half: bool, wanted, result: int) -> None:
    cfg = {**DEFAULTS, "pos_rain_window": pos}
    assert rain_window_wish(cfg, True, False, half, wanted).position == result


@pytest.mark.parametrize(("tilted", "position"), [("half", 50), ("open", 0), ("closed", None)])
async def test_tilted(hass: HomeAssistant, noon, tilted: str, position) -> None:  # noqa: F811
    calls = noon
    hass.states.async_set(TILT, "on")
    await setup_entry(
        hass,
        {**TIME_MODE, "rain_sensor": RAIN, "pos_rain_window": 0, "rain_window_tilted": tilted},
        [
            cover_subentry(
                settings={
                    "window_open_sensor": WINDOW,
                    "window_tilted_sensor": TILT,
                    "ventilate_enabled": False,
                }
            )
        ],
    )
    await put(hass, RAIN, "on")
    if position is None:
        assert calls == []
    else:
        assert calls[-1].data["position"] == position
        assert reason(hass) == "rain_window"


async def test_header_bar(hass: HomeAssistant, noon, hass_ws_client) -> None:  # noqa: F811
    """Header values: weather, day type, winter, sun times; pause for minutes."""
    hass.states.async_set("sensor.temp", "4.5", {"unit_of_measurement": "°C"})
    hass.states.async_set("sensor.wind", "12", {"unit_of_measurement": "km/h"})
    hass.states.async_set(RAIN, "soon")
    await setup_entry(
        hass,
        {
            **TIME_MODE,
            "rain_sensor": RAIN,
            "wind_sensor": "sensor.wind",
            "outdoor_temperature_sensor": "sensor.temp",
            "winter_temp": 5,
        },
        [cover_subentry()],
    )
    manager = hass.config_entries.async_loaded_entries("autoshutterscontrol")[0].runtime_data
    head = manager.summary()["global"]
    assert head["weather"]["temperature"] == {
        "entity_id": "sensor.temp",
        "state": "4.5",
        "unit": "°C",
    }
    assert head["weather"]["rain"]["state"] == "soon"
    assert head["day"] == "workday"  # Wednesday
    assert head["winter"]["active"] is True  # 4.5 °C below 5 °C
    assert head["sun_times"]["rise"] < head["sun_times"]["set"]
    assert head["alt_profiles"] == []
    assert head["pause_until"] is None
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "autoshutterscontrol/pause", "minutes": 60})
    assert (await client.receive_json())["success"]
    assert manager.switches["pause"] is True
    assert manager.summary()["global"]["pause_until"]
    await hass.services.async_call(
        "switch",
        "turn_on",
        {"entity_id": manager._switch_entities()["holiday"]},
        blocking=True,
    )
    assert manager.summary()["global"]["day"] == "vacation"
