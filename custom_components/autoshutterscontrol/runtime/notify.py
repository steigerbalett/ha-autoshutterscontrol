"""Notifications to phones (with action buttons) and in Home Assistant. Part of the manager."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from homeassistant.components import persistent_notification
from homeassistant.core import Event, callback

from ..const import DOMAIN, SWITCH_AUTOMATIC
from ..engine.arbiter import TRIGGER_APPLY_TARGET
from .common import _LOGGER

if TYPE_CHECKING:
    from .manager import AscManager

# Event of the Home Assistant app when a button of a notification is pressed
EVENT_ACTION = "mobile_app_notification_action"
ACTION_PREFIX = "ASC_"

# Kinds of notification -> setting that switches them on
NOTIFY_RAIN = "rain_window"
NOTIFY_STUCK = "stuck"
NOTIFY_EMERGENCY = "emergency"
NOTIFY_PANIC = "panic"
NOTIFY_STORM = "storm"
NOTIFY_HAIL = "hail"
NOTIFY_MAINTENANCE = "maintenance"
SWITCHED_BY = {
    NOTIFY_RAIN: "notify_rain",
    NOTIFY_STUCK: "notify_stuck",
    NOTIFY_EMERGENCY: "notify_alarm",
    NOTIFY_PANIC: "notify_alarm",
    NOTIFY_STORM: "notify_warning",
    NOTIFY_HAIL: "notify_warning",
    NOTIFY_MAINTENANCE: "notify_maintenance",
}

# Buttons: action -> (text key, needs a cover)
ACT_CLOSE = "CLOSE"
ACT_RETRY = "RETRY"
ACT_AUTO_OFF = "AUTO_OFF"
ACT_CLEAR_EMERGENCY = "CLEAR_EMERGENCY"
ACT_CLEAR_PANIC = "CLEAR_PANIC"
ACT_SERVICE_DONE = "SERVICE_DONE"
ACTIONS = {
    NOTIFY_MAINTENANCE: (ACT_SERVICE_DONE,),
    NOTIFY_RAIN: (ACT_CLOSE,),
    NOTIFY_STUCK: (ACT_RETRY, ACT_AUTO_OFF),
    NOTIFY_EMERGENCY: (ACT_CLEAR_EMERGENCY,),
    NOTIFY_PANIC: (ACT_CLEAR_PANIC,),
}


def notify_services(text: str | None) -> list[str]:
    """Service names from the setting: "notify.mobile_app_a, mobile_app_b" -> [mobile_app_a, ...]."""
    out = []
    for part in (text or "").replace(";", ",").replace("\n", ",").split(","):
        name = part.strip()
        if name.startswith("notify."):
            name = name[len("notify.") :]
        if name and name.replace("_", "").isalnum() and name not in out:
            out.append(name)
    return out


def parse_action(action: str | None) -> tuple[str, str | None] | None:
    """ "ASC_RETRY_<subentry>" -> ("RETRY", subentry); None if it is not one of ours."""
    if not action or not action.startswith(ACTION_PREFIX):
        return None
    rest = action[len(ACTION_PREFIX) :]
    for name in (
        ACT_CLEAR_EMERGENCY,
        ACT_CLEAR_PANIC,
        ACT_SERVICE_DONE,
        ACT_AUTO_OFF,
        ACT_RETRY,
        ACT_CLOSE,
    ):
        if rest == name:
            return name, None
        if rest.startswith(f"{name}_"):
            return name, rest[len(name) + 1 :] or None
    return None


class Notifier:
    """Sends the notifications of ASC and handles the buttons pressed on a phone."""

    def __init__(self, manager: AscManager) -> None:
        self.manager = manager
        self.hass = manager.hass
        self.sent: list[dict[str, Any]] = []
        # Buttons of notifications that are still open: action -> tag. Only these are carried out,
        # so an event fired by hand (or an old notification after a restart) does nothing.
        self.offered: dict[str, str] = {}

    @callback
    def async_setup(self) -> None:
        self.manager._unsubs.append(self.hass.bus.async_listen(EVENT_ACTION, self._on_action))

    def _text(self, key: str, **values: Any) -> str:
        return self.manager.text(f"exceptions.notify_{key}.message", **values)

    @callback
    def send(self, kind: str, *, subentry_id: str | None = None, **values: Any) -> None:
        """Send one notification, if its kind is switched on."""
        cfg = self.manager.global_cfg
        if not cfg[SWITCHED_BY[kind]]:
            return
        services = notify_services(cfg["notify_services"])
        if not services and not cfg["notify_persistent"]:
            return
        title = self._text("title")
        message = self._text(kind, **values)
        tag = f"{DOMAIN}_{kind}" + (f"_{subentry_id}" if subentry_id else "")
        actions = [
            {
                "action": f"{ACTION_PREFIX}{name}" + (f"_{subentry_id}" if subentry_id else ""),
                "title": self._text(f"action_{name.lower()}"),
            }
            for name in ACTIONS.get(kind, ())
        ]
        self.sent.append({"kind": kind, "message": message, "services": services})
        del self.sent[:-20]
        self.manager.debug.log("asc", "notify", kind=kind, services=services)
        data: dict[str, Any] = {"tag": tag}
        if actions:
            data["actions"] = actions
            for action in actions:
                self.offered[action["action"]] = tag
        for service in services:
            if not self.hass.services.has_service("notify", service):
                _LOGGER.warning("Notify service notify.%s not found", service)
                continue
            self.manager.entry.async_create_background_task(
                self.hass,
                self.hass.services.async_call(
                    "notify",
                    service,
                    {"title": title, "message": message, "data": data},
                    blocking=False,
                ),
                f"{DOMAIN} notify {service}",
            )
        if cfg["notify_persistent"]:
            persistent_notification.async_create(
                self.hass, message, title=title, notification_id=tag
            )

    @callback
    def dismiss(self, kind: str, subentry_id: str | None = None) -> None:
        """The cause is over: remove the notification in Home Assistant."""
        tag = f"{DOMAIN}_{kind}" + (f"_{subentry_id}" if subentry_id else "")
        for action in [a for a, t in self.offered.items() if t == tag]:
            del self.offered[action]
        persistent_notification.async_dismiss(self.hass, tag)

    @callback
    def _on_action(self, event: Event) -> None:
        action = event.data.get("action")
        parsed = parse_action(action)
        if parsed is None:
            return
        if action not in self.offered:
            _LOGGER.info("Button %s ignored: no open notification of ASC offers it", action)
            self.manager.debug.log("asc", "notify_action_ignored", action=action)
            return
        name, subentry_id = parsed
        manager = self.manager
        manager.debug.log("asc", "notify_action", action=name, cover=subentry_id)
        if name == ACT_CLEAR_EMERGENCY:
            manager.clear_emergency()
            return
        if name == ACT_CLEAR_PANIC:
            manager.clear_panic()
            return
        controller = manager.controllers.get(subentry_id or "")
        if controller is None:
            return
        if name == ACT_CLOSE:
            if controller.lockout_now:
                # A door with lock-out protection is open: nobody is shut out from the phone
                _LOGGER.info("%s: not closed from the phone, door open", controller.cover_entity)
                return
            controller.drive_to(controller.cfg["pos_closed"], respect_rules=False)
        elif name == ACT_RETRY:
            controller.evaluate(TRIGGER_APPLY_TARGET, stagger=False)
        elif name == ACT_AUTO_OFF:
            manager.set_cover_switch(controller.subentry_id, SWITCH_AUTOMATIC, False)
        elif name == ACT_SERVICE_DONE:
            controller.maintenance_done()
