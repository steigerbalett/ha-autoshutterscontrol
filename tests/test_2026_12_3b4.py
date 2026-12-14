"""2026.12.3-beta.4: review findings (panel escaping, lockout action, admin, FHEM executor)."""

from __future__ import annotations

from pathlib import Path
import threading

from homeassistant.core import HomeAssistant
from homeassistant.helpers.script import SCRIPT_MODE_PARALLEL, SCRIPT_MODE_QUEUED
import pytest
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.autoshutterscontrol import fhem_entities
from custom_components.autoshutterscontrol.engine import fhem

from .helpers import COVER, cover_subentry, set_cover, setup_entry, setup_hass
from .test_stage4 import TIME_MODE, WINDOW, noon, put  # noqa: F401

COMPONENT = Path(__file__).parent.parent / "custom_components" / "autoshutterscontrol"


async def _ws(client, **msg):
    await client.send_json_auto_id(msg)
    return await client.receive_json()


def test_panel_escapes_unit() -> None:
    """unit_of_measurement is an entity attribute: escaped before it goes into innerHTML."""
    js = (COMPONENT / "www" / "summary-panel.js").read_text("utf-8")
    assert "` ${esc(r.unit)}`" in js
    assert "` ${r.unit}`" not in js


async def test_lockout_action_runs(hass: HomeAssistant, noon) -> None:  # noqa: F811
    seen = async_mock_service(hass, "test", "lockout")
    action = [{"action": "test.lockout", "data": {"locked": "{{ locked }}"}}]
    await setup_entry(
        hass,
        TIME_MODE,
        [
            cover_subentry(
                settings={"window_open_sensor": WINDOW, "lockout": "hard", "action_lockout": action}
            )
        ],
    )
    await put(hass, WINDOW, "on")
    assert [c.data["locked"] for c in seen] == [True]
    await put(hass, WINDOW, "off")
    assert [c.data["locked"] for c in seen] == [True, False]


@pytest.mark.parametrize(
    "msg",
    [
        {"type": "autoshutterscontrol/editor/data"},
        {"type": "autoshutterscontrol/editor/level_data", "level": "global"},
    ],
)
async def test_editor_data_admin_only(
    hass: HomeAssistant, hass_ws_client, hass_admin_user, msg
) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    await setup_entry(hass, {}, [cover_subentry()])
    client = await hass_ws_client(hass)
    assert (await _ws(client, **msg))["success"]
    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    assert (await _ws(client, **msg))["error"]["code"] == "unauthorized"


async def test_fhem_matching_in_executor(hass: HomeAssistant, monkeypatch) -> None:
    threads: list[threading.Thread] = []
    original = fhem.suggest_all

    def spy(*args):
        threads.append(threading.current_thread())
        return original(*args)

    monkeypatch.setattr(fhem_entities, "suggest_all", spy)
    hass.states.async_set("binary_sensor.fenster_kueche", "off", {"device_class": "window"})
    hass.states.async_set("sensor.fenster_kueche_batterie", "90", {"device_class": "battery"})
    result = await fhem_entities.async_suggest(
        hass, [("Fenster_Kueche", {"window_open_sensor"}), ("nichts", ())]
    )
    assert result == {"Fenster_Kueche": "binary_sensor.fenster_kueche", "nichts": None}
    assert threads and threads[0] is not threading.main_thread()
    assert await fhem_entities.async_suggest(hass, []) == {}


async def test_lockout_action_queued(hass: HomeAssistant, noon) -> None:  # noqa: F811
    """Lock and unlock run one after the other, the other actions in parallel."""
    action = [{"action": "test.lockout", "data": {"locked": "{{ locked }}"}}]
    entry = await setup_entry(
        hass,
        {**TIME_MODE, "action_drive": action},
        [
            cover_subentry(
                settings={"window_open_sensor": WINDOW, "lockout": "hard", "action_lockout": action}
            )
        ],
    )
    controller = next(iter(entry.runtime_data.controllers.values()))
    assert controller._actions["lockout"].script_mode == SCRIPT_MODE_QUEUED
    assert controller._actions["drive"].script_mode == SCRIPT_MODE_PARALLEL


async def test_actions_stop_on_unload(hass: HomeAssistant, noon) -> None:  # noqa: F811
    action = [{"delay": {"minutes": 30}}]
    entry = await setup_entry(
        hass,
        TIME_MODE,
        [
            cover_subentry(
                settings={"window_open_sensor": WINDOW, "lockout": "hard", "action_lockout": action}
            )
        ],
    )
    await put(hass, WINDOW, "on")
    controller = next(iter(entry.runtime_data.controllers.values()))
    script = controller._actions["lockout"]
    assert script.is_running
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert not script.is_running
