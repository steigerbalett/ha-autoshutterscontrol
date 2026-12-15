"""2026.12.3b9: icons, room tiles, timeline, "Why?" and the sun compass of the overview."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
import json
import os
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.helpers import area_registry as ar, entity_registry as er
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from custom_components.autoshutterscontrol.engine.sunpath import SunPoint, sun_periods

from .helpers import (
    COVER,
    COVER2,
    cover_subentry,
    mock_cover_services,
    set_cover,
    setup_entry,
    setup_hass,
)

ROOT = Path(__file__).parent.parent / "custom_components" / "autoshutterscontrol"


def test_icons_cover_all_states() -> None:
    """Every state of the reason, block, window and shading sensors has an icon."""
    icons = json.loads((ROOT / "icons.json").read_text("utf-8"))["entity"]
    texts = json.loads((ROOT / "translations" / "en.json").read_text("utf-8"))["entity"]
    for key in ("last_reason", "blocked_by", "window_state", "shading_state", "house_status"):
        states = set(texts["sensor"][key]["state"])
        assert states <= set(icons["sensor"][key]["state"]), key
    # Every entity of the translations has an icon, and no icon is left over
    assert {(p, k) for p in icons for k in icons[p]} == {(p, k) for p in texts for k in texts[p]}
    services = json.loads((ROOT / "icons.json").read_text("utf-8"))["services"]
    assert {"drive", "recalculate", "set_lock"} <= set(services)


def test_sun_periods() -> None:
    """Sun on the window from the azimuth and elevation limits, also at the end of the day."""
    cfg = {
        "shading_azimuth_start": 90,
        "shading_azimuth_end": 180,
        "shading_elevation_min": 10,
        "shading_elevation_max": 60,
    }
    start = datetime(2026, 6, 1, tzinfo=UTC)
    step = timedelta(minutes=10)
    path = [
        SunPoint(start, 80, 20),
        SunPoint(start + step, 100, 20),
        SunPoint(start + 2 * step, 120, 70),
        SunPoint(start + 3 * step, 150, 30),
        SunPoint(start + 4 * step, 170, 30),
    ]
    assert sun_periods(cfg, path) == [
        (start + step, start + 2 * step),
        (start + 3 * step, start + 5 * step),
    ]
    assert sun_periods(cfg, [SunPoint(start, 120, -5)]) == []


async def test_summary_why_timeline_area(
    hass: HomeAssistant, hass_ws_client: WebSocketGenerator
) -> None:
    await setup_hass(hass)
    living = ar.async_get(hass).async_create("Wohnzimmer")
    er.async_get(hass).async_get_or_create(
        "cover", "test", "c1", suggested_object_id=COVER.split(".")[1]
    )
    er.async_get(hass).async_update_entity(COVER, area_id=living.id)
    set_cover(hass, position=100)
    set_cover(hass, COVER2, position=40)
    hass.states.async_set("sensor.brightness", "23000", {"unit_of_measurement": "lx"})
    mock_cover_services(hass)
    await setup_entry(
        hass,
        {
            "brightness_sensor": "sensor.brightness",
            "shading_brightness_sensor": "sensor.brightness",
        },
        [
            cover_subentry(
                settings={
                    "shading_azimuth_start": 90,
                    "shading_azimuth_end": 270,
                    "shading_elevation_min": 0,
                    "shading_mode": "always",
                }
            ),
            cover_subentry(COVER2, sub_id="sub_cover2", settings={"shading_mode": "off"}),
        ],
    )
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": "autoshutterscontrol/summary", "language": "de"})
    data = (await client.receive_json())["result"]
    g = data["global"]
    assert g["sun_path"] and all(p["el"] > -1 for p in g["sun_path"])
    assert g["icons"]["protections"]["frost"] == "mdi:snowflake"
    assert g["icons"]["house"].startswith("mdi:")
    covers = {c["entity_id"]: c for c in data["covers"]}
    first = covers[COVER]
    assert first["area"] == "Wohnzimmer"
    assert covers[COVER2]["area"] is None
    tl = first["timeline"]
    assert tl["up"] and tl["down"]
    # Brilon, south side from 90 to 270 degrees: sun on the window around noon
    assert tl["sun"]
    assert covers[COVER2]["timeline"]["sun"] == []
    why = first["why"]
    assert why["wishes"] == sorted(why["wishes"], key=lambda w: w["priority"])
    assert sum(w["winner"] for w in why["wishes"]) <= 1
    for wish in why["wishes"]:
        assert wish["reason"] and wish["icon"].startswith("mdi:")
    assert first["window_direction"]["elevation_max"] == first["shading_info"]["elevation_max"]
    assert first["icons"]["window"].startswith("mdi:")
    if path := os.environ.get("ASC_DUMP_SUMMARY"):
        Path(path).write_text(json.dumps(data, indent=1), "utf-8")
    assert date.fromisoformat(tl["up"][:10])
