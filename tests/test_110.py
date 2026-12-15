"""1.1.0: overview shows why the sun is not on the window, and the window direction."""

from __future__ import annotations

from dataclasses import replace

from homeassistant.core import HomeAssistant

from .helpers import cover_subentry
from .test_0110b4 import _setup


async def test_sun_off_window_reasons(hass: HomeAssistant) -> None:
    entry = await _setup(
        hass,
        {
            "shading_mode": "always",
            "shading_brightness_sensor": "sensor.brightness",
            "shading_azimuth_start": 87,
            "shading_azimuth_end": 297,
            "shading_elevation_min": 25,
            "shading_elevation_max": 80,
        },
        [cover_subentry()],
    )
    ctrl = entry.runtime_data.controllers["sub_cover"]
    inputs, configured = ctrl.shading_inputs(None)

    def why(**values):
        ctrl.shading_inputs = lambda now: (replace(inputs, **values), configured)
        info = ctrl.summary()["shading_info"]
        return info["sun_off"], info["sun_on_window"]

    # DLE's case: south, but only 16° high
    assert why(azimuth=182, elevation=16.4, hidden=False) == ("low", False)
    info = ctrl.summary()["shading_info"]
    assert (info["azimuth"], info["elevation"], info["elevation_min"]) == (182, 16.4, 25)
    assert why(azimuth=320, elevation=30, hidden=False) == ("direction", False)
    assert why(azimuth=200, elevation=85, hidden=False) == ("high", False)
    assert why(azimuth=200, elevation=30, hidden=True) == ("hidden", False)
    assert why(azimuth=None, elevation=None, hidden=False) == ("unknown", False)
    assert why(azimuth=200, elevation=30, hidden=False) == (None, True)


async def test_window_direction(hass: HomeAssistant) -> None:
    entry = await _setup(
        hass,
        {"shading_azimuth_start": 87, "shading_azimuth_end": 297},
        [cover_subentry(), cover_subentry("cover.kitchen", {"window_azimuth": 170}, sub_id="s2")],
    )
    controllers = entry.runtime_data.controllers
    assert controllers["sub_cover"].summary()["window_direction"] == {
        "azimuth": 192,
        "start": 87,
        "end": 297,
        "elevation_min": 25.0,
        "elevation_max": 90.0,
    }
    assert controllers["s2"].summary()["window_direction"]["azimuth"] == 170
