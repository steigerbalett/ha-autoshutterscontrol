"""1.1.1-beta.5: closing threshold above the opening threshold without moving up and down."""

from __future__ import annotations

from datetime import time

from homeassistant.core import HomeAssistant

from custom_components.autoshutterscontrol.engine import fhem

from .helpers import local, setup_entry
from .test_stage2 import (
    LUX,
    eid,
    follow,
    minutes,
    night as night,  # noqa: F401
    tick,
)

SWAPPED = {
    "up_mode": "brightness",
    "down_mode": "brightness",
    "brightness_sensor": LUX,
    "brightness_up": 25,
    "brightness_down": 55,
    # Evening window starts while the morning window still runs
    "time_down_early_workday": time(6, 0),
}


async def _morning(hass, freezer, calls, block: int) -> None:
    hass.states.async_set(LUX, "10")
    await setup_entry(hass, {**SWAPPED, "brightness_reverse_block": block})
    await tick(hass, freezer, local(2026, 11, 25, 5, 10))
    hass.states.async_set(LUX, "30")
    await hass.async_block_till_done()
    await minutes(hass, freezer, local(2026, 11, 25, 5, 11), 2)
    assert calls[-1].data["position"] == 100
    follow(hass, calls, 100)


async def test_opposite_drive_locked(hass: HomeAssistant, night, freezer) -> None:
    calls = night
    await _morning(hass, freezer, calls, 120)
    # 30 lx is below the closing threshold 55 lx and the evening window is open
    await minutes(hass, freezer, local(2026, 11, 25, 6, 0), 70)
    assert len(calls) == 1
    assert hass.states.get(eid(hass, "binary_sensor", "is_day")).state == "on"
    # After the lock the evening rule applies again
    await minutes(hass, freezer, local(2026, 11, 25, 7, 12), 5)
    assert calls[-1].data["position"] == 0


async def test_without_lock_it_closes_at_once(hass: HomeAssistant, night, freezer) -> None:
    calls = night
    await _morning(hass, freezer, calls, 0)
    await minutes(hass, freezer, local(2026, 11, 25, 6, 0), 5)
    assert calls[-1].data["position"] == 0


THREESTATE = """
define Rollo_WZ dummy
attr Rollo_WZ ASC 1
attr Rollo_WZ ASC_WindowRec Fenster_WZ
attr Rollo_WZ ASC_WindowRec_subType threestate
define Rollo_K dummy
attr Rollo_K ASC 1
attr Rollo_K ASC_WindowRec Fenster_K
attr Rollo_K ASC_WindowRec_subType twostate
"""


def test_fhem_window_subtype() -> None:
    imp = fhem.convert(THREESTATE, loose=True)
    assert "ASC_WindowRec_subType" not in " ".join(imp.not_transferred)
    wz = imp.shutters["Rollo_WZ"]
    assert wz[fhem.WINDOW_SUBTYPE] == "threestate"
    # A binary sensor knows no tilted
    resolved, _ = fhem.resolve(wz, {"Fenster_WZ": "binary_sensor.fenster_wz"}, "cover")
    assert fhem.WINDOW_SUBTYPE not in resolved
    assert fhem.tilted_lost(wz, resolved)
    # A sensor with a state text keeps it
    resolved, _ = fhem.resolve(wz, {"Fenster_WZ": "sensor.fenster_wz"}, "cover")
    assert not fhem.tilted_lost(wz, resolved)
    # Two states: nothing lost
    k = imp.shutters["Rollo_K"]
    resolved, _ = fhem.resolve(k, {"Fenster_K": "binary_sensor.fenster_k"}, "cover")
    assert not fhem.tilted_lost(k, resolved)
