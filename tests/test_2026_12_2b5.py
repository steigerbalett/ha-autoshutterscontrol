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
