"""2026.12.4b1: the overview page gets the easy or expert view for its default view."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.typing import WebSocketGenerator

from .helpers import mock_cover_services, set_cover, setup_entry, setup_hass

PANEL = (
    Path(__file__).parent.parent
    / "custom_components"
    / "autoshutterscontrol"
    / "www"
    / "summary-panel.js"
)


async def _view(hass: HomeAssistant, client) -> str:
    await client.send_json_auto_id({"type": "autoshutterscontrol/summary", "language": "en"})
    return (await client.receive_json())["result"]["global"]["view"]


async def test_summary_view_easy(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    await setup_hass(hass)
    set_cover(hass, position=100)
    mock_cover_services(hass)
    await setup_entry(hass, {})
    assert await _view(hass, await hass_ws_client(hass)) == "easy"


async def test_summary_view_expert(hass: HomeAssistant, hass_ws_client: WebSocketGenerator) -> None:
    await setup_hass(hass)
    set_cover(hass, position=100)
    mock_cover_services(hass)
    await setup_entry(hass, {"view_mode": "expert"})
    assert await _view(hass, await hass_ws_client(hass)) == "expert"


def test_panel_keeps_its_view_apart_from_the_editor() -> None:
    """Tiles/table must not be stored under the key of the editor's easy/expert view."""
    text = PANEL.read_text("utf-8")
    assert 'const VIEW_KEY = "autoshutterscontrol-overview-view"' in text
    assert 'const EDIT_VIEW_KEY = "autoshutterscontrol-view"' in text
    # Only the button Easy/Expert view writes the editor's key, tiles/table never do
    assert text.count("saveSetting(EDIT_VIEW_KEY") == 1
    assert "saveSetting(VIEW_KEY, el.value)" in text
    start = text.index('closest("#toggle_mode")')
    assert text.index("saveSetting(EDIT_VIEW_KEY") - start < 300
