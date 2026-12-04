"""Times (per cover settings)."""

from __future__ import annotations

from datetime import time

from homeassistant.components.time import TimeEntity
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
    """Set up times."""
    settings = device_settings("time")

    def add(controller: CoverController) -> None:
        """Entities of one cover (also for covers added later)."""
        async_add_entities(
            (SettingTime(controller, s) for s in settings if controller.shows(s.section)),
            config_subentry_id=controller.subentry_id,
        )

    for controller in entry.runtime_data.controllers.values():
        add(controller)
    entry.runtime_data.cover_adders.append(add)


class SettingTime(AscSettingEntity, TimeEntity):
    """Time for one cover setting; shows the effective value."""

    @property
    def native_value(self) -> time | None:
        return self.controller.cfg[self._setting.key]

    async def async_set_value(self, value: time) -> None:
        write_cover_setting(
            self.hass,
            self.controller.manager,
            self.controller.subentry_id,
            self._setting.key,
            to_storage(self._setting, value),
        )
