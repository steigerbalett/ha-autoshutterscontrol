"""Numbers (per cover settings)."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import AscConfigEntry
from .engine.settings import INT, Setting, device_settings, to_storage
from .entity import AscSettingEntity
from .runtime import CoverController
from .services import write_cover_setting


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AscConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up numbers."""
    settings = device_settings("number")

    def add(controller: CoverController) -> None:
        """Entities of one cover (also for covers added later)."""
        async_add_entities(
            (SettingNumber(controller, s) for s in settings if controller.shows(s.section)),
            config_subentry_id=controller.subentry_id,
        )

    for controller in entry.runtime_data.controllers.values():
        add(controller)
    entry.runtime_data.cover_adders.append(add)


class SettingNumber(AscSettingEntity, NumberEntity):
    """Number for one cover setting; shows the effective value."""

    _attr_mode = NumberMode.BOX

    def __init__(self, controller: CoverController, setting: Setting) -> None:
        super().__init__(controller, setting)
        self._attr_native_min_value = setting.minimum if setting.minimum is not None else 0
        self._attr_native_max_value = setting.maximum if setting.maximum is not None else 100000
        self._attr_native_step = setting.step or (1 if setting.kind == INT else 0.1)
        self._attr_native_unit_of_measurement = setting.unit

    @property
    def native_value(self) -> float | None:
        return self.controller.cfg[self._setting.key]

    async def async_set_native_value(self, value: float) -> None:
        write_cover_setting(
            self.hass,
            self.controller.manager,
            self.controller.subentry_id,
            self._setting.key,
            to_storage(self._setting, value),
        )
