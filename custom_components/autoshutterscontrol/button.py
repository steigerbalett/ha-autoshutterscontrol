"""Buttons."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import AscConfigEntry
from .engine.arbiter import TRIGGER_APPLY_TARGET
from .engine.horizon import fmt as horizon_fmt
from .engine.settings import LEVEL_COVER, entity_platform, settings_for
from .entity import AscCoverEntity, AscGlobalEntity
from .runtime import AscManager, CoverController
from .services import reset_cover_settings, write_cover_setting


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AscConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up buttons."""
    manager = entry.runtime_data
    async_add_entities(
        [
            GlobalButton(manager, "global_recalculate"),
            GlobalButton(manager, "global_apply_target"),
            GlobalButton(manager, "global_wiggle"),
            GlobalButton(manager, "global_release_deferred"),
            GlobalButton(manager, "global_clear_emergency"),
            GlobalButton(manager, "global_clear_panic"),
            GlobalButton(manager, "global_onboarding"),
        ]
    )

    def add(controller: CoverController) -> None:
        """Entities of one cover (also for covers added later)."""
        async_add_entities(
            [
                CoverButton(controller, "apply_target"),
                CoverButton(controller, "clear_override"),
                CoverButton(controller, "wiggle"),
                CoverButton(controller, "sun_left"),
                CoverButton(controller, "maintenance_done"),
                *(
                    ResetSectionButton(controller, section)
                    for section in _sections()
                    if controller.shows(section)
                ),
            ],
            config_subentry_id=controller.subentry_id,
        )

    for controller in manager.controllers.values():
        add(controller)
    entry.runtime_data.cover_adders.append(add)


def _sections() -> dict[str, list[str]]:
    """Settings per page that sit on the device of that page."""
    out: dict[str, list[str]] = {}
    for s in settings_for(LEVEL_COVER):
        if entity_platform(s):
            out.setdefault(s.section, []).append(s.key)
    return out


class GlobalButton(AscGlobalEntity, ButtonEntity):
    """Button of the central device."""

    def __init__(self, manager: AscManager, key: str) -> None:
        super().__init__(manager, key)
        self._key = key
        if key == "global_onboarding":
            self._attr_entity_category = EntityCategory.CONFIG

    async def async_press(self) -> None:
        if self._key == "global_onboarding":
            self.manager.restart_onboarding()
            return
        if self._key == "global_recalculate":
            self.manager.recalculate()
            return
        if self._key == "global_release_deferred":
            self.manager.release_deferred()
            return
        if self._key == "global_clear_emergency":
            self.manager.clear_emergency()
            return
        if self._key == "global_clear_panic":
            self.manager.clear_panic()
            return
        if self._key == "global_wiggle":
            for controller in self.manager.controllers.values():
                controller.wiggle()
            return
        for controller in self.manager.controllers.values():
            controller.evaluate(TRIGGER_APPLY_TARGET)


class CoverButton(AscCoverEntity, ButtonEntity):
    """Button of one cover."""

    def __init__(self, controller: CoverController, key: str) -> None:
        super().__init__(controller, key)
        self._key = key

    async def async_press(self) -> None:
        if self._key == "apply_target":
            self.controller.evaluate(TRIGGER_APPLY_TARGET)
        elif self._key == "wiggle":
            self.controller.wiggle()
        elif self._key == "sun_left":
            # The sun disappears behind something: a point of the horizon
            controller = self.controller
            write_cover_setting(
                self.hass,
                controller.manager,
                controller.subentry_id,
                "horizon",
                horizon_fmt(controller.horizon_with_sun()),
            )
            controller.tick_later()
        elif self._key == "maintenance_done":
            self.controller.maintenance_done()
        else:
            self.controller.clear_override()


class ResetSectionButton(AscCoverEntity, ButtonEntity):
    """Button on the device of a settings page: all its values inherited again."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, controller: CoverController, section: str) -> None:
        super().__init__(controller, "reset_section", section)
        self._attr_unique_id = f"{controller.subentry_id}_reset_{section}"
        self._keys = _sections()[section]

    async def async_added_to_hass(self) -> None:
        """Nothing to follow."""

    async def async_press(self) -> None:
        reset_cover_settings(
            self.hass, self.controller.manager, self.controller.subentry_id, self._keys
        )
