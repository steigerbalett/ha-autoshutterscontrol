"""AutoShuttersControl for HA."""

from __future__ import annotations

import asyncio

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import (
    config_validation as cv,
    device_registry as dr,
    entity_registry as er,
)
from homeassistant.helpers.typing import ConfigType

from .const import CONF_SETTINGS, DOMAIN
from .editor import async_setup_editor
from .engine.settings import (
    LEVEL_COVER,
    SEC_TILT,
    TYPE_BLIND,
    entity_platform,
    rain_window_values,
    settings_for,
)
from .entity import PANEL_URL, cover_device
from .panel import async_remove_panel, async_setup_card, async_setup_websocket, async_update_panel
from .runtime import AscManager
from .services import async_setup_services

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.COVER,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TEXT,
    Platform.TIME,
]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type AscConfigEntry = ConfigEntry[AscManager]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the services once."""
    async_setup_services(hass)
    async_setup_websocket(hass)
    async_setup_editor(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: AscConfigEntry) -> bool:
    """Set up from a config entry."""
    _migrate_single_entities(hass, entry)
    _migrate_window_fields(hass, entry)
    _migrate_blinds(hass, entry)
    _migrate_rain_window(hass, entry)
    manager = AscManager(hass, entry)
    await manager.async_start()
    entry.runtime_data = manager
    structure = manager.structure()
    devices = _cover_devices(hass, manager)

    pending = False

    async def _updated(hass: HomeAssistant, entry: AscConfigEntry) -> None:
        # One save often changes many subentries at once (editor, FHEM import):
        # react once, not once per subentry (a reload each time froze Home Assistant)
        nonlocal pending
        if pending:
            return
        pending = True
        await asyncio.sleep(0)
        if entry.state is not ConfigEntryState.LOADED or entry.runtime_data is not manager:
            # Unloaded or reloaded in the meantime
            pending = False
            return
        nonlocal structure, devices
        new_structure = manager.structure()
        new_devices = _cover_devices(hass, manager)
        if new_structure != structure or new_devices != devices:
            added = [s for s in new_devices if s not in devices]
            removed = [s for s in devices if s not in new_devices]
            changed = set(added) | set(removed)

            def rest(items: set[str]) -> set[str]:
                return {i for i in items if i.split(":", 1)[0] not in changed}

            if rest(new_structure) != rest(structure) or any(
                new_devices[s] != devices[s] for s in new_devices if s in devices
            ):
                # Profiles added or removed, slats or the device of a cover changed
                hass.config_entries.async_schedule_reload(entry.entry_id)
                return
            # Only covers added or removed: no reload of the whole entry
            structure, devices = new_structure, new_devices
            await manager.async_covers_changed(added, removed)
            _remove_unused_pages(hass, manager)
            _remove_empty_cover_devices(hass, manager)
            pending = False
            # Settings saved while the new covers were set up were not seen yet
            manager.async_reconfigure()
            await async_update_panel(hass, manager.global_cfg["panel"])
            if manager.structure() != structure:
                # Changed again while the new covers were set up
                await _updated(hass, entry)
            return
        pending = False
        manager.async_reconfigure()
        await async_update_panel(hass, manager.global_cfg["panel"])

    entry.async_on_unload(entry.add_update_listener(_updated))
    _enable_config_entities(hass, entry)
    _disable_debug_entities(hass, manager)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _remove_unused_pages(hass, manager)
    _remove_empty_cover_devices(hass, manager)
    _unlink_cover_devices(hass, manager)
    await async_setup_card(hass)
    await async_update_panel(hass, manager.global_cfg["panel"])
    return True


def _cover_devices(hass: HomeAssistant, manager: AscManager) -> dict[str, str | None]:
    """Device of the real cover per cover subentry (None: own ASC device)."""
    out = {}
    for sub_id, sub in manager.entry.subentries.items():
        if sub.subentry_type == "cover":
            device = cover_device(hass, sub.data["cover_entity"])
            out[sub_id] = device.id if device else None
    return out


# Settings that took one entity up to 0.12.1 and take several since 0.12.2
_NOW_SEVERAL = (
    "brightness_sensor",
    "shading_brightness_sensor",
    "window_open_sensor",
    "window_tilted_sensor",
    "window_state_sensor",
)


@callback
def _migrate_single_entities(hass: HomeAssistant, entry: AscConfigEntry) -> None:
    """One stored entity -> a list of entities."""

    def fixed(values: dict) -> dict | None:
        if not any(isinstance(values.get(k), str) for k in _NOW_SEVERAL):
            return None
        out = dict(values)
        for key in _NOW_SEVERAL:
            if isinstance(out.get(key), str):
                if out[key]:
                    out[key] = [out[key]]
                else:
                    out.pop(key)
        return out

    if (new := fixed(entry.options.get(CONF_SETTINGS, {}))) is not None:
        hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_SETTINGS: new})
    for sub in list(entry.subentries.values()):
        if (new := fixed(sub.data.get(CONF_SETTINGS, {}))) is not None:
            hass.config_entries.async_update_subentry(
                entry, sub, data={**sub.data, CONF_SETTINGS: new}
            )


@callback
def _migrate_window_fields(hass: HomeAssistant, entry: AscConfigEntry) -> None:
    """Window entities in the field of their kind.

    Up to 0.12.3 the FHEM import put every window device (ASC_WindowRec) into the
    window sensors with a state text, also binary sensors: their on/off never
    matched the state texts, so an open window was not seen. A binary sensor is a
    contact "open", any other entity a window sensor with a state text.
    """
    for sub in list(entry.subentries.values()):
        if sub.subentry_type != "cover":
            continue
        values = sub.data.get(CONF_SETTINGS, {})
        states = list(values.get("window_state_sensor") or [])
        contacts = list(values.get("window_open_sensor") or [])
        wrong_states = [e for e in states if e.startswith("binary_sensor.")]
        wrong_contacts = [e for e in contacts if not e.startswith("binary_sensor.")]
        if not wrong_states and not wrong_contacts:
            continue
        new_contacts = [e for e in contacts if e not in wrong_contacts]
        new_contacts += [e for e in wrong_states if e not in new_contacts]
        new_states = [e for e in states if e not in wrong_states]
        new_states += [e for e in wrong_contacts if e not in new_states]
        out = dict(values)
        for key, items in (
            ("window_open_sensor", new_contacts),
            ("window_state_sensor", new_states),
        ):
            if items:
                out[key] = items
            else:
                out.pop(key, None)
        hass.config_entries.async_update_subentry(entry, sub, data={**sub.data, CONF_SETTINGS: out})


@callback
def _migrate_blinds(hass: HomeAssistant, entry: AscConfigEntry) -> None:
    """Since 0.12.1 slats are only used for blinds.

    Covers without a type whose own or profile settings use the slats become a blind.
    """
    profiles = {
        sub_id: sub.data.get(CONF_SETTINGS, {})
        for sub_id, sub in entry.subentries.items()
        if sub.subentry_type == "profile"
    }

    def uses_tilt(values: dict) -> bool:
        return any(k.startswith("tilt_") and v not in (None, "", [], ()) for k, v in values.items())

    for sub in list(entry.subentries.values()):
        if sub.subentry_type != "cover":
            continue
        values = sub.data.get(CONF_SETTINGS, {})
        if values.get("cover_type"):
            continue
        profile_ids = (sub.data.get("profile"), sub.data.get("profile_alt"))
        if uses_tilt(values) or any(uses_tilt(profiles.get(p) or {}) for p in profile_ids):
            hass.config_entries.async_update_subentry(
                entry,
                sub,
                data={**sub.data, CONF_SETTINGS: {**values, "cover_type": TYPE_BLIND}},
            )


@callback
def _migrate_rain_window(hass: HomeAssistant, entry: AscConfigEntry) -> None:
    if (new := rain_window_values(entry.options.get(CONF_SETTINGS, {}))) is not None:
        hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_SETTINGS: new})
    for sub in list(entry.subentries.values()):
        if (new := rain_window_values(sub.data.get(CONF_SETTINGS, {}))) is not None:
            hass.config_entries.async_update_subentry(
                entry, sub, data={**sub.data, CONF_SETTINGS: new}
            )


# Only for the diagnosis since 0.12.4 (off by default): switched off once in
# installations of older versions; the user can turn them on again
_DEBUG_COVER = ("target", "blocked_by", "simulated_drive", "shading_state")
_DEBUG_GLOBAL = ("sun_azimuth", "sun_elevation", "forecast_max_temperature", "sunny", "hot")


@callback
def _disable_debug_entities(hass: HomeAssistant, manager: AscManager) -> None:
    store = manager.data["global"]
    if store.get("debug_entities_off"):
        return
    store["debug_entities_off"] = True
    ent_reg = er.async_get(hass)
    unique_ids = {f"{manager.entry.entry_id}_{key}" for key in _DEBUG_GLOBAL} | {
        f"{sub_id}_{key}" for sub_id in manager.controllers for key in _DEBUG_COVER
    }
    for entity in er.async_entries_for_config_entry(ent_reg, manager.entry.entry_id):
        if entity.unique_id in unique_ids and entity.disabled_by is None:
            ent_reg.async_update_entity(
                entity.entity_id, disabled_by=er.RegistryEntryDisabler.INTEGRATION
            )
    manager.save()


@callback
def _enable_config_entities(hass: HomeAssistant, entry: AscConfigEntry) -> None:
    """Enable the config entities that were disabled by default up to 0.11.0.

    Entities the user disabled stay disabled.
    """
    ent_reg = er.async_get(hass)
    for entity in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
        if (
            entity.domain in (Platform.NUMBER, Platform.TIME)
            and entity.disabled_by is er.RegistryEntryDisabler.INTEGRATION
        ):
            ent_reg.async_update_entity(entity.entity_id, disabled_by=None)


@callback
def _unlink_cover_devices(hass: HomeAssistant, manager: AscManager) -> None:
    """Remove the links to the ASC settings that 0.11.2 to 0.12.5 set on the real covers.

    The device of a cover belongs to another integration (e.g. Shelly); ASC no
    longer changes it. The ASC devices keep their links.
    """
    links: dict[str, str] = manager.data["global"].pop("device_links", None) or {}
    if not links:
        return
    dev_reg = dr.async_get(hass)
    for device_id, url in links.items():
        _clear_link(dev_reg, device_id, url)
    manager.save()


@callback
def _clear_link(dev_reg: dr.DeviceRegistry, device_id: str, url: str) -> None:
    device = dev_reg.async_get(device_id)
    if device is not None and device.configuration_url == url:
        dev_reg.async_update_device(device_id, configuration_url=None)


async def async_remove_entry(hass: HomeAssistant, entry: AscConfigEntry) -> None:
    """Remove the links to the ASC settings from the devices of the covers."""
    dev_reg = dr.async_get(hass)
    for device in list(dev_reg.devices.values()):
        url = device.configuration_url or ""
        if url.startswith(f"{PANEL_URL}?edit="):
            sub_id = url.split("=", 1)[1]
            if sub_id in entry.subentries:
                _clear_link(dev_reg, device.id, url)


@callback
def _remove_unused_pages(hass: HomeAssistant, manager: AscManager) -> None:
    """Entities and device of a settings page the cover does not use (slats, or all pages
    when the setting entities are switched off)."""
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    pages = sorted(
        {s.section for s in settings_for(LEVEL_COVER) if entity_platform(s)} | {SEC_TILT}
    )
    for sub_id, controller in manager.controllers.items():
        for section in pages:
            if controller.shows(section):
                continue
            for platform, key in [
                *((entity_platform(s), s.key) for s in settings_for(LEVEL_COVER, section)),
                ("button", f"reset_{section}"),
            ]:
                if not platform:
                    continue
                entity_id = ent_reg.async_get_entity_id(platform, DOMAIN, f"{sub_id}_{key}")
                if entity_id:
                    ent_reg.async_remove(entity_id)
            device = dev_reg.async_get_device_by_identifier(
                (DOMAIN, f"{sub_id}_{section}"), manager.entry.entry_id
            )
            if device is not None:
                dev_reg.async_remove_device(device.id)


def _remove_empty_cover_devices(hass: HomeAssistant, manager: AscManager) -> None:
    """Own ASC devices of covers whose entities moved to the device of the cover."""
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    for sub_id in manager.controllers:
        device = dev_reg.async_get_device_by_identifier((DOMAIN, sub_id), manager.entry.entry_id)
        if device is not None and not er.async_entries_for_device(
            ent_reg, device.id, include_disabled_entities=True
        ):
            dev_reg.async_remove_device(device.id)


async def async_unload_entry(hass: HomeAssistant, entry: AscConfigEntry) -> bool:
    """Unload a config entry."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        async_remove_panel(hass)
        await entry.runtime_data.async_stop()
    return unloaded
