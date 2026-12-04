"""Texts (per cover settings)."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import AscConfigEntry
from .engine.settings import device_settings, to_storage
from .entity import AscSettingEntity
from .runtime import CoverController
from .services import write_cover_setting


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AscConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up texts."""
    settings = device_settings("text")

    def add(controller: CoverController) -> None:
        """Entities of one cover (also for covers added later)."""
        async_add_entities(
            (SettingText(controller, s) for s in settings if controller.shows(s.section)),
            config_subentry_id=controller.subentry_id,
        )

    for controller in entry.runtime_data.controllers.values():
        add(controller)
    entry.runtime_data.cover_adders.append(add)


class SettingText(AscSettingEntity, TextEntity):
    """Text for one cover setting; empty takes the inherited value again."""

    _attr_native_max = 255

    @property
    def native_value(self) -> str | None:
        value = self.controller.cfg[self._setting.key]
        return "" if value is None else str(value)

    async def async_set_value(self, value: str) -> None:
        value = value.strip()
        write_cover_setting(
            self.hass,
            self.controller.manager,
            self.controller.subentry_id,
            self._setting.key,
            to_storage(self._setting, value) if value else None,
        )
