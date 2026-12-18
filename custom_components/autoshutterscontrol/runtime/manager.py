"""The manager: everything that belongs to the one config entry."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Mapping
from datetime import date, datetime, time as dt_time, timedelta
from functools import partial
import json
from pathlib import Path
import random
import re
import time as monotonic_time
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.components.cover import DOMAIN as COVER_DOMAIN
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_ENTITY_ID,
    EVENT_CORE_CONFIG_UPDATE,
    EVENT_HOMEASSISTANT_STOP,
    STATE_ON,
)
from homeassistant.core import CALLBACK_TYPE, Context, Event, HomeAssistant, callback
from homeassistant.helpers import (
    device_registry as dr,
    entity_registry as er,
    issue_registry as ir,
    translation,
)
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from ..const import (
    ALIVE_SAVE_SECONDS,
    CONF_COVER_ENTITY,
    CONF_PROFILE,
    CONF_PROFILE_ALT,
    CONF_PROFILE_ALT_FROM,
    CONF_PROFILE_ALT_TO,
    CONF_PROFILE_SWITCH,
    CONF_PROFILE_SWITCH_VALUE,
    CONF_SETTINGS,
    COVER_SWITCHES,
    DOMAIN,
    FORECAST_SECONDS,
    GLOBAL_SWITCHES,
    SIGNAL_COVERS_CHANGED,
    SIGNAL_GLOBAL_UPDATE,
    STORAGE_KEY,
    STORAGE_VERSION,
    STORE_SAVE_DELAY,
    SUBENTRY_COVER,
    SUBENTRY_PROFILE,
    SWITCH_ADVENT,
    SWITCH_AUTOMATIC,
    SWITCH_COMFORT,
    SWITCH_EVENING,
    SWITCH_HARDWARE_LOCK,
    SWITCH_HOLIDAY,
    SWITCH_MORNING,
    SWITCH_PARTY,
    SWITCH_PAUSE,
    SWITCH_SELF_DEFENSE,
    SWITCH_SHADING,
    SWITCH_WEEKEND_TIMES,
    TICK_SECONDS,
)
from ..debuglog import DebugLog
from ..engine.arbiter import (
    REASON_MANUAL,
    TRIGGER_EMERGENCY,
    TRIGGER_PANIC,
    TRIGGER_PROTECTION,
    TRIGGER_RESUME,
    TRIGGER_SHADING,
    TRIGGER_WINDOW,
)
from ..engine.period import in_period, parse_day
from ..engine.protection import (
    FROST,
    PROTECTIONS,
    RAIN,
    RAIN_WINDOW,
    WIND,
    Protection,
    as_value,
    step as protection_step,
)
from ..engine.residents import Source, parse_map, status as residents_status
from ..engine.resolve import ResolvedConfig, resolve
from ..engine.settings import (
    ACTION,
    BY_KEY,
    CONDITION,
    ENTITIES,
    ENTITY,
    LEVEL_GLOBAL,
    LOCK_MODES,
    MULTI,
    SEC_SENSORS,
    SELECT,
    SETTINGS,
    TWILIGHT_REAL,
    TYPE_BLIND,
    VIEW_EASY,
    VIEW_EXPERT,
    WINDOW_CLOSED,
    combine,
    hidden as setting_hidden,
    sections_for,
    settings_for,
    text_step,
    view_easy,
)
from ..engine.special import PRESS_DOMAINS, alarm_entity_on, pressed, warning_on
from ..engine.sun import Location, SunCalculator
from ..engine.sunpath import SunPoint, day_path
from .common import (
    _LOGGER,
    _UNUSABLE,
    HOLIDAY_CACHE,
    HOLIDAY_DAYS,
    ONBOARDING_HIDDEN,
    ONBOARDING_OPEN,
    WINTER_HYSTERESIS,
    WINTER_SAMPLE,
    _entities,
    _iso,
    _number,
    _parse,
    _state_value,
    is_irradiance,
    link_targets,
    protection_delays,
    protection_raw,
    schedule_plan,
)
from .controller import CoverController
from .notify import NOTIFY_EMERGENCY, NOTIFY_PANIC, Notifier

ICONS_FILE = Path(__file__).parent.parent / "icons.json"


def _load_icons() -> dict[str, Any]:
    """Entity icons from icons.json (blocking, run in the executor)."""
    try:
        return json.loads(ICONS_FILE.read_text("utf-8")).get("entity", {})
    except (OSError, ValueError):
        return {}


# Emergency inputs: kind -> (entities, delay in minutes)
_ALARM_KINDS = {
    "emergency": ("emergency_entities", "emergency_delay"),
    "smoke": ("smoke_entities", "smoke_delay"),
}


class AscManager:
    """Everything that belongs to the one config entry."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
        self.data: dict[str, Any] = {"global": {}, "covers": {}}
        self.switches: dict[str, bool] = dict(GLOBAL_SWITCHES)
        self.controllers: dict[str, CoverController] = {}
        # Per platform: adds the entities of one cover (new covers without a reload)
        self.cover_adders: list[Callable[[CoverController], None]] = []
        # Holiday calendars, shared by all covers: entity -> (read at, events)
        self._holiday_events: dict[str, tuple[float, list[dict[str, Any]]]] = {}
        # Weekly plans of schedule helpers: weekday (0 = Monday) -> blocks (from, to)
        self._schedules: dict[str, tuple[float, dict[int, list[tuple[dt_time, dt_time]]]]] = {}
        self._holiday_locks: dict[str, asyncio.Lock] = {}
        self._day_cache: tuple[date, datetime | None, datetime | None] | None = None
        self._groups: dict[str, int | None] = {}
        self.sun = self._make_sun()
        self._unsubs: list[CALLBACK_TYPE] = []
        self._unsub_residents: CALLBACK_TYPE | None = None
        self.central_device_id: str | None = None
        # Last usable state of every resident source ("last known counts")
        self.resident_sources: dict[str, Source] = {}
        # Weather forecast per entity:
        # (monotonic time of fetch, max temperature today, condition today)
        self.forecasts: dict[str, tuple[float, float | None, str | None, float | None]] = {}
        # Planned drive times (monotonic) for staggered drives
        self._slots: list[float] = []
        self._forecast_pending: set[str] = set()
        # Rain / wind / frost of the global sensors (central device)
        self.global_protect: dict[str, Protection] = {k: Protection() for k in PROTECTIONS}
        # Optional debug log (global setting debug_log)
        self.debug = DebugLog()
        self.previous_alive: datetime | None = None
        self._alive_saved: float = 0.0
        # Last usable state of the entities that switch profiles
        self.profile_switch_states: dict[str, str] = {}
        self.texts: dict[str, str] = {}
        # Icons of our entities (icons.json): reasons, blocks ... for the overview page
        self.icons: dict[str, Any] = {}
        self._sun_path: tuple[date, list[SunPoint]] | None = None
        # Minimum gap between cover commands (radio duty cycle)
        self._cmd_lock = asyncio.Lock()
        self._last_cmd = 0.0
        self._unsub_emergency: CALLBACK_TYPE | None = None
        # Per input kind (emergency / alarm, smoke): delay timer, due time, stayed on long enough
        self._alarm_unsub: dict[str, CALLBACK_TYPE | None] = {}
        self._alarm_due: dict[str, datetime | None] = {}
        self._alarm_confirmed: dict[str, bool] = {}
        self._emergency_input = False
        self._panic_input = False
        # Weather warnings (storm counts as wind, hail closes)
        self.warnings: dict[str, bool] = {"storm": False, "hail": False}
        self.notifier = Notifier(self)

    # --- configuration ----------------------------------------------------

    @property
    def global_settings(self) -> Mapping[str, Any]:
        """Settings of the main entry."""
        return self.entry.options.get(CONF_SETTINGS, {})

    def profile_settings(self, profile_id: str | None) -> Mapping[str, Any] | None:
        """Settings of a profile subentry."""
        if not profile_id:
            return None
        sub = self.entry.subentries.get(profile_id)
        if sub is None or sub.subentry_type != SUBENTRY_PROFILE:
            return None
        return sub.data.get(CONF_SETTINGS, {})

    def active_profile(self, subentry_id: str) -> str | None:
        """Profile of a cover now.

        The alternative one while its entity shows the value or while today lies
        in its period (either is enough).
        """
        data = self.entry.subentries[subentry_id].data
        alt = data.get(CONF_PROFILE_ALT)
        entity = data.get(CONF_PROFILE_SWITCH)
        start = parse_day(data.get(CONF_PROFILE_ALT_FROM))
        end = parse_day(data.get(CONF_PROFILE_ALT_TO))
        if alt and start and end and in_period(dt_util.now().date(), start, end):
            return alt
        if alt and entity:
            state = self.hass.states.get(entity)
            if state is not None and state.state not in _UNUSABLE:
                self.profile_switch_states[entity] = state.state
            value = self.profile_switch_states.get(entity)
            wanted = str(data.get(CONF_PROFILE_SWITCH_VALUE) or STATE_ON)
            if value is not None and value.strip().lower() == wanted.strip().lower():
                return alt
        return data.get(CONF_PROFILE)

    def resolve_cover(self, subentry_id: str) -> ResolvedConfig:
        """Resolve the settings of one cover subentry."""
        sub = self.entry.subentries[subentry_id]
        return resolve(
            self.global_settings,
            self.profile_settings(self.active_profile(subentry_id)),
            sub.data.get(CONF_SETTINGS, {}),
        )

    @property
    def global_cfg(self) -> ResolvedConfig:
        """Resolved global settings (with defaults)."""
        return resolve(self.global_settings)

    def resident_source(self, entity_id: str) -> Source | None:
        """State of a resident source; the last known one while unavailable."""
        state = self.hass.states.get(entity_id)
        if state is not None and state.state not in _UNUSABLE:
            source = Source(entity_id, state.state, state.last_changed)
            self.resident_sources[entity_id] = source
            return source
        return self.resident_sources.get(entity_id)

    def residents(self, entities, cfg, now: datetime) -> str | None:
        """Combined status of resident source entities."""
        sources = [s for s in (self.resident_source(e) for e in entities) if s is not None]
        return residents_status(
            sources, parse_map(cfg["residents_map"]), now, cfg["residents_gone_hours"]
        )

    def house_status(self, now: datetime | None = None) -> str | None:
        """House status from the global sources (sensor of the central device)."""
        cfg = self.global_cfg
        return self.residents(cfg["residents_house"], cfg, now or dt_util.utcnow())

    def _subscribe_residents(self) -> None:
        if self._unsub_residents:
            self._unsub_residents()
            self._unsub_residents = None
        entities = list(self.global_cfg["residents_house"])
        if entities:
            self._unsub_residents = async_track_state_change_event(
                self.hass, entities, self._on_global_residents
            )

    @callback
    def _on_global_residents(self, _event: Event) -> None:
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    # --- cover commands -------------------------------------------------------

    @callback
    def send_cover(self, service: str, data: dict[str, Any], context: Context, name: str) -> None:
        """Send a cover command; with a gap set, one after the other."""
        gap = float(self.global_cfg["command_gap"] or 0)
        if gap <= 0:
            self.hass.async_create_task(
                self.hass.services.async_call(
                    COVER_DOMAIN, service, data, blocking=False, context=context
                ),
                name,
            )
            return
        self.entry.async_create_background_task(
            self.hass, self._send_queued(service, data, context, gap), name
        )

    async def send_cover_wait(self, service: str, data: dict[str, Any], context: Context) -> None:
        """Send a cover command and return once it is sent (after the gap)."""
        gap = float(self.global_cfg["command_gap"] or 0)
        if gap <= 0:
            await self.hass.services.async_call(
                COVER_DOMAIN, service, data, blocking=False, context=context
            )
            return
        await self._send_queued(service, data, context, gap)

    async def _send_queued(
        self, service: str, data: dict[str, Any], context: Context, gap: float
    ) -> None:
        async with self._cmd_lock:
            wait = self._last_cmd + gap - monotonic_time.monotonic()
            if wait > 0:
                await asyncio.sleep(wait)
            try:
                await self.hass.services.async_call(
                    COVER_DOMAIN, service, data, blocking=False, context=context
                )
            finally:
                self._last_cmd = monotonic_time.monotonic()

    # --- smoke alarm (emergency input) and panic -------------------------------

    def _subscribe_emergency(self) -> None:
        if self._unsub_emergency:
            self._unsub_emergency()
            self._unsub_emergency = None
        entities = [
            *self.global_cfg["emergency_entities"],
            *self.global_cfg["smoke_entities"],
            *self.global_cfg["panic_entities"],
            *self.global_cfg["storm_entities"],
            *self.global_cfg["hail_entities"],
        ]
        if entities:
            self._unsub_emergency = async_track_state_change_event(
                self.hass, entities, self._on_alarm_change
            )

    def _inputs_on(self, key: str) -> bool:
        for entity_id in self.global_cfg[key]:
            state = self.hass.states.get(entity_id)
            if state is not None and alarm_entity_on(entity_id.split(".", 1)[0], state.state):
                return True
        return False

    def emergency_input_on(self) -> bool:
        """One of the emergency / alarm or smoke inputs is on (an alarm panel: triggered)."""
        return self._inputs_on("emergency_entities") or self._inputs_on("smoke_entities")

    def panic_input_on(self) -> bool:
        """One of the panic inputs (switch, binary sensor ...) is on."""
        return self._inputs_on("panic_entities")

    def _warning(self, key: str) -> bool:
        level = self.global_cfg["warning_level"]
        for entity_id in self.global_cfg[key]:
            state = self.hass.states.get(entity_id)
            if state is not None and warning_on(entity_id.split(".", 1)[0], state.state, level):
                return True
        return False

    @callback
    def update_warnings(self, *, evaluate: bool = True, start: bool = False) -> None:
        """Storm and hail warnings: the covers with wind / hail protection react."""
        new = {"storm": self._warning("storm_entities"), "hail": self._warning("hail_entities")}
        if new == self.warnings:
            return
        for kind, on in new.items():
            if on and not self.warnings[kind] and not start:
                self.notifier.send(kind)
            elif not on and self.warnings[kind]:
                self.notifier.dismiss(kind)
        self.warnings = new
        _LOGGER.info("Weather warnings: %s", new)
        self.debug.log("asc", "warnings", **new)
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
        if evaluate:
            for controller in self.controllers.values():
                controller.notify()
                controller.evaluate(TRIGGER_PROTECTION, stagger=False)

    @property
    def emergency(self) -> bool:
        """Emergency: an input is on (smoke past its delay), or latched until reset."""
        return self._emergency_input or bool(self.data["global"].get("emergency"))

    @property
    def emergency_pending(self) -> datetime | None:
        """An input is on, the covers move at this time if it stays on (the earliest)."""
        due = [d for d in self._alarm_due.values() if d is not None]
        return min(due) if due else None

    @property
    def panic(self) -> bool:
        """Panic: an input is on, or it was (or a button was pressed) and is latched until reset."""
        return self._panic_input or bool(self.data["global"].get("panic"))

    @callback
    def _on_alarm_change(self, event: Event) -> None:
        entity_id = event.data.get("entity_id")
        if (
            entity_id in self.global_cfg["storm_entities"]
            or entity_id in self.global_cfg["hail_entities"]
        ):
            self.update_warnings()
        if entity_id in self.global_cfg["panic_entities"]:
            self._on_panic_change(event)
        if (
            entity_id in self.global_cfg["emergency_entities"]
            or entity_id in self.global_cfg["smoke_entities"]
        ):
            self._update_emergency()

    @callback
    def _update_emergency(self, *, start: bool = False) -> None:
        """Emergency / alarm and smoke inputs: each counts once it stayed on for its delay."""
        for kind in _ALARM_KINDS:
            entities_key, delay_key = _ALARM_KINDS[kind]
            if not self._inputs_on(entities_key):
                if self._alarm_unsub.get(kind) is not None:
                    # Silent again within the delay: nothing happens
                    self._cancel_alarm_delay(kind)
                    self.debug.log("asc", f"{kind}_cancelled")
                    async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
                self._alarm_confirmed[kind] = False
            elif not self._alarm_confirmed.get(kind) and self._alarm_unsub.get(kind) is None:
                minutes = self.global_cfg[delay_key] or 0
                if minutes:
                    self._alarm_due[kind] = dt_util.utcnow() + timedelta(minutes=minutes)
                    self._alarm_unsub[kind] = async_call_later(
                        self.hass, timedelta(minutes=minutes), partial(self._alarm_delay_over, kind)
                    )
                    self.debug.log("asc", f"{kind}_pending", minutes=minutes)
                    async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
                else:
                    self._alarm_confirmed[kind] = True
        self._set_emergency_input(any(self._alarm_confirmed.values()), evaluate=not start)

    @callback
    def _alarm_delay_over(self, kind: str, _now: datetime) -> None:
        self._alarm_unsub[kind] = None
        self._alarm_due[kind] = None
        self._alarm_confirmed[kind] = self._inputs_on(_ALARM_KINDS[kind][0])
        self._update_emergency()
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    def _cancel_alarm_delay(self, kind: str | None = None) -> None:
        for name in (kind,) if kind else tuple(_ALARM_KINDS):
            unsub = self._alarm_unsub.pop(name, None)
            if unsub is not None:
                unsub()
            self._alarm_due[name] = None

    def _set_emergency_input(self, on: bool, *, evaluate: bool = True) -> None:
        if on == self._emergency_input:
            return
        before = self.emergency
        self._emergency_input = on
        if on and self.global_cfg["emergency_latch"]:
            self.data["global"]["emergency"] = True
            self.save()
        if self.emergency != before and evaluate:
            self._emergency_changed()

    @callback
    def clear_emergency(self) -> None:
        """Reset a latched emergency (button)."""
        if self.data["global"].pop("emergency", None) is None:
            return
        self.save()
        if not self.emergency:
            self._emergency_changed()

    def _emergency_changed(self) -> None:
        if self.emergency:
            self.notifier.send(NOTIFY_EMERGENCY)
        else:
            self.notifier.dismiss(NOTIFY_EMERGENCY)
        _LOGGER.info("Emergency %s", "on" if self.emergency else "off")
        self.debug.log("asc", "emergency", active=self.emergency)
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
        for controller in self.controllers.values():
            controller.evaluate(TRIGGER_EMERGENCY, stagger=False)

    @callback
    def _on_panic_change(self, event: Event) -> None:
        entity_id = event.data["entity_id"]
        before = self.panic
        if entity_id.split(".", 1)[0] in PRESS_DOMAINS:
            old = event.data.get("old_state")
            new = event.data.get("new_state")
            if not pressed(old.state if old else None, new.state if new else None):
                return
            # A press has no "off": panic stays until the button Reset panic
            self.data["global"]["panic"] = True
            self.save()
        else:
            on = self.panic_input_on()
            if on == self._panic_input:
                return
            self._panic_input = on
            if on and self.global_cfg["panic_latch"]:
                self.data["global"]["panic"] = True
                self.save()
        if self.panic != before:
            self._panic_changed()

    @callback
    def clear_panic(self) -> None:
        """Reset a latched panic (button)."""
        if self.data["global"].pop("panic", None) is None:
            return
        self.save()
        if not self.panic:
            self._panic_changed()

    def _panic_changed(self) -> None:
        if self.panic:
            self.notifier.send(NOTIFY_PANIC)
        else:
            self.notifier.dismiss(NOTIFY_PANIC)
        _LOGGER.info("Panic %s", "on" if self.panic else "off")
        self.debug.log("asc", "panic", active=self.panic)
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
        for controller in self.controllers.values():
            controller.evaluate(TRIGGER_PANIC, stagger=False)

    def forecast(self, entity_id: str) -> float | None:
        """Forecast maximum temperature of today (refreshed in the background)."""
        entry = self.forecasts.get(entity_id)
        if entry is None or monotonic_time.monotonic() - entry[0] > FORECAST_SECONDS:
            self._refresh_forecast(entity_id)
        return entry[1] if entry else None

    def forecast_low(self, entity_id: str) -> float | None:
        """Forecast lowest temperature of today."""
        self.forecast(entity_id)
        entry = self.forecasts.get(entity_id)
        return entry[3] if entry else None

    def forecast_range(self, cfg: Mapping[str, Any]) -> tuple[float | None, float | None]:
        """Highest and lowest temperature of today (sensors, else the weather entity)."""
        high = _number(self.hass, cfg["forecast_sensor"])
        low = _number(self.hass, cfg["forecast_low_sensor"])
        weather = cfg["weather_entity"]
        if weather:
            if high is None:
                high = self.forecast(weather)
            if low is None:
                low = self.forecast_low(weather)
        return high, low

    def forecast_condition(self, entity_id: str) -> str | None:
        """Forecast condition of today (e.g. sunny)."""
        self.forecast(entity_id)
        entry = self.forecasts.get(entity_id)
        return entry[2] if entry else None

    def forecast_today(self, cfg: Mapping[str, Any]) -> tuple[float | None, str | None]:
        """Maximum temperature and condition of today (forecast sensor, weather entity)."""
        temp = _number(self.hass, cfg["forecast_sensor"])
        condition = None
        if cfg["weather_entity"]:
            if temp is None:
                temp = self.forecast(cfg["weather_entity"])
            condition = self.forecast_condition(cfg["weather_entity"])
        return temp, condition

    def sunny(self, cfg: Mapping[str, Any]) -> bool | None:
        """Weather now is one of the shading weather conditions (None without weather)."""
        weather = _state_value(self.hass, cfg["weather_entity"])
        if weather is None:
            return None
        return weather in cfg["shading_weather_conditions"]

    def group_shading(self, group: str | None) -> int | None:
        """Lowest shading position of the covers of a group (None: nobody shades)."""
        if not group:
            return None
        values = [
            c.shade_own
            for c in self.controllers.values()
            if c.cfg["shading_group"] == group and c.shade_own is not None and not c.awning
        ]
        return min(values) if values else None

    def group_changed(self, group: str, source: CoverController) -> None:
        """The shading position of one cover of a group changed: the others follow."""
        lowest = self.group_shading(group)
        if self._groups.get(group) == lowest:
            return
        self._groups[group] = lowest
        for controller in list(self.controllers.values()):
            if (
                controller is not source
                and controller.cfg["shading_group"] == group
                and controller.shade_own is not None
            ):
                self.hass.loop.call_soon(controller.evaluate, TRIGGER_SHADING)

    def day_progress(self, now: datetime) -> float | None:
        """Share of the day between sunrise (0) and sunset (1); None at night."""
        day = now.astimezone(dt_util.get_default_time_zone()).date()
        if self._day_cache is None or self._day_cache[0] != day:
            self._day_cache = (
                day,
                self.sun.morning(day, TWILIGHT_REAL),
                self.sun.evening(day, TWILIGHT_REAL),
            )
        _day, rise, sunset = self._day_cache
        if rise is None or sunset is None or sunset <= rise or not rise <= now <= sunset:
            return None
        return (now - rise) / (sunset - rise)

    def stagger(self, delay: float) -> float:
        """Extra wait so that drives start at least ``drive_stagger`` seconds apart."""
        gap = self.global_cfg["drive_stagger"]
        if gap <= 0:
            return 0.0
        now = monotonic_time.monotonic()
        self._slots = [slot for slot in self._slots if slot > now - gap]
        at = now + delay
        for slot in sorted(self._slots):
            if abs(at - slot) < gap:
                at = slot + gap
        self._slots.append(at)
        return at - now - delay

    def _refresh_forecast(self, entity_id: str) -> None:
        if entity_id in self._forecast_pending:
            return
        self._forecast_pending.add(entity_id)
        self.entry.async_create_background_task(
            self.hass, self._async_fetch_forecast(entity_id), f"{DOMAIN} forecast {entity_id}"
        )

    async def _async_fetch_forecast(self, entity_id: str) -> None:
        value: float | None = None
        condition: str | None = None
        low: float | None = None
        try:
            response = await self.hass.services.async_call(
                "weather",
                "get_forecasts",
                {ATTR_ENTITY_ID: entity_id, "type": "daily"},
                blocking=True,
                return_response=True,
            )
            forecasts = (response or {}).get(entity_id, {}).get("forecast", [])
            today = dt_util.now(self.tz).date()
            for item in forecasts:
                when = dt_util.parse_datetime(str(item.get("datetime", "")))
                if when is None or dt_util.as_local(when).date() == today:
                    value = item.get("temperature")
                    condition = item.get("condition")
                    low = item.get("templow")
                    break
            if value is None and forecasts:
                value = forecasts[0].get("temperature")
                condition = forecasts[0].get("condition")
                low = forecasts[0].get("templow")
            value = float(value) if value is not None else None
            low = float(low) if low is not None else None
        except Exception as err:  # noqa: BLE001 - weather may be unavailable
            _LOGGER.warning("Forecast of %s not readable: %s", entity_id, err)
        finally:
            self._forecast_pending.discard(entity_id)
        self.forecasts[entity_id] = (monotonic_time.monotonic(), value, condition, low)

    def structure(self) -> set[str]:
        """Return the subentry ids and the blinds; a change needs a reload."""
        blinds = {
            f"{sub_id}:blind"
            for sub_id, sub in self.entry.subentries.items()
            if sub.data.get(CONF_SETTINGS, {}).get("cover_type") == TYPE_BLIND
        }
        # Setting entities switched off or on: created or removed at the reload
        entities = {"setting_entities"} if self.global_cfg["setting_entities"] else set()
        return set(self.entry.subentries) | blinds | entities

    def _make_sun(self) -> SunCalculator:
        cfg = self.hass.config
        return SunCalculator(
            Location(cfg.latitude, cfg.longitude, cfg.elevation, dt_util.get_default_time_zone())
        )

    @property
    def tz(self):
        """Local time zone."""
        return dt_util.get_default_time_zone()

    # --- life cycle ---------------------------------------------------------

    async def async_start(self) -> None:
        """Load state and start all controllers."""
        self.debug.set_enabled(self.global_cfg["debug_log"])
        device = dr.async_get(self.hass).async_get_or_create(
            config_entry_id=self.entry.entry_id,
            identifiers={(DOMAIN, self.entry.entry_id)},
            name="AutoShuttersControl",
            manufacturer="AutoShuttersControl for HA (ASC)",
            model="AutoShuttersControl",
            entry_type=dr.DeviceEntryType.SERVICE,
        )
        self.central_device_id = device.id
        stored = await self.store.async_load()
        if stored:
            self.data = stored
        self.data.setdefault("global", {})
        self.data.setdefault("covers", {})
        # Random number for the holiday shifts: the same times after a restart
        self.data["global"].setdefault("seed", random.getrandbits(32))
        # Last time Home Assistant ran (for catching up missed drives)
        self.previous_alive = _parse(self.data["global"].get("alive"))
        self.data["global"]["alive"] = _iso(dt_util.utcnow())
        await self.async_load_texts()
        for key, value in self.data["global"].get("switches", {}).items():
            if key in self.switches:
                self.switches[key] = bool(value)

        for sub_id, sub in self.entry.subentries.items():
            if sub.subentry_type != SUBENTRY_COVER:
                continue
            state = self.data["covers"].setdefault(sub_id, {})
            controller = CoverController(
                self, sub_id, sub.data[CONF_COVER_ENTITY], sub.title, state
            )
            self.controllers[sub_id] = controller
        # Forget state of removed covers
        for sub_id in list(self.data["covers"]):
            if sub_id not in self.controllers:
                self.data["covers"].pop(sub_id)

        # Issues of covers that no longer exist
        registry = ir.async_get(self.hass)
        for domain, issue_id in list(registry.issues):
            if domain == DOMAIN and issue_id.startswith("check_"):
                if not any(issue_id.endswith(f"_{sub_id}") for sub_id in self.controllers):
                    ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        for controller in self.controllers.values():
            await controller.async_compile()
            controller.async_start()
        self._subscribe_residents()
        self._subscribe_emergency()
        self.notifier.async_setup()
        self.update_warnings(start=True)
        self._update_emergency(start=True)
        self._panic_input = self.panic_input_on()
        self.global_protection(dt_util.utcnow())
        self.sample_temperature(dt_util.utcnow())

        self._unsubs.append(
            async_track_time_change(self.hass, self._midnight, hour=0, minute=0, second=5)
        )
        self._unsubs.append(self.hass.bus.async_listen(EVENT_CORE_CONFIG_UPDATE, self._core_config))
        self._unsubs.append(
            async_track_time_interval(self.hass, self._tick, timedelta(seconds=TICK_SECONDS))
        )
        self._unsubs.append(self.hass.bus.async_listen(EVENT_HOMEASSISTANT_STOP, self._ha_stop))
        self._alive_saved = monotonic_time.monotonic()

    @callback
    def _ha_stop(self, _event: Event) -> None:
        """Write the exact alive time at shutdown (the store flushes it at its final write)."""
        self.data["global"]["alive"] = _iso(dt_util.utcnow())
        self.save()

    @callback
    def _tick(self, now: datetime) -> None:
        self.data["global"]["alive"] = _iso(dt_util.utcnow())
        # Every other save writes the current alive time too
        if monotonic_time.monotonic() - self._alive_saved >= ALIVE_SAVE_SECONDS:
            self.save()
        self.global_protection(now)
        self.sample_temperature(now)
        self.pause_tick(now)
        for controller in self.controllers.values():
            controller.pause_tick(now)
            controller.tick()

    @property
    def pause_until(self) -> datetime | None:
        """End of the global pause (only with a pause duration)."""
        if not self.switches[SWITCH_PAUSE]:
            return None
        return _parse(self.data["global"].get("pause_until"))

    @callback
    def pause_tick(self, now: datetime) -> None:
        """End the global pause when its time is over."""
        until = self.pause_until
        if until is not None and now >= until:
            self.set_switch(SWITCH_PAUSE, False)

    @callback
    def global_protection(self, now: datetime) -> None:
        cfg = self.global_cfg
        changed = False
        rain = as_value(_state_value(self.hass, cfg["rain_sensor"]))
        wind = _number(self.hass, cfg["wind_sensor"])
        temp = _number(self.hass, cfg["outdoor_temperature_sensor"])
        for kind in (RAIN, WIND, FROST):
            old = self.global_protect[kind]
            raw = protection_raw(cfg, kind, rain, wind, temp, old.active)
            new = protection_step(old, raw, now, *protection_delays(cfg, kind))
            if new.active != old.active:
                changed = True
            if new != old:
                self.debug.log(
                    "asc",
                    f"global_{kind}",
                    sensor_rain=rain,
                    sensor_wind=wind,
                    sensor_temp=temp,
                    raw=raw,
                    active_before=old.active,
                    active=new.active,
                    pending_since=new.pending_since,
                    delays=protection_delays(cfg, kind),
                )
            self.global_protect[kind] = new
        if changed:
            async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    # --- winter (24 hour mean of the outdoor temperature) -----------------------

    @callback
    def sample_temperature(self, _now: datetime | None = None) -> None:
        """Keep one outdoor temperature every 10 minutes for the last 24 hours."""
        now = dt_util.utcnow()
        temp = _number(self.hass, self.global_cfg["outdoor_temperature_sensor"])
        samples = self.data["global"].setdefault("temps", [])
        cutoff = now - timedelta(hours=24)
        samples[:] = [s for s in samples if (_parse(s[0]) or now) >= cutoff]
        last = _parse(samples[-1][0]) if samples else None
        if temp is not None and (last is None or now - last >= WINTER_SAMPLE):
            samples.append([_iso(now), temp])
        limit = self.global_cfg["winter_temp"]
        mean = self.winter_mean()
        old = bool(self.data["global"].get("winter"))
        new = old
        if limit is None:
            new = False
        elif mean is not None:
            new = mean < (limit + WINTER_HYSTERESIS if old else limit)
        if new != old:
            self.data["global"]["winter"] = new
            self.save()
            async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    def winter_mean(self) -> float | None:
        """Mean outdoor temperature of the last 24 hours."""
        samples = self.data["global"].get("temps") or []
        if not samples:
            return None
        return round(sum(float(v) for _, v in samples) / len(samples), 1)

    @property
    def winter(self) -> bool:
        """The 24 hour mean is below the winter limit."""
        return bool(self.data["global"].get("winter"))

    def holiday_shift(self, key: str, minutes: int, direction: str, day: date) -> int:
        """Holiday: random shift of a drive, the same for a day after every restart."""
        if not self.switches[SWITCH_HOLIDAY] or minutes <= 0:
            return 0
        seed = self.data["global"].get("seed", 0)
        rng = random.Random(f"{seed}-{key}-{day.isoformat()}-{direction}")  # noqa: S311
        return rng.randint(-minutes, minutes)

    async def async_holiday_events(
        self, entity_id: str, *, force: bool = False
    ) -> list[dict[str, Any]]:
        """Events of a holiday calendar from yesterday on (cached for all covers)."""
        lock = self._holiday_locks.setdefault(entity_id, asyncio.Lock())
        async with lock:
            cached = self._holiday_events.get(entity_id)
            if cached and not force and monotonic_time.monotonic() - cached[0] < HOLIDAY_CACHE:
                return cached[1]
            today = dt_util.now(self.tz).date()
            start = datetime.combine(today - timedelta(days=1), datetime.min.time(), tzinfo=self.tz)
            try:
                response = await self.hass.services.async_call(
                    "calendar",
                    "get_events",
                    {
                        ATTR_ENTITY_ID: entity_id,
                        "start_date_time": start.isoformat(),
                        "end_date_time": (start + timedelta(days=HOLIDAY_DAYS)).isoformat(),
                    },
                    blocking=True,
                    return_response=True,
                )
            except Exception as err:  # noqa: BLE001 - calendar may be unavailable
                _LOGGER.warning("Holiday calendar %s not readable: %s", entity_id, err)
                return cached[1] if cached else []
            events = list((response or {}).get(entity_id, {}).get("events", []))
            self._holiday_events[entity_id] = (monotonic_time.monotonic(), events)
            return events

    async def async_schedule_plan(
        self, entity_id: str, *, force: bool = False
    ) -> dict[int, list[tuple[dt_time, dt_time]]]:
        """Weekly plan of a schedule helper (cached for all covers)."""
        lock = self._holiday_locks.setdefault(entity_id, asyncio.Lock())
        async with lock:
            cached = self._schedules.get(entity_id)
            if cached and not force and monotonic_time.monotonic() - cached[0] < HOLIDAY_CACHE:
                return cached[1]
            try:
                response = await self.hass.services.async_call(
                    "schedule",
                    "get_schedule",
                    {ATTR_ENTITY_ID: entity_id},
                    blocking=True,
                    return_response=True,
                )
            except Exception as err:  # noqa: BLE001 - helper may be missing
                _LOGGER.warning("Schedule helper %s not readable: %s", entity_id, err)
                return cached[1] if cached else {}
            plan = schedule_plan((response or {}).get(entity_id) or {})
            self._schedules[entity_id] = (monotonic_time.monotonic(), plan)
            return plan

    def schedule_plan_cached(self, entity_id: str) -> dict[int, list[tuple[dt_time, dt_time]]]:
        """Plan of a schedule helper as last read (empty until read)."""
        cached = self._schedules.get(entity_id)
        return cached[1] if cached else {}

    @callback
    def release_deferred(self, controllers=None) -> None:
        """Advent: do the deferred evening drives now."""
        for controller in controllers or self.controllers.values():
            controller.release_advent()

    async def async_stop(self) -> None:
        """Stop everything and save."""
        self.debug.set_enabled(False)
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._unsub_residents:
            self._unsub_residents()
            self._unsub_residents = None
        if self._unsub_emergency:
            self._unsub_emergency()
            self._unsub_emergency = None
        self._cancel_alarm_delay()
        for controller in self.controllers.values():
            controller.async_stop()
        await self.store.async_save(self.data)

    async def async_covers_changed(self, added: list[str], removed: list[str]) -> None:
        """Covers were added or removed: only those are set up or stopped.

        Home Assistant removes the entities and devices of a removed subentry
        itself. The other covers keep running (a reload of the whole entry took
        seconds with many covers).
        """
        for sub_id in removed:
            controller = self.controllers.pop(sub_id, None)
            if controller is not None:
                controller.async_stop()
            self.data["covers"].pop(sub_id, None)
            registry = ir.async_get(self.hass)
            for domain, issue_id in list(registry.issues):
                if (
                    domain == DOMAIN
                    and issue_id.startswith("check_")
                    and issue_id.endswith(f"_{sub_id}")
                ):
                    ir.async_delete_issue(self.hass, DOMAIN, issue_id)
        new: list[CoverController] = []
        for sub_id in added:
            sub = self.entry.subentries[sub_id]
            state = self.data["covers"].setdefault(sub_id, {})
            controller = CoverController(
                self, sub_id, sub.data[CONF_COVER_ENTITY], sub.title, state
            )
            self.controllers[sub_id] = controller
            new.append(controller)
        for controller in new:
            await controller.async_compile()
            controller.async_start()
            for add in self.cover_adders:
                add(controller)
        self.save()
        self.async_reconfigure()
        async_dispatcher_send(self.hass, SIGNAL_COVERS_CHANGED)

    @callback
    def async_reconfigure(self) -> None:
        """Settings changed without new or removed subentries.

        Only covers whose settings, profile, name or entity changed are set up
        again: with many covers that keeps saving one value quick.
        """
        self.debug.set_enabled(self.global_cfg["debug_log"])
        changed: list[str] = []
        for controller in self.controllers.values():
            sub = self.entry.subentries[controller.subentry_id]
            if (
                controller.name == sub.title
                and controller.sub_data == sub.data
                and controller.profile_unchanged()
                and self.resolve_cover(controller.subentry_id).same_as(controller.cfg)
            ):
                continue
            controller.name = sub.title
            changed.append(controller.cover_entity)
            controller.async_reconfigure(sub.data[CONF_COVER_ENTITY])
            self.entry.async_create_background_task(
                self.hass, controller.async_compile(), f"{DOMAIN} compile {controller.cover_entity}"
            )
        self._subscribe_residents()
        self._subscribe_emergency()
        self.update_warnings()
        self.debug.log("asc", "settings_changed", covers_set_up_again=changed)
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    async def async_load_texts(self) -> None:
        """Texts of the logbook entries in the language of Home Assistant."""
        self.texts = await self.async_texts(self.hass.config.language)

    async def async_load_icons(self) -> None:
        """Icons for the overview page (read once, when the page asks the first time)."""
        if not self.icons:
            self.icons = await self.hass.async_add_executor_job(_load_icons)

    def icon(self, platform: str, key: str, state: Any = None) -> str | None:
        """Icon of one of our entities in a state (as in icons.json)."""
        entry = self.icons.get(platform, {}).get(key)
        if not entry:
            return None
        if state is not None:
            icon = entry.get("state", {}).get(str(state))
            if icon:
                return icon
        return entry.get("default")

    def sun_path(self, day: date) -> list[SunPoint]:
        """The sun over a local day every 10 minutes (timeline and compass of the overview)."""
        if self._sun_path is None or self._sun_path[0] != day:
            self._sun_path = (day, day_path(self.sun.azimuth, self.sun.elevation, day, self.tz))
        return self._sun_path[1]

    async def async_texts(self, language: str | None) -> dict[str, str]:
        """Texts in one language (the overview uses the language of the user)."""
        if not language or language == self.hass.config.language and self.texts:
            return self.texts
        texts: dict[str, str] = {}
        for category in ("entity", "exceptions", "selector", "options", "config_subentries"):
            texts.update(
                await translation.async_get_translations(self.hass, language, category, [DOMAIN])
            )
        prefix = f"component.{DOMAIN}."
        return {k.removeprefix(prefix): v for k, v in texts.items()}

    def text(self, key: str, **values: Any) -> str:
        """Translated text (falls back to the key)."""
        template = self.texts.get(key)
        if template is None:
            return key.rsplit(".", 1)[-1]
        try:
            return template.format(**values)
        except (KeyError, IndexError, ValueError):
            return template

    @callback
    def _midnight(self, _now: datetime) -> None:
        for controller in list(self.controllers.values()):
            # A period of the alternative profile may begin or end today
            controller.check_profile()
        self.recalculate()

    @callback
    def _core_config(self, _event: Event) -> None:
        self.sun = self._make_sun()
        self.recalculate()

    @callback
    def recalculate(self) -> None:
        """Recalculate all schedules."""
        for controller in self.controllers.values():
            controller.recalculate()

    @callback
    def save(self) -> None:
        """Save the state later."""
        self._alive_saved = monotonic_time.monotonic()
        self.data["global"]["switches"] = dict(self.switches)
        self.store.async_delay_save(lambda: self.data, STORE_SAVE_DELAY)

    # --- summary (overview page) -----------------------------------------------

    def label(self, key: str, texts: Mapping[str, str] | None = None) -> str:
        """Translated label of a setting."""
        texts = self.texts if texts is None else texts
        setting = BY_KEY.get(key)
        if setting is not None:
            step = text_step(key)
            text = texts.get(f"options.step.{step}.data.{key}") or texts.get(
                f"config_subentries.cover.step.{step}.data.{key}"
            )
            if text:
                return text
        return key

    def help_text(self, key: str, texts: Mapping[str, str] | None = None) -> str:
        """Translated description of a setting (tooltip), without placeholders."""
        texts = self.texts if texts is None else texts
        step = text_step(key)
        text = texts.get(f"options.step.{step}.data_description.{key}") or texts.get(
            f"config_subentries.cover.step.{step}.data_description.{key}", ""
        )
        lines = [line for line in text.split("\n") if not line.strip().startswith("↳")]
        return re.sub(r"\{[^}]*\}", "", " ".join(lines)).strip()

    def option_text(self, key: str, value: Any, texts: Mapping[str, str] | None = None) -> Any:
        """Translated option of a select setting."""
        if value is None:
            return None
        return (self.texts if texts is None else texts).get(
            f"selector.{key}.options.{value}", value
        )

    def state_text(
        self, platform: str, key: str, value: Any, texts: Mapping[str, str] | None = None
    ) -> Any:
        """Translated state of one of our entities (e.g. a drive reason)."""
        if value is None:
            return None
        return (self.texts if texts is None else texts).get(
            f"entity.{platform}.{key}.state.{value}", value
        )

    def entity_info(self, entity_id: str) -> dict[str, Any]:
        """Name, state and unit of an entity for the overview."""
        state = self.hass.states.get(entity_id)
        if state is None:
            return {"entity_id": entity_id, "name": None, "state": None, "unit": None}
        return {
            "entity_id": entity_id,
            "name": state.name,
            "state": state.state,
            "unit": state.attributes.get("unit_of_measurement"),
            "changed": _iso(state.last_changed),
        }

    def linked_entities(self, texts: Mapping[str, str] | None = None) -> list[dict[str, Any]]:
        """Every entity a setting refers to, with its value and who uses it (ASC NOTIFYDEV).

        Entities of the global settings come first.
        """
        texts = self.texts if texts is None else texts
        found: dict[tuple[str, str], list[str]] = {}

        def add(cfg: Mapping[str, Any], who: str) -> None:
            for setting in SETTINGS:
                if not setting.active or setting.kind not in (ENTITY, ENTITIES):
                    continue
                if isinstance(cfg, ResolvedConfig) and cfg.derived(setting.key):
                    # Only taken over from the general field: listed there
                    continue
                for entity_id in _entities(cfg[setting.key]):
                    users = found.setdefault((entity_id, setting.key), [])
                    if who not in users:
                        users.append(who)

        add(self.global_cfg, "")  # "" = global settings
        for controller in self.controllers.values():
            add(controller.cfg, controller.name)
            switch = self.entry.subentries[controller.subentry_id].data.get(CONF_PROFILE_SWITCH)
            if switch:
                users = found.setdefault((switch, CONF_PROFILE_SWITCH), [])
                users.append(controller.name)
        # One row per entity; several settings with the same entity are combined
        by_entity: dict[str, list[dict[str, Any]]] = {}
        for (entity_id, key), users in sorted(found.items(), key=lambda item: item[0]):
            users.sort(key=lambda who: (who != "", who))
            by_entity.setdefault(entity_id, []).append(
                {
                    "targets": [
                        {"setting": other, "setting_name": self.label(other, texts)}
                        for other in link_targets(key, entity_id)
                    ],
                    "setting": key,
                    "setting_name": self.label(key, texts)
                    if key != CONF_PROFILE_SWITCH
                    else texts.get(
                        "config_subentries.cover.step.base.data.profile_switch_entity", key
                    ),
                    "used_by": users,
                }
            )
        rows = []
        for entity_id, settings in by_entity.items():
            users = sorted(
                {who for item in settings for who in item["used_by"]},
                key=lambda who: (who != "", who),
            )
            rows.append(
                {
                    **self.entity_info(entity_id),
                    "setting": settings[0]["setting"],
                    "setting_name": ", ".join(item["setting_name"] for item in settings),
                    "settings": settings,
                    "used_by": users,
                }
            )
        rows.sort(key=lambda row: ("" not in row["used_by"], row["entity_id"]))
        return rows

    # --- onboarding (welcome checklist on the overview page) -------------------

    def onboarding(self) -> dict[str, Any]:
        """Steps of the welcome checklist; each one is checked from the configuration."""
        flags = self.data["global"].get("onboarding", {})
        cfg = self.global_cfg
        sensors = any(
            _entities(cfg[s.key])
            for s in SETTINGS
            if s.active and s.section == SEC_SENSORS and s.kind in (ENTITY, ENTITIES)
        )
        windows = any(
            _entities(c.cfg[key])
            for c in self.controllers.values()
            for key in ("window_open_sensor", "window_tilted_sensor", "window_state_sensor")
        )
        drove = any(
            (c.state.get("last") or {}).get("reason") not in (None, REASON_MANUAL)
            or c.state.get("simulated")
            for c in self.controllers.values()
        )
        registry = er.async_get(self.hass)
        steps = {
            "covers": bool(self.controllers),
            "sensors": sensors,
            "first_drive": drove,
            "card": bool(flags.get("card")),
            "windows": windows,
        }
        # open: shown; later: folded to a link; hidden: gone (also when every step is done)
        view = flags.get("view", ONBOARDING_OPEN)
        if all(steps.values()) and not flags.get("restarted"):
            view = ONBOARDING_HIDDEN
        return {
            "view": view,
            "steps": steps,
            "simulation_entity": registry.async_get_entity_id(
                "switch", DOMAIN, f"{self.entry.entry_id}_global_simulation"
            ),
        }

    def onboarding_flag(self, key: str, value: Any = True) -> None:
        """Remember what the configuration does not show (card seen, view of the list)."""
        flags = self.data["global"].setdefault("onboarding", {})
        if key == "view" and value != ONBOARDING_OPEN:
            # Folded or hidden by the user: done steps hide the list again
            flags.pop("restarted", None)
        if flags.get(key) != value:
            flags[key] = value
            self.save()

    def restart_onboarding(self) -> None:
        """Show the welcome checklist again, also when every step is done (button)."""
        flags = self.data["global"].setdefault("onboarding", {})
        flags["view"] = ONBOARDING_OPEN
        flags["restarted"] = True
        self.save()
        persistent_notification.async_create(
            self.hass,
            self.text("exceptions.onboarding_restarted.message"),
            title=self.text("exceptions.onboarding_title.message"),
            notification_id=f"{DOMAIN}_onboarding",
        )

    def globals_summary(self, texts: Mapping[str, str] | None = None) -> list[dict[str, Any]]:
        """The global settings by page, for the tab *Global* of the overview page."""
        texts = self.texts if texts is None else texts
        cfg = self.global_cfg
        own = self.global_settings
        sections = []
        for section in sections_for(LEVEL_GLOBAL):
            rows = []
            for setting in settings_for(LEVEL_GLOBAL, section):
                if setting_hidden(setting, LEVEL_GLOBAL, own, cfg):
                    continue
                rows.append(self._global_row(setting.key, cfg[setting.key], cfg, texts))
            if rows:
                sections.append(
                    {
                        "section": section,
                        "title": texts.get(f"options.step.init.menu_options.{section}", section),
                        "rows": rows,
                    }
                )
        return sections

    def _global_row(
        self, key: str, value: Any, cfg: ResolvedConfig, texts: Mapping[str, str]
    ) -> dict[str, Any]:
        setting = BY_KEY[key]
        kind = setting.kind
        text: Any = None
        if kind == SELECT:
            text = self.option_text(key, value, texts)
        elif kind == MULTI:
            text = [self.option_text(key, v, texts) for v in value or ()]
        elif kind in (ENTITY, ENTITIES):
            ids = [value] if isinstance(value, str) else list(value or ())
            text = [self.entity_info(e) for e in ids if e]
        elif kind in (CONDITION, ACTION):
            value = len(value or ())
        if isinstance(value, dt_time):
            value = value.strftime("%H:%M")
        elif isinstance(value, tuple):
            value = list(value)
        return {
            "key": key,
            "label": self.label(key, texts),
            "help": self.help_text(key, texts),
            "kind": kind,
            "unit": setting.unit,
            "value": value,
            "text": text,
            # Set in the global settings, else the default
            "own": cfg.source(key) == LEVEL_GLOBAL,
        }

    def summary(self, texts: Mapping[str, str] | None = None) -> dict[str, Any]:
        """Configuration and information summary of all covers (as ASC in FHEM).

        ``texts``: translations in the language of the user (default: of Home Assistant).
        """
        texts = self.texts if texts is None else texts
        now = dt_util.utcnow()
        cfg = self.global_cfg
        temp, condition = self.forecast_today(cfg)
        return {
            "time": _iso(now),
            "global": {
                "switches": dict(self.switches),
                "switch_entities": self._switch_entities(),
                "lock_options": [
                    {"value": mode, "label": self.state_text("select", "lock", mode, texts)}
                    for mode in LOCK_MODES
                ],
                "house_status": self.state_text(
                    "sensor", "house_status", self.house_status(now), texts
                ),
                "sun_azimuth": round(self.sun.azimuth(now), 1),
                "sun_elevation": round(self.sun.elevation(now), 1),
                "forecast": temp,
                "forecast_condition": condition,
                # Header: water protection (any cover) instead of the rain protection
                "protections": {
                    RAIN_WINDOW: any(
                        c.protections()[RAIN_WINDOW] for c in self.controllers.values()
                    ),
                    **{k: v.active for k, v in self.global_protect.items() if k != RAIN},
                    **self.warnings,
                },
                "brightness": self.global_brightness(),
                "weather": {
                    "temperature": self._reading(cfg["outdoor_temperature_sensor"]),
                    "wind": self._reading(cfg["wind_sensor"]),
                    "rain": self._reading(cfg["rain_sensor"]),
                },
                "day": self.day_type(now),
                "winter": (
                    None
                    if cfg["winter_temp"] is None
                    else {"active": self.winter, "mean": self.winter_mean()}
                ),
                "alt_profiles": self.alt_profiles(),
                "sun_times": self.sun_times(now),
                "pause_until": _iso(self.pause_until),
                # Easy or expert view of the settings: default view of the overview page
                "view": VIEW_EASY if view_easy(self.global_settings) else VIEW_EXPERT,
                # Compass: the sun of today above the horizon
                "sun_path": [
                    {"t": _iso(p.when), "az": p.azimuth, "el": p.elevation}
                    for p in self.sun_path(now.astimezone(self.tz).date())
                    if p.elevation > -1
                ],
                "icons": {
                    "protections": {
                        **{
                            k: self.icon("sensor", "last_reason", k)
                            for k in ("rain", "rain_window", "wind", "hail")
                        },
                        "storm": "mdi:weather-lightning-rainy",
                        "frost": self.icon("sensor", "blocked_by", "frost"),
                    },
                    "house": self.icon("sensor", "house_status", self.house_status(now)),
                },
            },
            "covers": [
                c.summary(texts) for c in sorted(self.controllers.values(), key=lambda c: c.name)
            ],
            "entities": self.linked_entities(texts),
            "onboarding": self.onboarding(),
        }

    def _reading(self, entity_id: str | None) -> dict[str, Any] | None:
        """State and unit of a sensor for the header of the overview page."""
        if not entity_id:
            return None
        state = self.hass.states.get(entity_id)
        if state is None or state.state in _UNUSABLE:
            return {"entity_id": entity_id, "state": None, "unit": None}
        return {
            "entity_id": entity_id,
            "state": state.state,
            "unit": state.attributes.get("unit_of_measurement"),
        }

    def day_type(self, now: datetime) -> str:
        """Kind of today: vacation (switch Holiday), holiday (calendar), workday or free."""
        if self.switches[SWITCH_HOLIDAY]:
            return "vacation"
        today = now.astimezone(self.tz).date()
        if any(c.is_holiday(today) for c in self.controllers.values()):
            return "holiday"
        sensor = self.global_cfg["workday_sensor"]
        state = self.hass.states.get(sensor) if sensor else None
        if state is not None and state.state in ("on", "off"):
            return "workday" if state.state == "on" else "free"
        return "workday" if today.weekday() < 5 else "free"

    def alt_profiles(self) -> list[dict[str, str | None]]:
        """Covers that use their alternative profile now."""
        out = []
        for c in sorted(self.controllers.values(), key=lambda c: c.name):
            data = self.entry.subentries[c.subentry_id].data
            if c.profile and c.profile != data.get(CONF_PROFILE):
                out.append({"cover": c.name, "profile": c.profile_name})
        return out

    def sun_times(self, now: datetime) -> dict[str, str | None]:
        """Sunrise and sunset today."""
        today = now.astimezone(self.tz).date()
        return {
            "rise": _iso(self.sun.morning(today, TWILIGHT_REAL)),
            "set": _iso(self.sun.evening(today, TWILIGHT_REAL)),
        }

    def pause_for(self, minutes: int) -> None:
        """Switch the global pause on for a number of minutes."""
        self.set_switch(SWITCH_PAUSE, True)
        self.data["global"]["pause_until"] = _iso(dt_util.utcnow() + timedelta(minutes=minutes))
        self.save()
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)

    def global_brightness(self) -> int | None:
        """Current brightness (lx) of the global brightness sensors, if any.

        W/m² sensors count with the irradiance factor, several sensors are combined
        as set (highest, lowest or average).
        """
        cfg = self.global_cfg
        values = []
        for entity_id in cfg["brightness_sensor"] or ():
            value = _number(self.hass, entity_id)
            if value is None:
                continue
            state = self.hass.states.get(entity_id)
            if state is not None and is_irradiance(state):
                value *= cfg["irradiance_factor"]
            values.append(value)
        result = combine(values, cfg["brightness_combine"])
        return None if result is None else round(result)

    def _switch_entities(self) -> dict[str, str | None]:
        """Entity ids of the global switches (toggles on the overview page)."""
        registry = er.async_get(self.hass)
        return {
            key: registry.async_get_entity_id(
                "switch", DOMAIN, f"{self.entry.entry_id}_global_{key}"
            )
            for key in self.switches
        }

    def summary_markdown(self) -> dict[str, str]:
        """Rows of the overview tables in the options (markdown, see options.step.summary)."""
        data = self.summary()
        tz = self.tz

        def cell(value: Any) -> str:
            if value is None or value == "":
                return "–"
            return str(value).replace("|", "/").replace("\n", " ")

        def when(iso: str | None, with_date: bool = True) -> str:
            moment = _parse(iso)
            if moment is None:
                return "–"
            local = moment.astimezone(tz)
            return local.strftime("%d.%m. %H:%M" if with_date else "%H:%M")

        def pos(value: Any) -> str:
            return "–" if value is None else f"{round(float(value))} %"

        def name(key: str, platform: str = "binary_sensor") -> str:
            return self.texts.get(f"entity.{platform}.{key}.name", key)

        def row(key: str) -> str:
            return self.texts.get(f"selector.summary_row.options.{key}", key)

        covers = []
        for c in data["covers"]:
            notes = []
            if not c["automatic"]:
                notes.append(f"{name('cover_automatic', 'switch')} –")
            if c["paused"]:
                notes.append(name("cover_pause", "switch"))
            if c["simulation"]:
                notes.append(name("cover_simulation", "switch"))
            if c["guest"]:
                notes.append(name("guest"))
            if c["override_until"]:
                notes.append(f"{name('manual_override')} {when(c['override_until'], False)}")
            if c["quiet"]:
                notes.append(name("quiet"))
            if c["hot_day"]:
                notes.append(name("hot_day"))
            notes.extend(name(f"protection_{p}") for p in c["protections"])
            shading = cell(c["shading"])
            if c["shading_since"]:
                shading += f" {when(c['shading_since'], False)}"
            last = "–"
            if c["last_reason"]:
                last = f"{cell(c['last_reason'])} {pos(c['last_position'])}, {when(c['last_time'])}"
            target = f"{cell(c['target'])} {pos(c['target_position'])}"
            if c["blocked_by"]:
                target += f" ({cell(c['blocked_by'])})"
            title = f"**{cell(c['name'])}**"
            if c["profile"]:
                title += f" · {row('profile')} {cell(c['profile'])}"
            lines = [
                title,
                f"- {row('position')}: {pos(c['position'])} · {row('target')}: {target}",
                f"- {row('next_up')}: {when(c['next_up'])} ({cell(c['up_mode'])}) · "
                f"{row('next_down')}: {when(c['next_down'])} ({cell(c['down_mode'])})",
                f"- {row('last')}: {last}",
                f"- {row('shading')}: {shading} · {row('window')}: {cell(c['window'])}",
            ]
            if notes:
                lines.append(f"- {row('notes')}: {', '.join(notes)}")
            covers.append("\n".join(lines))
        entities = []
        for e in data["entities"]:
            value = "❗" if e["state"] is None else cell(e["state"])
            if e["state"] is not None and e["unit"]:
                value += f" {e['unit']}"
            users = ", ".join(u or row("global") for u in e["used_by"])
            entities.append(
                f"- **{cell(e['name'] or e['entity_id'])}**: {value}  \n"
                f"  {cell(e['setting_name'])} · {cell(users)}"
            )
        panel = row("panel_on") if self.global_cfg["panel"] else row("panel_off")
        g = data["global"]
        return {
            "covers": "\n\n".join(covers) or "–",
            "entities": "\n".join(entities) or "–",
            "panel": panel,
            "azimuth": f"{g['sun_azimuth']:.1f}",
            "elevation": f"{g['sun_elevation']:.1f}",
            "forecast": "–" if g["forecast"] is None else f"{g['forecast']:g}",
            "house": cell(g["house_status"]),
            "time": when(data["time"]),
        }

    # --- global switches ------------------------------------------------------

    @callback
    def set_cover_switch(self, subentry_id: str, key: str, value: bool) -> None:
        """Change a switch of one cover; also before its controller exists (new cover)."""
        controller = self.controllers.get(subentry_id)
        if controller is None:
            state = self.data["covers"].setdefault(subentry_id, {})
            state.setdefault("switches", dict(COVER_SWITCHES))[key] = value
            self.save()
            return
        old = controller.switches[key]
        controller.switches[key] = value
        self.save()
        controller.notify()
        if key == SWITCH_AUTOMATIC and value and not old:
            controller.evaluate(TRIGGER_RESUME)

    def set_switch(self, key: str, value: bool) -> None:
        """Change a global switch."""
        old = self.switches[key]
        self.switches[key] = value
        if key == SWITCH_PAUSE:
            minutes = self.global_cfg["pause_duration"]
            if value and not old and minutes:
                until = dt_util.utcnow() + timedelta(minutes=minutes)
                self.data["global"]["pause_until"] = _iso(until)
            elif not value:
                self.data["global"].pop("pause_until", None)
        self.save()
        async_dispatcher_send(self.hass, SIGNAL_GLOBAL_UPDATE)
        if key in (SWITCH_WEEKEND_TIMES, SWITCH_MORNING, SWITCH_EVENING, SWITCH_HOLIDAY):
            self.recalculate()
        if key == SWITCH_COMFORT and old != value:
            for controller in self.controllers.values():
                if controller.window_state not in (None, WINDOW_CLOSED):
                    controller.evaluate(TRIGGER_WINDOW)
        if key in (SWITCH_SHADING, SWITCH_SELF_DEFENSE) and old != value:
            for controller in self.controllers.values():
                controller.tick()
        if key == SWITCH_HARDWARE_LOCK and old != value:
            for controller in self.controllers.values():
                controller.apply_hardware_lock()
        if key in (SWITCH_PARTY, SWITCH_ADVENT) and old and not value:
            # Deferred drives are calculated again
            for controller in self.controllers.values():
                controller.evaluate(TRIGGER_RESUME)
        if key == SWITCH_PAUSE and old and not value:
            for controller in self.controllers.values():
                controller.evaluate(TRIGGER_RESUME)
        for controller in self.controllers.values():
            controller.notify()
