"""Selects (per cover settings with "inherit")."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import AscConfigEntry
from .const import CONF_SETTINGS, INHERIT
from .engine.settings import LOCK_MODES, LOCK_NONE, Setting, device_settings
from .entity import AscCoverEntity, AscSettingEntity
from .runtime import CoverController
from .services import write_cover_setting


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AscConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up selects."""
    settings = device_settings("select")

    def add(controller: CoverController) -> None:
        """Entities of one cover (also for covers added later)."""
        async_add_entities(
            [
                *(SettingSelect(controller, s) for s in settings if controller.shows(s.section)),
                LockSelect(controller),
            ],
            config_subentry_id=controller.subentry_id,
        )

    for controller in entry.runtime_data.controllers.values():
        add(controller)
    entry.runtime_data.cover_adders.append(add)


class LockSelect(AscCoverEntity, SelectEntity):
    """Lock of the cover: hold, open, closed (without an end; the action can set one)."""

    _attr_options = list(LOCK_MODES)

    def __init__(self, controller: CoverController) -> None:
        super().__init__(controller, "lock")

    @property
    def current_option(self) -> str:
        return self.controller.lock or LOCK_NONE

    @property
    def extra_state_attributes(self) -> dict:
        until = self.controller.lock_until
        return {"until": until.isoformat() if until else None}

    async def async_select_option(self, option: str) -> None:
        self.controller.set_lock(option)


class SettingSelect(AscSettingEntity, SelectEntity):
    """Select for one cover setting; "inherit" removes the cover value."""

    def __init__(self, controller: CoverController, setting: Setting) -> None:
        super().__init__(controller, setting)
        self._setting = setting
        self._attr_options = [INHERIT, *setting.options]

    @property
    def current_option(self) -> str:
        sub = self.controller.manager.entry.subentries[self.controller.subentry_id]
        value = sub.data.get(CONF_SETTINGS, {}).get(self._setting.key)
        return value if value in self._setting.options else INHERIT

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "effective": self.controller.cfg[self._setting.key],
            "source": self.controller.cfg.source(self._setting.key),
        }

    async def async_select_option(self, option: str) -> None:
        write_cover_setting(
            self.hass,
            self.controller.manager,
            self.controller.subentry_id,
            self._setting.key,
            None if option == INHERIT else option,
        )
