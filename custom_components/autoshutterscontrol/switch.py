"""Switches."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import AscConfigEntry
from .const import COVER_SWITCHES, GLOBAL_SWITCHES, SWITCH_AUTOMATIC, SWITCH_GUEST, SWITCH_PAUSE
from .engine.arbiter import TRIGGER_RESUME
from .engine.settings import device_settings
from .entity import AscCoverEntity, AscGlobalEntity, AscSettingEntity
from .runtime import AscManager, CoverController
from .services import write_cover_setting


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AscConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up switches."""
    manager = entry.runtime_data
    async_add_entities(GlobalSwitch(manager, key) for key in GLOBAL_SWITCHES)
    settings = device_settings("switch")

    def add(controller: CoverController) -> None:
        """Entities of one cover (also for covers added later)."""
        async_add_entities(
            (CoverSwitch(controller, key) for key in COVER_SWITCHES),
            config_subentry_id=controller.subentry_id,
        )
        async_add_entities(
            (SettingSwitch(controller, s) for s in settings if controller.shows(s.section)),
            config_subentry_id=controller.subentry_id,
        )

    for controller in manager.controllers.values():
        add(controller)
    entry.runtime_data.cover_adders.append(add)


class GlobalSwitch(AscGlobalEntity, SwitchEntity):
    """Global switch of the central device."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, manager: AscManager, key: str) -> None:
        super().__init__(manager, f"global_{key}")
        self._key = key

    @property
    def is_on(self) -> bool:
        return self.manager.switches[self._key]

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self._key == SWITCH_PAUSE:
            until = self.manager.pause_until
            return {"until": until.isoformat() if until else None}
        return None

    async def async_turn_on(self, **kwargs: Any) -> None:
        self.manager.set_switch(self._key, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        self.manager.set_switch(self._key, False)


class CoverSwitch(AscCoverEntity, SwitchEntity):
    """Switch of one cover."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller: CoverController, key: str) -> None:
        super().__init__(controller, f"cover_{key}")
        self._key = key
        if key == SWITCH_AUTOMATIC:
            # "Control by ASC": with the controls, right below the cover itself
            self._attr_entity_category = None

    @property
    def is_on(self) -> bool:
        return self.controller.switches[self._key]

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        if self._key == SWITCH_PAUSE:
            until = self.controller.pause_until
            return {"until": until.isoformat() if until else None}
        return None

    def _set(self, value: bool) -> None:
        old = self.controller.switches[self._key]
        self.controller.switches[self._key] = value
        if self._key == SWITCH_PAUSE and old != value:
            self.controller.pause_changed(value)
        self.controller.manager.save()
        self.controller.notify()
        if self._key == SWITCH_PAUSE and old and not value:
            self.controller.evaluate(TRIGGER_RESUME)
        if self._key == SWITCH_GUEST:
            self.controller.guest_changed()

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._set(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._set(False)


class SettingSwitch(AscSettingEntity, SwitchEntity):
    """Switch for one cover setting (yes/no); shows the effective value."""

    @property
    def is_on(self) -> bool:
        return bool(self.controller.cfg[self._setting.key])

    def _write(self, value: bool) -> None:
        write_cover_setting(
            self.hass,
            self.controller.manager,
            self.controller.subentry_id,
            self._setting.key,
            value,
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._write(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._write(False)
