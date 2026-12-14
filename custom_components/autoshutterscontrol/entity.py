"""Base entities."""

from __future__ import annotations

from typing import Any

from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device import async_entity_id_to_device
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, SIGNAL_CONFIG_UPDATE, SIGNAL_COVER_UPDATE, SIGNAL_GLOBAL_UPDATE
from .engine.settings import Setting
from .runtime import AscManager, CoverController

PANEL_URL = f"homeassistant://{DOMAIN}"


def global_device(manager: AscManager) -> DeviceInfo:
    """Central device."""
    return DeviceInfo(
        identifiers={(DOMAIN, manager.entry.entry_id)},
        name="AutoShuttersControl",
        manufacturer="AutoShuttersControl for HA (ASC)",
        model="AutoShuttersControl",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=PANEL_URL,
    )


def edit_url(subentry_id: str) -> str:
    """Address of the page "Edit covers" with this cover open."""
    return f"{PANEL_URL}?edit={subentry_id}"


class AscGlobalEntity(Entity):
    """Entity of the central device."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, manager: AscManager, key: str) -> None:
        self.manager = manager
        self._attr_translation_key = key
        self._attr_unique_id = f"{manager.entry.entry_id}_{key}"
        self._attr_device_info = global_device(manager)

    async def async_added_to_hass(self) -> None:
        """Follow global changes."""
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_GLOBAL_UPDATE, self._updated)
        )

    @callback
    def _updated(self) -> None:
        self.async_write_ha_state()


def cover_device(hass: HomeAssistant, cover_entity: str) -> dr.DeviceEntry | None:
    """Device of the real cover; the entities of the cover are shown there."""
    device = async_entity_id_to_device(hass, cover_entity)
    return device if isinstance(device, dr.DeviceEntry) else None


def _own_device_values(controller: CoverController) -> dict[str, Any]:
    """Values of the own ASC device of a cover (for DeviceInfo and the device registry).

    A plain dict: since Home Assistant 2026.12 DeviceInfo is a dataclass, unpacking
    it or setting keys is deprecated (removed in 2027.12). Up to 2026.11 it is a
    TypedDict; building it from keyword arguments works with both.
    """
    return {
        "identifiers": {(DOMAIN, controller.subentry_id)},
        "name": f"ASC {controller.name}",
        "manufacturer": "AutoShuttersControl for HA (ASC)",
        "model": "Cover",
        "entry_type": DeviceEntryType.SERVICE,
        "via_device_id": controller.manager.central_device_id,
        "configuration_url": edit_url(controller.subentry_id),
    }


def _own_device(controller: CoverController) -> DeviceInfo:
    """Own ASC device of a cover that has no device of its own."""
    return DeviceInfo(**_own_device_values(controller))


class AscCoverEntity(Entity):
    """Entity of one cover: on the device of the real cover, else on an own device."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, controller: CoverController, key: str, section: str | None = None) -> None:
        self.controller = controller
        self._attr_translation_key = key
        self._attr_unique_id = f"{controller.subentry_id}_{key}"
        device = cover_device(controller.hass, controller.cover_entity)
        if section is not None:
            # One device per settings page below the cover, so the device page
            # of the cover stays short
            parent = device or dr.async_get(controller.hass).async_get_or_create(
                config_entry_id=controller.manager.entry.entry_id,
                config_subentry_id=controller.subentry_id,
                **_own_device_values(controller),
            )
            self._attr_device_info = DeviceInfo(
                identifiers={(DOMAIN, f"{controller.subentry_id}_{section}")},
                translation_key=f"section_{section}",
                translation_placeholders={"cover": controller.name},
                manufacturer="AutoShuttersControl for HA (ASC)",
                model="Settings",
                entry_type=DeviceEntryType.SERVICE,
                configuration_url=edit_url(controller.subentry_id),
                via_device_id=parent.id,
            )
            return
        if device is not None:
            # Like the helpers of Home Assistant: link to the device of the cover
            self.device_entry = device
            return
        self._attr_device_info = _own_device(controller)

    async def async_added_to_hass(self) -> None:
        """Follow cover changes."""
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, SIGNAL_COVER_UPDATE.format(self.controller.subentry_id), self._updated
            )
        )
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_GLOBAL_UPDATE, self._updated)
        )

    @callback
    def _updated(self) -> None:
        self.async_write_ha_state()


class AscSettingEntity(AscCoverEntity):
    """Config entity of one cover setting; shows the effective value.

    Every setting sits on the device of its settings page (below the cover), so
    each page is complete in one place.
    """

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller: CoverController, setting: Setting) -> None:
        super().__init__(controller, setting.key, setting.section)
        self._setting = setting

    async def async_added_to_hass(self) -> None:
        """Follow changes of the settings only (not every state of the cover)."""
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, SIGNAL_CONFIG_UPDATE.format(self.controller.subentry_id), self._updated
            )
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"source": self.controller.cfg.source(self._setting.key)}
