"""1.1.0b4: overview details, tab Global, card found on a dashboard, FHEM update of covers."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.autoshutterscontrol import panel

from .helpers import (
    COVER,
    COVER2,
    cover_subentry,
    mock_cover_services,
    set_cover,
    setup_entry,
    setup_hass,
)


async def _setup(hass: HomeAssistant, global_settings=None, covers=None):
    await setup_hass(hass)
    set_cover(hass, position=100)
    set_cover(hass, COVER2, position=40)
    hass.states.async_set("sensor.brightness", "23000", {"unit_of_measurement": "lx"})
    mock_cover_services(hass)
    return await setup_entry(
        hass,
        global_settings
        if global_settings is not None
        else {
            "up_mode": "brightness",
            "down_mode": "brightness_elevation",
            "brightness_up": 800,
            "brightness_down": 120,
            "brightness_sensor": "sensor.brightness",
            "shading_brightness_sensor": "sensor.brightness",
        },
        covers
        if covers is not None
        else [
            cover_subentry(),
            cover_subentry(COVER2, sub_id="sub_cover2", settings={"up_mode": "time"}),
        ],
    )


async def _ws(client, **msg):
    await client.send_json_auto_id(msg)
    return await client.receive_json()


async def test_light_limits_and_combined_entities(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    await _setup(hass)
    client = await hass_ws_client(hass)
    data = (await _ws(client, type="autoshutterscontrol/summary"))["result"]
    by_entity = {c["entity_id"]: c for c in data["covers"]}
    living = by_entity[COVER]
    assert living["up_light"] == {"lux": 800}
    assert living["down_light"]["lux"] == 120
    assert "elevation" in living["down_light"]
    assert by_entity[COVER2]["up_light"] is None
    # The brightness sensor of two settings: one row
    rows = [e for e in data["entities"] if e["entity_id"] == "sensor.brightness"]
    assert len(rows) == 1
    assert {s["setting"] for s in rows[0]["settings"]} == {
        "brightness_sensor",
        "shading_brightness_sensor",
    }
    assert rows[0]["used_by"][0] == ""


async def test_globals(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    await _setup(hass)
    client = await hass_ws_client(hass)
    msg = await _ws(client, type="autoshutterscontrol/globals", language="de")
    assert msg["success"], msg
    sections = {s["section"]: s for s in msg["result"]["sections"]}
    assert sections["schedule"]["title"] == "Zeitplan"
    rows = {r["key"]: r for s in sections.values() for r in s["rows"]}
    assert rows["brightness_up"]["value"] == 800
    assert rows["brightness_up"]["own"] is True
    assert rows["up_mode"]["text"] == "Helligkeit"
    assert rows["pos_open"]["own"] is False
    assert rows["brightness_sensor"]["text"][0]["entity_id"] == "sensor.brightness"
    assert rows["time_up_early_workday"]["value"] == "05:00"


async def test_globals_for_every_user(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, hass_admin_user
) -> None:
    await _setup(hass)
    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    msg = await _ws(client, type="autoshutterscontrol/globals")
    assert msg["success"], msg


class _Dashboard:
    def __init__(self, config) -> None:
        self.config = config

    async def async_load(self, force: bool):
        if self.config is None:
            raise ValueError("no config")
        return self.config


async def test_card_found_on_dashboard(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    from homeassistant.components.lovelace.const import LOVELACE_DATA  # noqa: PLC0415

    entry = await _setup(hass)
    client = await hass_ws_client(hass)
    manager = entry.runtime_data

    class _Data:
        dashboards = {None: _Dashboard(None), "a": _Dashboard({"views": [{"cards": []}]})}

    hass.data[LOVELACE_DATA] = _Data()
    await _ws(client, type="autoshutterscontrol/summary")
    assert manager.onboarding()["steps"]["card"] is False
    _Data.dashboards["b"] = _Dashboard(
        {"views": [{"sections": [{"cards": [{"type": "custom:autoshutterscontrol-card"}]}]}]}
    )
    data = (await _ws(client, type="autoshutterscontrol/summary"))["result"]
    assert data["onboarding"]["steps"]["card"] is True
    assert panel._has_card([{"type": "custom:autoshutterscontrol-cover-card"}])


GLOBAL_CFG = """define ASC_Dev AutoShuttersControl
attr ASC_Dev ASC_brightnessDriveUpDown 800:500
attr Rollo_Living_Room ASC 1
attr Rollo_Living_Room ASC_Up brightness
attr Rollo_Kitchen ASC 1
attr Rollo_Kitchen ASC_Up brightness
"""


async def test_fhem_update_existing_inherits_global(hass: HomeAssistant) -> None:
    entry = await _setup(
        hass,
        {},
        [
            cover_subentry(settings={"up_mode": "time", "pos_sleep": 20}),
            cover_subentry(COVER2, sub_id="sub_cover2", settings={"up_mode": "astro"}),
        ],
    )
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "fhem_import"}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"fhem_cfg": GLOBAL_CFG}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"Rollo_Living_Room": COVER, "Rollo_Kitchen": COVER2}
    )
    assert result["step_id"] == "fhem_done"
    # Values the covers inherit from the new global settings are listed per cover
    assert result["description_placeholders"]["inherited"] != "–"
    # Covers that are already set up are updated by default
    result = await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["settings"]["up_mode"] == "brightness"
    assert entry.options["settings"]["brightness_up"] == 800
    # The old own values give way to the global ones from FHEM
    assert entry.subentries["sub_cover"].data["settings"] == {"pos_sleep": 20}
    assert entry.subentries["sub_cover2"].data["settings"] == {}


async def test_overview_details(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    hass.states.async_set("binary_sensor.window", "on")
    hass.states.async_set("person.anna", "home", {"friendly_name": "Anna"})
    await _setup(
        hass,
        {
            "shading_mode": "always",
            "shading_brightness_sensor": "sensor.brightness",
            "residents_house": ["person.anna"],
        },
        [cover_subentry(settings={"window_open_sensor": ["binary_sensor.window"]})],
    )
    client = await hass_ws_client(hass)
    data = (await _ws(client, type="autoshutterscontrol/summary"))["result"]
    cover = data["covers"][0]
    assert cover["shading_info"]["brightness"] == 23000
    assert cover["shading_info"]["limit"] is not None
    assert isinstance(cover["shading_info"]["sun_on_window"], bool)
    assert cover["window_since"] is not None
    assert [e["entity_id"] for e in cover["residents_sources"]] == ["person.anna"]
    assert cover["position_changed"] is not None
    assert cover["entities"]["lock"].startswith("select.")
    assert [o["value"] for o in data["global"]["lock_options"]][0] == "none"


async def test_edit_global_and_profile(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    from .helpers import profile_subentry  # noqa: PLC0415

    entry = await _setup(
        hass,
        {"pos_closed": 10},
        [profile_subentry("Süd", {"pos_shading": 30}), cover_subentry(profile="sub_profile")],
    )
    client = await hass_ws_client(hass)
    msg = await _ws(client, type="autoshutterscontrol/editor/level_data", level="global")
    data = msg["result"]
    assert data["settings"] == {"pos_closed": 10}
    assert data["inherited"]["pos_closed"][1] == "default"
    assert "panel" in {f["key"] for f in data["fields"]}
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/level_update",
        level="global",
        set={"pos_open": 90},
        clear=["pos_closed"],
    )
    assert msg["success"], msg
    await hass.async_block_till_done()
    assert entry.options["settings"] == {"pos_open": 90}
    # Profile
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/level_data",
        level="profile",
        profile_id="sub_profile",
    )
    assert msg["result"]["title"] == "Süd"
    assert msg["result"]["inherited"]["pos_open"] == [90, "global"]
    msg = await _ws(
        client,
        type="autoshutterscontrol/editor/level_update",
        level="profile",
        profile_id="sub_profile",
        set={"pos_sleep": 20},
        title="Südseite",
    )
    assert msg["success"], msg
    await hass.async_block_till_done()
    profile = entry.subentries["sub_profile"]
    assert profile.title == "Südseite"
    assert profile.data["settings"] == {"pos_shading": 30, "pos_sleep": 20}
    # Errors: unknown profile, a cover-only field, a name for the global settings
    msg = await _ws(
        client, type="autoshutterscontrol/editor/level_data", level="profile", profile_id="x"
    )
    assert msg["error"]["code"] == "not_found"
    msg = await _ws(
        client, type="autoshutterscontrol/editor/level_update", level="global", set={"invert": True}
    )
    assert msg["error"]["code"] == "invalid_format"
    msg = await _ws(
        client, type="autoshutterscontrol/editor/level_update", level="global", title="x"
    )
    assert msg["error"]["code"] == "invalid_format"
    msg = await _ws(client, type="autoshutterscontrol/editor/data")
    assert msg["result"]["profiles"][0]["covers"] == 1


async def test_edit_global_admin_only(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator, hass_admin_user
) -> None:
    await _setup(hass)
    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    msg = await _ws(
        client, type="autoshutterscontrol/editor/level_update", level="global", set={"pos_open": 90}
    )
    assert msg["error"]["code"] == "unauthorized"
