"""Optional debug log (setting *Debug log* on the page Overview of the settings).

While it is on, ASC writes why it does what it does: sensor values, the rain,
wind and frost protections with their waits, window changes, decisions and
drive commands. The lines go to the log of Home Assistant (level debug, only
for this integration) and the last ``BUFFER`` lines also into the diagnostics
download (Settings > Devices & services > ASC > three dots > Download
diagnostics). Off: nothing is recorded and nothing costs time.
"""

from __future__ import annotations

from collections import deque
import logging
from typing import Any

from homeassistant.util import dt as dt_util

PACKAGE = __package__ or "custom_components.autoshutterscontrol"
BUFFER = 1000

_LOGGER = logging.getLogger(f"{PACKAGE}.debug")


def _short(value: Any) -> Any:
    """Values as they are written: datetimes as ISO text, floats rounded."""
    if isinstance(value, float):
        return round(value, 3)
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


class DebugLog:
    """Ring buffer plus the debug level of the integration's logger."""

    def __init__(self) -> None:
        self.enabled = False
        self.entries: deque[dict[str, Any]] = deque(maxlen=BUFFER)
        self._level_before: int | None = None

    def set_enabled(self, enabled: bool) -> None:
        """Switch on or off (from the global setting)."""
        enabled = bool(enabled)
        if enabled == self.enabled:
            return
        logger = logging.getLogger(PACKAGE)
        if enabled:
            self._level_before = logger.level
            if not logger.isEnabledFor(logging.DEBUG):
                logger.setLevel(logging.DEBUG)
            self.enabled = True
            self.log("asc", "debug_log_on")
            return
        self.log("asc", "debug_log_off")
        self.enabled = False
        if self._level_before is not None:
            logger.setLevel(self._level_before)
            self._level_before = None

    def log(self, who: str, event: str, **data: Any) -> None:
        """One line: who (cover entity or "asc"), what happened and the values."""
        if not self.enabled:
            return
        values = {key: _short(value) for key, value in data.items()}
        self.entries.append(
            {"time": dt_util.utcnow().isoformat(), "who": who, "event": event, **values}
        )
        _LOGGER.debug(
            "%s %s %s", who, event, " ".join(f"{key}={value!r}" for key, value in values.items())
        )

    def as_list(self) -> list[dict[str, Any]]:
        """The buffered lines, oldest first (for the diagnostics)."""
        return list(self.entries)
