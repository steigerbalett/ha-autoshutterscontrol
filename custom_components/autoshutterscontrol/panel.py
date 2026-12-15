"""Overview page in the sidebar (as the ASC Configuration and Information Summary in FHEM)."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.loader import async_get_integration
import voluptuous as vol

from .const import DOMAIN
from .runtime import ONBOARDING_VIEWS

URL_PATH = DOMAIN
STATIC_URL = f"/{DOMAIN}_static"
ELEMENT = "asc-summary-panel"
_STATIC_DONE = f"{DOMAIN}_static_done"
_PANEL_ON = f"{DOMAIN}_panel_on"
_CARD_DONE = f"{DOMAIN}_card_done"
CARD_FILE = "asc-card.js"
WWW = Path(__file__).parent / "www"
WS_SUMMARY = f"{DOMAIN}/summary"
WS_ONBOARDING = f"{DOMAIN}/onboarding"
WS_GLOBALS = f"{DOMAIN}/globals"
WS_PAUSE = f"{DOMAIN}/pause"
CARD_TYPES = (f"custom:{DOMAIN}-card", f"custom:{DOMAIN}-cover-card")


@callback
def async_setup_websocket(hass: HomeAssistant) -> None:
    """Register the websocket command of the page."""
    websocket_api.async_register_command(hass, ws_summary)
    websocket_api.async_register_command(hass, ws_onboarding)
    websocket_api.async_register_command(hass, ws_globals)
    websocket_api.async_register_command(hass, ws_pause)


def _has_card(config: Any) -> bool:
    """A card of this integration somewhere in a dashboard configuration."""
    if isinstance(config, dict):
        if config.get("type") in CARD_TYPES:
            return True
        return any(_has_card(v) for v in config.values())
    if isinstance(config, list):
        return any(_has_card(v) for v in config)
    return False


async def async_card_on_dashboard(hass: HomeAssistant) -> bool:
    """True if one of the dashboards contains the card (also before it was shown)."""
    try:
        from homeassistant.components.lovelace.const import LOVELACE_DATA  # noqa: PLC0415
    except ImportError:
        return False
    data = hass.data.get(LOVELACE_DATA)
    if data is None:
        return False
    for dashboard in list(data.dashboards.values()):
        try:
            config = await dashboard.async_load(False)
        except Exception:  # noqa: BLE001 - empty or auto-generated dashboard
            continue
        if _has_card(config):
            return True
    return False


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_SUMMARY,
        vol.Optional("language"): str,
        vol.Optional("card"): bool,
    }
)
@websocket_api.async_response
async def ws_summary(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Everything the overview shows, in the language of the user."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "AutoShuttersControl is not loaded")
        return
    manager = entries[0].runtime_data
    if msg.get("card"):
        # The dashboard card asks: one step of the welcome checklist is done
        manager.onboarding_flag("card")
    elif not manager.onboarding()["steps"]["card"] and await async_card_on_dashboard(hass):
        # The card is on a dashboard that was not opened since
        manager.onboarding_flag("card")
    texts = await manager.async_texts(msg.get("language"))
    await manager.async_load_icons()
    result = manager.summary(texts)
    # Shown at the bottom right of the overview
    result["version"] = str((await async_get_integration(hass, DOMAIN)).version or "")
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {vol.Required("type"): WS_ONBOARDING, vol.Required("view"): vol.In(ONBOARDING_VIEWS)}
)
@websocket_api.require_admin
@callback
def ws_onboarding(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Show the welcome checklist, fold it for later or hide it for good."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "AutoShuttersControl is not loaded")
        return
    entries[0].runtime_data.onboarding_flag("view", msg["view"])
    connection.send_result(msg["id"], {})


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_PAUSE,
        vol.Required("minutes"): vol.All(vol.Coerce(int), vol.Range(min=1, max=24 * 60)),
    }
)
@websocket_api.require_admin
@callback
def ws_pause(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Global pause for a number of minutes (quick choice on the overview page)."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "AutoShuttersControl is not loaded")
        return
    entries[0].runtime_data.pause_for(msg["minutes"])
    connection.send_result(msg["id"], {})


@websocket_api.websocket_command({vol.Required("type"): WS_GLOBALS, vol.Optional("language"): str})
@websocket_api.async_response
async def ws_globals(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """The global settings by page (tab *Global* of the overview page)."""
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "AutoShuttersControl is not loaded")
        return
    manager = entries[0].runtime_data
    texts = await manager.async_texts(msg.get("language"))
    connection.send_result(msg["id"], {"sections": manager.globals_summary(texts)})


def _digest() -> str:
    """Short hash over the frontend files (blocking, run in the executor)."""
    digest = hashlib.sha256()
    for file in sorted(WWW.glob("*.js")):
        digest.update(file.read_bytes())
    return digest.hexdigest()[:10]


async def _async_static(hass: HomeAssistant) -> str:
    """Serve the files of the page and the card (once); return the cache key.

    The browser keeps the files (cache headers): every address carries the
    version and a hash of the files, so a new version is loaded at once.
    """
    if not hass.data.get(_STATIC_DONE):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(STATIC_URL, str(WWW), cache_headers=True)]
        )
        version = (await async_get_integration(hass, DOMAIN)).version
        digest = await hass.async_add_executor_job(_digest)
        hass.data[_STATIC_DONE] = f"{version}-{digest}"
    return hass.data[_STATIC_DONE]


async def async_setup_card(hass: HomeAssistant) -> None:
    """Load the dashboard cards on every page of the frontend."""
    if "frontend" not in hass.config.components or hass.data.get(_CARD_DONE):
        return
    key = await _async_static(hass)
    frontend.add_extra_js_url(hass, f"{STATIC_URL}/{CARD_FILE}?v={key}")
    hass.data[_CARD_DONE] = True


async def async_update_panel(hass: HomeAssistant, enabled: bool) -> None:
    """Register the page; in the sidebar only when enabled.

    Without the sidebar entry the page is still reachable by its address, e.g.
    from the link on the device page.
    """
    if "frontend" not in hass.config.components:
        return
    if hass.data.get(_PANEL_ON) is enabled:
        return
    async_remove_panel(hass)
    key = await _async_static(hass)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=URL_PATH,
        webcomponent_name=ELEMENT,
        sidebar_title="AutoShuttersControl" if enabled else None,
        sidebar_icon="mdi:window-shutter-auto" if enabled else None,
        module_url=f"{STATIC_URL}/summary-panel.js?v={key}",
        require_admin=False,
    )
    hass.data[_PANEL_ON] = enabled


@callback
def async_remove_panel(hass: HomeAssistant) -> None:
    """Remove the page from the sidebar."""
    if hass.data.pop(_PANEL_ON, None) is not None:
        frontend.async_remove_panel(hass, URL_PATH, warn_if_unknown=False)
