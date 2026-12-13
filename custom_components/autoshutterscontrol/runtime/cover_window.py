"""Window contacts, lockout and water protection at the open window. Part of CoverController."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from homeassistant.core import Event, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from ..const import DOMAIN
from ..engine.arbiter import REASON_WINDOW_RETURN, TRIGGER_WINDOW, TRIGGER_WINDOW_CLOSED
from ..engine.settings import LOCKOUT_OFF, RETURN_PREVIOUS, WINDOW_CLOSED
from ..engine.window import lockout_active, window_state_all
from .common import _UNUSABLE, CONTACT_ISSUE_DELAY

if TYPE_CHECKING:
    pass


class WindowMixin:
    """Window contacts, lockout and water protection at the open window."""

    # --- window contacts ------------------------------------------------------

    def _read_window(self) -> str | None:
        missing: list[str] = []

        def values(key: str) -> list[str]:
            out = []
            for entity in self.cfg[key]:
                state = self.hass.states.get(entity)
                if state is None or state.state in _UNUSABLE:
                    missing.append(entity)
                else:
                    out.append(state.state)
            return out

        # Several windows or doors: the most open one counts
        result = window_state_all(
            self.cfg,
            values("window_open_sensor"),
            values("window_tilted_sensor"),
            values("window_state_sensor"),
        )
        self._contacts_changed(missing)
        return result

    def _contacts_changed(self, missing: list[str]) -> None:
        """Window contacts without a state: repair issue after a while."""
        if missing == self.contacts_missing:
            return
        self.contacts_missing = missing
        if self._unsub_contact_issue:
            self._unsub_contact_issue()
            self._unsub_contact_issue = None
        if missing:
            self._unsub_contact_issue = async_call_later(
                self.hass, CONTACT_ISSUE_DELAY, self._contact_issue
            )
        else:
            ir.async_delete_issue(self.hass, DOMAIN, f"contact_{self.subentry_id}")

    @callback
    def _contact_issue(self, _now: datetime) -> None:
        self._unsub_contact_issue = None
        if not self.contacts_missing:
            return
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            f"contact_{self.subentry_id}",
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key="contact_unavailable",
            translation_placeholders={
                "name": self.name,
                "entities": ", ".join(self.contacts_missing),
            },
        )

    def lockout_blocks(self, position: int) -> bool:
        """A command to ``position`` would go down in front of an open door."""
        if not self.lockout_now:
            return False
        current = self.current_position()
        return current is None or position < current - self.cfg["tolerance"]

    def group_blocked(self, position: int) -> None:
        """A group command was held back by the lock-out protection."""
        self._logbook("logbook_group_lockout", position=position)

    @property
    def lockout_now(self) -> bool:
        """Lock-out protection holds: the door is open, or a contact reports nothing."""
        if self.awning:
            return False
        if lockout_active(self.cfg, self.window_state):
            return True
        return self.cfg["lockout"] != LOCKOUT_OFF and bool(self.contacts_missing)

    @callback
    def _on_window_change(self, _event: Event) -> None:
        had_missing = bool(self.contacts_missing)
        new = self._read_window()
        if had_missing and not self.contacts_missing and new == self.window_state:
            # The contact is back with the same state: drive what the lock-out held back
            if self.state.pop("lockout_deferred", False):
                self._save()
                self.evaluate(TRIGGER_WINDOW_CLOSED)
            self.notify()
            return
        if new is None:
            # Contact unavailable: keep the last known state (the lock-out holds)
            self.notify()
            return
        if self._unsub_window_delay:
            self._unsub_window_delay()
            self._unsub_window_delay = None
        if new == self.window_state:
            return
        delay = (
            self.cfg["window_close_delay"]
            if new == WINDOW_CLOSED
            else self.cfg["window_open_delay"]
        )
        self.debug("window_contact", window_before=self.window_state, window=new, delay_s=delay)
        if delay:
            self._unsub_window_delay = async_call_later(self.hass, delay, self._window_settled)
        else:
            self._window_settled(None)

    @callback
    def _window_settled(self, _now: datetime | None) -> None:
        self._unsub_window_delay = None
        self._window_changed()
        # Self defense depends on the window
        self._check_residents(dt_util.utcnow())

    def _window_changed(self) -> None:
        new = self._read_window()
        old = self.window_state
        if new is None or new == old:
            return
        self.window_state = new
        self.debug(
            "window_changed",
            window_before=old,
            window=new,
            counts_open_for_rain=self.window_counts_open(new),
        )
        if not self.window_counts_open(new):
            # Closed during the rain: opening it later (airing) is on purpose
            self.disarm_rain_window()
        self.apply_hardware_lock()
        self.notify()
        if new != WINDOW_CLOSED:
            self.evaluate(TRIGGER_WINDOW)
            return
        window_drive = self.state.pop("window_drive", None)
        deferred = self.state.pop("lockout_deferred", False)
        self._save()
        if not window_drive and not deferred:
            return
        previous = (window_drive or {}).get("previous")
        if (
            window_drive
            and self.cfg["window_close_return"] == RETURN_PREVIOUS
            and previous is not None
        ):
            sit = self.situation(TRIGGER_WINDOW_CLOSED, dt_util.now(self.tz))
            if sit.automatic and not sit.paused and sit.available:
                self._drive(int(previous), REASON_WINDOW_RETURN, TRIGGER_WINDOW_CLOSED)
            return
        self.evaluate(TRIGGER_WINDOW_CLOSED)
