"""Overview page: websocket data and the panel."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import AsyncMock, patch

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.autoshutterscontrol import panel

from .helpers import (
    COVER,
    COVER2,
    cover_subentry,
    local,
    mock_cover_services,
    set_cover,
    setup_entry,
    setup_hass,
)


async def test_summary(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    # No frozen time: the access token of the websocket must stay valid
    await setup_hass(hass)
    hass.config.language = "de"
    set_cover(hass, position=100)
    set_cover(hass, COVER2, position=40)
    hass.states.async_set("sensor.brightness", "23000", {"unit_of_measurement": "lx"})
    hass.states.async_set("binary_sensor.rain", "off")
    mock_cover_services(hass)
    await setup_entry(
        hass,
        {
            "up_mode": "time",
            "brightness_sensor": "sensor.brightness",
            "rain_sensor": "binary_sensor.rain",
        },
        [
            cover_subentry(settings={"window_open_sensor": "binary_sensor.window"}),
            cover_subentry(COVER2, sub_id="sub_cover2"),
        ],
    )
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "autoshutterscontrol/summary"})
    msg = await client.receive_json()
    assert msg["success"], msg
    data = msg["result"]
    names = [c["name"] for c in data["covers"]]
    assert names == ["kitchen", "living_room"]
    # Installed version, shown at the bottom right of the linked sensors
    manifest = Path(__file__).parent.parent / "custom_components/autoshutterscontrol/manifest.json"
    assert data["version"] == json.loads(manifest.read_text())["version"]
    living = data["covers"][1]
    assert living["entity_id"] == COVER
    assert living["up_mode"] == "Zeit"
    assert living["down_mode"] == "Sonne"
    assert living["position"] == 100
    assert living["target"]
    assert living["next_up"] is not None
    entities = {(e["entity_id"], s["setting"]): e for e in data["entities"] for s in e["settings"]}
    # One row per entity
    ids = [e["entity_id"] for e in data["entities"]]
    assert len(ids) == len(set(ids))
    bright = entities[("sensor.brightness", "brightness_sensor")]
    assert bright["state"] == "23000"
    assert bright["unit"] == "lx"
    assert bright["used_by"][0] == ""  # global
    assert set(bright["used_by"][1:]) == {"kitchen", "living_room"}
    assert bright["setting_name"] != "brightness_sensor"  # translated
    window = entities[("binary_sensor.window", "window_open_sensor")]
    assert window["state"] is None  # missing entity
    assert window["used_by"] == ["living_room"]
    assert "sun_azimuth" in data["global"]
    assert data["global"]["switches"]["automatic"] is True
    # Global entities first
    users = [e["used_by"] for e in data["entities"]]
    assert users == sorted(users, key=lambda u: "" not in u)
    assert "" in users[0]
    # Already at the target: nothing was held back
    assert data["covers"][0]["blocked_by"] is None

    # In the language of the user (Home Assistant itself is German)
    await client.send_json_auto_id({"type": "autoshutterscontrol/summary", "language": "en"})
    msg = await client.receive_json()
    assert msg["success"], msg
    living = msg["result"]["covers"][1]
    assert living["up_mode"] == "Time"
    assert living["down_mode"] == "Sun"
    assert hass.config_entries.async_loaded_entries("autoshutterscontrol")[0].runtime_data.texts


async def test_panel_registered(hass: HomeAssistant, freezer) -> None:
    await setup_hass(hass)
    freezer.move_to(local(2026, 11, 25, 12, 0))
    set_cover(hass, position=100)
    hass.config.components.add("frontend")
    hass.http = AsyncMock()
    with (
        patch.object(panel.panel_custom, "async_register_panel", AsyncMock()) as register,
        patch.object(panel.frontend, "async_remove_panel") as remove,
        patch.object(panel.frontend, "add_extra_js_url"),
    ):
        entry = await setup_entry(hass, {})
        # Off by default: registered without sidebar entry (for the device link)
        assert register.call_count == 1
        assert register.call_args.kwargs["sidebar_title"] is None
        hass.config_entries.async_update_entry(entry, options={"settings": {"panel": True}})
        await hass.async_block_till_done()
        assert register.call_count == 2
        assert register.call_args.kwargs["sidebar_title"] == "AutoShuttersControl"
        assert register.call_args.kwargs["frontend_url_path"] == "autoshutterscontrol"
        assert register.call_args.kwargs["module_url"].startswith(
            "/autoshutterscontrol_static/summary-panel.js?v="
        )
        # Switched off in the options: hidden again
        hass.config_entries.async_update_entry(entry, options={"settings": {"panel": False}})
        await hass.async_block_till_done()
        assert remove.call_count == 2
        assert register.call_count == 3
        assert register.call_args.kwargs["sidebar_title"] is None
        await hass.config_entries.async_unload(entry.entry_id)
        assert remove.call_count == 3


async def test_summary_in_options(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    hass.config.language = "de"
    set_cover(hass, position=100)
    hass.states.async_set("sensor.brightness", "23000", {"unit_of_measurement": "lx"})
    mock_cover_services(hass)
    entry = await setup_entry(hass, {"brightness_sensor": "sensor.brightness"})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["menu_options"][0] == "summary"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "summary"}
    )
    assert result["step_id"] == "summary"
    placeholders = result["description_placeholders"]
    assert placeholders["covers"].startswith("**living_room**")
    assert "Position: 100 %" in placeholders["covers"]
    assert "Seitenleiste" in placeholders["panel"]
    assert "23000 lx" in placeholders["entities"]
    # The switch for the sidebar page is on this page now
    assert "panel" in result["data_schema"].schema
    result = await hass.config_entries.options.async_configure(result["flow_id"], {"panel": True})
    assert result["step_id"] == "init"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "save"}
    )
    assert entry.options["settings"]["panel"] is True


async def test_onboarding(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    """Welcome checklist: steps from the configuration, card seen, hide."""
    await setup_hass(hass)
    set_cover(hass, position=100)
    mock_cover_services(hass)
    await setup_entry(hass, {}, [cover_subentry()])
    client = await hass_ws_client(hass)

    async def summary(**extra):
        await client.send_json_auto_id({"type": "autoshutterscontrol/summary", **extra})
        msg = await client.receive_json()
        assert msg["success"], msg
        return msg["result"]["onboarding"]

    onboarding = await summary()
    assert onboarding["view"] == "open"
    assert onboarding["steps"] == {
        "covers": True,
        "sensors": False,
        "first_drive": False,
        "card": False,
        "windows": False,
    }
    assert onboarding["simulation_entity"].startswith("switch.")
    # The dashboard card asks with card: true
    assert (await summary(card=True))["steps"]["card"] is True
    assert (await summary())["steps"]["card"] is True
    # Later (folded to a link), open again, hide for good (administrators)
    for view in ("later", "open", "hidden"):
        await client.send_json_auto_id({"type": "autoshutterscontrol/onboarding", "view": view})
        assert (await client.receive_json())["success"]
        assert (await summary())["view"] == view
    await client.send_json_auto_id({"type": "autoshutterscontrol/onboarding", "view": "maybe"})
    assert not (await client.receive_json())["success"]


async def test_onboarding_from_configuration(hass: HomeAssistant, hass_ws_client) -> None:
    await setup_hass(hass)
    set_cover(hass, position=100)
    hass.states.async_set("sensor.brightness", "23000", {"unit_of_measurement": "lx"})
    mock_cover_services(hass)
    await setup_entry(
        hass,
        {"brightness_sensor": "sensor.brightness"},
        [cover_subentry(settings={"window_open_sensor": "binary_sensor.window"})],
    )
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "autoshutterscontrol/summary"})
    onboarding = (await client.receive_json())["result"]["onboarding"]
    assert onboarding["steps"]["sensors"] is True
    assert onboarding["steps"]["windows"] is True
    assert onboarding["view"] == "open"
    # Every step done: the checklist is gone by itself
    manager = hass.config_entries.async_loaded_entries("autoshutterscontrol")[0].runtime_data
    manager.onboarding_flag("card")
    next(iter(manager.controllers.values())).state["simulated"] = {"position": 0}
    await client.send_json_auto_id({"type": "autoshutterscontrol/summary"})
    onboarding = (await client.receive_json())["result"]["onboarding"]
    assert all(onboarding["steps"].values())
    assert onboarding["view"] == "hidden"


async def test_onboarding_restart(hass: HomeAssistant, hass_ws_client) -> None:
    """The button on the central device shows the checklist again, even when all is done."""
    from homeassistant.helpers import entity_registry as er

    await setup_hass(hass)
    set_cover(hass, position=100)
    hass.states.async_set("sensor.brightness", "23000", {"unit_of_measurement": "lx"})
    mock_cover_services(hass)
    entry = await setup_entry(
        hass,
        {"brightness_sensor": "sensor.brightness"},
        [cover_subentry(settings={"window_open_sensor": "binary_sensor.window"})],
    )
    manager = entry.runtime_data
    manager.onboarding_flag("card")
    next(iter(manager.controllers.values())).state["simulated"] = {"position": 0}
    client = await hass_ws_client(hass)

    async def view() -> str:
        await client.send_json_auto_id({"type": "autoshutterscontrol/summary"})
        return (await client.receive_json())["result"]["onboarding"]["view"]

    assert await view() == "hidden"
    button = er.async_get(hass).async_get_entity_id(
        "button", "autoshutterscontrol", f"{entry.entry_id}_global_onboarding"
    )
    await hass.services.async_call("button", "press", {"entity_id": button}, blocking=True)
    assert await view() == "open"
    notification = hass.states.get("persistent_notification.autoshutterscontrol_onboarding")
    assert notification is None or "/autoshutterscontrol" in notification.attributes["message"]
    # Later folds it, after that done steps hide it again
    await client.send_json_auto_id({"type": "autoshutterscontrol/onboarding", "view": "later"})
    assert (await client.receive_json())["success"]
    assert await view() == "hidden"
