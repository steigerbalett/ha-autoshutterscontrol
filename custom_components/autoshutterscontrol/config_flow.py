"""Config flow: main entry, options, subentries "profile" and "cover".

All forms are built from the settings registry (engine/settings.py).
On the profile and cover level an empty field means "inherit".
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import time
from typing import Any

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentry,
    ConfigSubentryFlow,
    OptionsFlow,
    SubentryFlowResult,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import section as form_section
from homeassistant.helpers import selector, translation
from homeassistant.loader import async_get_loaded_integration
import voluptuous as vol

from .const import (
    CONF_COVER_ENTITY,
    CONF_NAME,
    CONF_PROFILE,
    CONF_PROFILE_ALT,
    CONF_PROFILE_ALT_FROM,
    CONF_PROFILE_ALT_TO,
    CONF_PROFILE_SWITCH,
    CONF_PROFILE_SWITCH_VALUE,
    CONF_SETTINGS,
    DOMAIN,
    INHERIT,
    SUBENTRY_COVER,
    SUBENTRY_PROFILE,
    SWITCH_AUTOMATIC,
)
from .engine import backup, fhem
from .engine.period import valid_day
from .engine.resolve import inherited_value, resolve
from .engine.settings import (
    ACTION,
    BOOL,
    BY_KEY,
    CONDITION,
    ENTITIES,
    ENTITY,
    FLOAT,
    GROUP_NAMES,
    INT,
    LEVEL_COVER,
    LEVEL_GLOBAL,
    LEVEL_PROFILE,
    MULTI,
    SEC_TILT,
    SELECT,
    SETUP_PRESETS,
    TEXT,
    TIME,
    TYPE_BLIND,
    VIEW_EASY,
    VIEW_EXPERT,
    Setting,
    easy_sections,
    expert_only,
    grouped,
    hidden,
    sections_for,
    settings_for,
    to_storage,
    view_easy,
)
from .fhem_entities import async_suggest

TITLE = "AutoShuttersControl"
NO_PROFILE = "none"
ON = "on"
OFF = "off"
NONE_OPTION = "none"
STEP_SAVE = "save"
STEP_RESET = "reset"
STEP_BASE = "base"
# Quick start fields when adding covers (C4)
QUICK_WINDOW = "window_open_sensor"
QUICK_DIRECTION = "window_direction"  # sets the sun range direction ± fhem.FHEM_ANGLE
QUICK_PRESET = "setup_preset"  # loads SETUP_PRESETS as own values of the new covers
PRESET_NORMAL = "normal"
STEP_FHEM = "fhem_import"
STEP_SUMMARY = "summary"
# Menu entries that switch between the easy and the expert view
STEP_VIEW_EXPERT = "view_expert"
STEP_VIEW_EASY = "view_easy"
# The guides on GitHub (links in texts are placeholders, see hassfest)
DOCS_URL = "https://github.com/steigerbalett/ha-autoshutterscontrol/blob/main/docs"
CONF_FHEM_CFG = "fhem_cfg"
STEP_EXPORT = "export"
STEP_IMPORT = "import"
STEP_IMPORT_DONE = "import_done"
CONF_TEXT = "text"
CONF_REPLACE = "replace"


# --- form helpers ---------------------------------------------------------


def _selector(setting: Setting, inherit: bool) -> selector.Selector:
    kind = setting.kind
    if kind == BOOL:
        if not inherit:
            return selector.BooleanSelector()
        return selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=[INHERIT, ON, OFF],
                translation_key="tristate",
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        )
    if kind in (INT, FLOAT):
        config = selector.NumberSelectorConfig(
            min=setting.minimum,
            max=setting.maximum,
            step=setting.step,
            mode=selector.NumberSelectorMode.BOX,
        )
        if setting.unit:
            config["unit_of_measurement"] = setting.unit
        return selector.NumberSelector(config)
    if kind == TIME:
        return selector.TimeSelector()
    if kind == SELECT:
        options = [INHERIT, *setting.options] if inherit else list(setting.options)
        return selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=options,
                translation_key=setting.key,
                mode=selector.SelectSelectorMode.DROPDOWN,
            )
        )
    if kind == MULTI:
        options = [*setting.options, NONE_OPTION] if inherit else list(setting.options)
        return selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=options,
                translation_key=setting.key,
                multiple=True,
                mode=selector.SelectSelectorMode.LIST,
            )
        )
    if kind == TEXT:
        return selector.TextSelector()
    if kind == ENTITY:
        config = (
            selector.EntitySelectorConfig(domain=list(setting.domains))
            if setting.domains
            else selector.EntitySelectorConfig()
        )
        return selector.EntitySelector(config)
    if kind == ENTITIES:
        return selector.EntitySelector(
            selector.EntitySelectorConfig(domain=list(setting.domains), multiple=True)
        )
    if kind == CONDITION:
        return selector.ConditionSelector()
    if kind == ACTION:
        return selector.ActionSelector()
    raise ValueError(kind)


def _choice(options: list[selector.SelectOptionDict]) -> selector.SelectSelector:
    """Check boxes: one per value to take over (all checked at first)."""
    return selector.SelectSelector(
        selector.SelectSelectorConfig(
            options=options, multiple=True, mode=selector.SelectSelectorMode.LIST
        )
    )


def _form_value(setting: Setting, stored: Any, inherit: bool) -> Any:
    """Stored value -> value shown in the form."""
    if stored is None:
        if setting.kind == SELECT and inherit:
            return INHERIT
        if setting.kind == BOOL and inherit:
            return INHERIT
        return None
    if setting.kind == BOOL and inherit:
        return ON if stored else OFF
    if setting.kind == MULTI and inherit and not stored:
        return [NONE_OPTION]
    return stored


def _stored_value(setting: Setting, value: Any, inherit: bool) -> Any:
    """Form value -> stored value (None = inherit / default)."""
    if value is None or value == "":
        return None
    if setting.kind == BOOL and inherit:
        if value == INHERIT:
            return None
        return value == ON
    if setting.kind == SELECT and value == INHERIT:
        return None
    if setting.kind in (ENTITIES, CONDITION, ACTION):
        return to_storage(setting, value) if value else None
    if setting.kind == MULTI:
        values = [v for v in value if v != NONE_OPTION]
        if inherit and not values and NONE_OPTION not in value:
            return None
        return to_storage(setting, values)
    return to_storage(setting, value)


def _display(setting: Setting, value: Any) -> str:
    """Inherited value as short text for the field description."""
    if value is None:
        return "–"
    if setting.kind == BOOL:
        return "✓" if value else "✗"
    if setting.kind == TIME and isinstance(value, time):
        return value.strftime("%H:%M")
    if setting.kind in (MULTI, ENTITIES):
        if isinstance(value, str):
            return value or "–"
        return ", ".join(value) if value else "–"
    if setting.kind in (CONDITION, ACTION):
        return f"{len(value)} ×" if value else "–"
    if setting.kind == INT and setting.unit:
        return f"{value} {setting.unit}"
    if setting.kind == FLOAT and setting.unit:
        return f"{value:g} {setting.unit}"
    return str(value)


def _field(
    setting: Setting, level: str, current: Mapping[str, Any]
) -> tuple[vol.Optional, selector.Selector]:
    inherit = level != LEVEL_GLOBAL
    stored = current.get(setting.key)
    if (
        level == LEVEL_GLOBAL
        and stored is None
        and setting.kind
        not in (
            ENTITY,
            ENTITIES,
            CONDITION,
            ACTION,
        )
    ):
        stored = to_storage(setting, setting.default)
    shown = _form_value(setting, stored, inherit)
    if shown is None:
        key = vol.Optional(setting.key)
    else:
        key = vol.Optional(setting.key, description={"suggested_value": shown})
    return key, _selector(setting, inherit)


def build_schema(
    level: str,
    section: str,
    current: Mapping[str, Any],
    values: Mapping[str, Any] | None = None,
    *,
    groups: bool = True,
    easy: bool = False,
    others: list[Mapping[str, Any]] | None = None,
) -> vol.Schema:
    """Schema of one section on one level (without the fields not needed).

    The basics are at the top, the other fields in collapsed groups. A group
    opens by itself when one of its fields has an own value on a profile or
    cover, so nothing set there is hidden. The easy view shows only the basic
    fields and those with an own value, with the groups open.
    """
    fields: dict[Any, Any] = {}
    parts = grouped(level, section) if groups else [(None, settings_for(level, section))]
    for group, members in parts:
        target: dict[Any, Any] = {}
        own = False
        for setting in members:
            if hidden(setting, level, current, values, others):
                continue
            if easy and expert_only(setting, level, current):
                continue
            key, field = _field(setting, level, current)
            target[key] = field
            own = own or current.get(setting.key) not in (None, "", [], ())
        if not target:
            continue
        if group is None:
            fields.update(target)
        else:
            collapsed = not easy and (level == LEVEL_GLOBAL or not own)
            fields[vol.Optional(group)] = form_section(vol.Schema(target), {"collapsed": collapsed})
    return vol.Schema(fields)


def flat_input(user_input: Mapping[str, Any]) -> dict[str, Any]:
    """Form input with the fields of the groups moved to the top."""
    out: dict[str, Any] = {}
    for key, value in user_input.items():
        if key in GROUP_NAMES and isinstance(value, Mapping):
            out.update(value)
        else:
            out[key] = value
    return out


def apply_section(
    level: str,
    section: str,
    current: Mapping[str, Any],
    user_input: Mapping[str, Any],
    values: Mapping[str, Any] | None = None,
    *,
    easy: bool = False,
    others: list[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Merge the input of a section into the stored settings."""
    inherit = level != LEVEL_GLOBAL
    user_input = flat_input(user_input)
    result = dict(current)
    for setting in settings_for(level, section):
        if hidden(setting, level, current, values, others) or (
            easy and expert_only(setting, level, current)
        ):
            # Not in the form: stays as it is
            continue
        value = _stored_value(setting, user_input.get(setting.key), inherit)
        if value is None:
            result.pop(setting.key, None)
        else:
            result[setting.key] = value
    return result


def inherited_placeholders(
    level: str,
    section: str,
    global_settings: Mapping[str, Any],
    profile_settings: Mapping[str, Any] | None,
    own_settings: Mapping[str, Any] | None = None,
) -> dict[str, str]:
    """Placeholders {inh_<key>} with the inherited value of every field."""
    out: dict[str, str] = {}
    for setting in settings_for(level, section):
        value, _source = inherited_value(
            setting.key, level, global_settings, profile_settings, own_settings
        )
        out[f"inh_{setting.key}"] = _display(setting, value)
    return out


def _reset_schema(level: str, current: Mapping[str, Any]) -> vol.Schema:
    keys = [s.key for s in settings_for(level) if s.key in current]
    return vol.Schema(
        {
            vol.Optional("keys", default=[]): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=keys,
                    translation_key="setting_key",
                    multiple=True,
                    mode=selector.SelectSelectorMode.LIST,
                )
            )
        }
    )


def _optional(key: str, value: Any) -> vol.Optional:
    """Optional field that shows the stored value (and can be cleared)."""
    if value in (None, ""):
        return vol.Optional(key)
    return vol.Optional(key, description={"suggested_value": value})


def _effective(values: Mapping[str, Any]) -> dict[str, Any]:
    """Effective global values (python values) of stored settings."""
    cfg = resolve(values)
    return {key: cfg[key] for key in BY_KEY}


# --- main entry -----------------------------------------------------------


# --- export and import ------------------------------------------------------


def _version(hass) -> str:
    try:
        return str(async_get_loaded_integration(hass, DOMAIN).version or "")
    except Exception:  # noqa: BLE001 - only a comment in the export
        return ""


def _profile_names(entry: ConfigEntry) -> dict[str, str]:
    return {
        sub_id: sub.title
        for sub_id, sub in entry.subentries.items()
        if sub.subentry_type == SUBENTRY_PROFILE
    }


def _cover_item(entry: ConfigEntry, title: str, data: Mapping[str, Any]) -> tuple[str, dict]:
    names = _profile_names(entry)
    item: dict[str, Any] = {
        "cover": data.get(CONF_COVER_ENTITY),
        "profile": names.get(data.get(CONF_PROFILE) or ""),
        "profile_alt": names.get(data.get(CONF_PROFILE_ALT) or ""),
        "settings": data.get(CONF_SETTINGS) or {},
    }
    for key in backup.COVER_KEYS:
        item[key] = data.get(key)
    return title, item


def export_all(hass, entry: ConfigEntry, global_settings: Mapping[str, Any]) -> str:
    """Everything as one text."""
    profiles = [
        (sub.title, sub.data.get(CONF_SETTINGS) or {})
        for sub in entry.subentries.values()
        if sub.subentry_type == SUBENTRY_PROFILE
    ]
    covers = [
        _cover_item(entry, sub.title, sub.data)
        for sub in entry.subentries.values()
        if sub.subentry_type == SUBENTRY_COVER
    ]
    return backup.dump(global_settings, profiles, covers, version=_version(hass))


def _code(text: str) -> str:
    return f"```yaml\n{text.rstrip()}\n```"


def _profile_id(entry: ConfigEntry, name: str | None) -> str | None:
    if not name:
        return None
    return next((i for i, n in _profile_names(entry).items() if n == name), None)


def _merged(old: Mapping[str, Any], new: Mapping[str, Any], replace: bool) -> dict[str, Any]:
    return dict(new) if replace else {**old, **new}


class AscConfigFlow(ConfigFlow, domain=DOMAIN):
    """Create the one main entry."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Global sensors, then done."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        if user_input is not None:
            settings = apply_section(LEVEL_GLOBAL, "sensors", {}, user_input)
            return self.async_create_entry(
                title=TITLE,
                data={},
                options={CONF_SETTINGS: settings},
                description_placeholders={"docs": DOCS_URL},
            )
        return self.async_show_form(
            step_id="user", data_schema=build_schema(LEVEL_GLOBAL, "sensors", {}, groups=False)
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Global settings."""
        return AscOptionsFlow()

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        """Profiles and covers."""
        return {SUBENTRY_PROFILE: ProfileSubentryFlow, SUBENTRY_COVER: CoverSubentryFlow}


class AscOptionsFlow(OptionsFlow):
    """Global settings, one page per section."""

    def __init__(self) -> None:
        self._settings: dict[str, Any] | None = None
        # What was stored when the flow read the settings (to keep changes made
        # meanwhile elsewhere, e.g. on the overview page)
        self._loaded: dict[str, Any] = {}
        self._fhem: fhem.FhemImport | None = None
        self._fhem_covers: dict[str, str | None] = {}
        self._fhem_plan: fhem.Plan | None = None
        self._backup: backup.Backup | None = None
        self._backup_replace = False

    @property
    def settings(self) -> dict[str, Any]:
        if self._settings is None:
            self._settings = dict(self.config_entry.options.get(CONF_SETTINGS, {}))
            self._loaded = dict(self._settings)
        return self._settings

    def _merged(self) -> dict[str, Any]:
        """The changes of this dialog on top of what is stored now.

        Only the values changed here are written: a value saved meanwhile
        elsewhere (overview page, a second dialog) is not overwritten with the
        old copy of this dialog.
        """
        stored = dict(self.config_entry.options.get(CONF_SETTINGS, {}))
        if self._settings is None:
            return stored
        missing = object()
        for key in set(self._loaded) | set(self._settings):
            value = self._settings.get(key, missing)
            if value == self._loaded.get(key, missing):
                continue
            if value is missing:
                stored.pop(key, None)
            else:
                stored[key] = value
        return stored

    def _persist(self) -> None:
        """Store the settings at once, so a page is not lost when the dialog is closed."""
        if self._settings is None:
            return
        merged = self._merged()
        self._settings = merged
        self._loaded = dict(merged)
        if self.config_entry.options.get(CONF_SETTINGS, {}) == merged:
            return
        self.hass.config_entries.async_update_entry(
            self.config_entry,
            options={**self.config_entry.options, CONF_SETTINGS: dict(merged)},
        )

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Menu (every page returns here, so its changes are stored first)."""
        self._persist()
        sections = sections_for(LEVEL_GLOBAL)
        if self.easy:
            menu = [
                STEP_SUMMARY,
                *easy_sections(LEVEL_GLOBAL, sections, self.settings),
                STEP_VIEW_EXPERT,
            ]
        else:
            menu = [STEP_SUMMARY, *sections, STEP_FHEM, STEP_VIEW_EASY]
        # Export, import and reset only in the expert view
        tools = [] if self.easy else [STEP_EXPORT, STEP_IMPORT, STEP_RESET]
        return self.async_show_menu(
            step_id="init",
            menu_options=[*menu, *tools, STEP_SAVE],
            description_placeholders={"docs": DOCS_URL},
        )

    @property
    def easy(self) -> bool:
        return view_easy(self.settings)

    async def async_step_view_expert(self, user_input=None) -> ConfigFlowResult:
        """Show every setting."""
        self.settings["view_mode"] = VIEW_EXPERT
        return await self.async_step_init()

    async def async_step_view_easy(self, user_input=None) -> ConfigFlowResult:
        """Show the basic settings only."""
        self.settings["view_mode"] = VIEW_EASY
        return await self.async_step_init()

    async def async_step_summary(self, user_input=None) -> ConfigFlowResult:
        """Overview of all covers and linked sensors, the sidebar page and the debug log."""
        if user_input is not None:
            for key in ("panel", "debug_log", "setting_entities"):
                value = bool(user_input.get(key))
                if value == BY_KEY[key].default:
                    # Default (debug log: on in betas, off in releases)
                    self.settings.pop(key, None)
                else:
                    self.settings[key] = value
            return await self.async_step_init()
        manager = getattr(self.config_entry, "runtime_data", None)
        if manager is None:
            placeholders = dict.fromkeys(
                (
                    "covers",
                    "entities",
                    "azimuth",
                    "elevation",
                    "forecast",
                    "house",
                    "time",
                    "panel",
                ),
                "–",
            )
        else:
            placeholders = manager.summary_markdown()
        panel = bool(self.settings.get("panel", BY_KEY["panel"].default))
        debug_log = bool(self.settings.get("debug_log", BY_KEY["debug_log"].default))
        setting_entities = bool(
            self.settings.get("setting_entities", BY_KEY["setting_entities"].default)
        )
        return self.async_show_form(
            step_id=STEP_SUMMARY,
            data_schema=vol.Schema(
                {
                    vol.Optional("panel", default=panel): bool,
                    vol.Optional("debug_log", default=debug_log): bool,
                    vol.Optional("setting_entities", default=setting_entities): bool,
                }
            ),
            description_placeholders=placeholders,
        )

    def _others(self) -> list[Mapping[str, Any]] | None:
        """Easy view: the values of every profile and cover (None in the expert view).

        The details of a function stay hidden globally while no profile or
        cover switches it on.
        """
        if not self.easy:
            return None
        entry = self.config_entry
        profiles = {
            sub_id: sub.data.get(CONF_SETTINGS) or {}
            for sub_id, sub in entry.subentries.items()
            if sub.subentry_type == SUBENTRY_PROFILE
        }
        out: list[Mapping[str, Any]] = [resolve(self.settings, p) for p in profiles.values()]
        for sub in entry.subentries.values():
            if sub.subentry_type != SUBENTRY_COVER:
                continue
            own = sub.data.get(CONF_SETTINGS) or {}
            for key in (CONF_PROFILE, CONF_PROFILE_ALT):
                out.append(resolve(self.settings, profiles.get(sub.data.get(key) or ""), own))
        return out

    async def _section(self, section: str, user_input: dict[str, Any] | None) -> ConfigFlowResult:
        if user_input is not None:
            self._settings = apply_section(
                LEVEL_GLOBAL,
                section,
                self.settings,
                user_input,
                resolve(self.settings),
                easy=self.easy,
                others=self._others(),
            )
            return await self.async_step_init()
        return self.async_show_form(
            step_id=section,
            data_schema=build_schema(
                LEVEL_GLOBAL,
                section,
                self.settings,
                resolve(self.settings),
                easy=self.easy,
                others=self._others(),
            ),
        )

    async def async_step_schedule(self, user_input=None) -> ConfigFlowResult:
        """Schedule."""
        return await self._section("schedule", user_input)

    async def async_step_sensors(self, user_input=None) -> ConfigFlowResult:
        """Sensors."""
        return await self._section("sensors", user_input)

    async def async_step_positions(self, user_input=None) -> ConfigFlowResult:
        """Positions."""
        return await self._section("positions", user_input)

    async def async_step_drive(self, user_input=None) -> ConfigFlowResult:
        """Drive behaviour."""
        return await self._section("drive", user_input)

    async def async_step_override(self, user_input=None) -> ConfigFlowResult:
        """Manual override."""
        return await self._section("override", user_input)

    async def async_step_light(self, user_input=None) -> ConfigFlowResult:
        """Brightness and sun elevation."""
        return await self._section("light", user_input)

    async def async_step_window(self, user_input=None) -> ConfigFlowResult:
        """Window contacts."""
        return await self._section("window", user_input)

    async def async_step_privacy(self, user_input=None) -> ConfigFlowResult:
        """Privacy."""
        return await self._section("privacy", user_input)

    async def async_step_residents(self, user_input=None) -> ConfigFlowResult:
        """Residents and self defense."""
        return await self._section("residents", user_input)

    async def async_step_shading(self, user_input=None) -> ConfigFlowResult:
        """Shading."""
        return await self._section("shading", user_input)

    async def async_step_tilt(self, user_input=None) -> ConfigFlowResult:
        """Slats."""
        return await self._section("tilt", user_input)

    async def async_step_protection(self, user_input=None) -> ConfigFlowResult:
        """Rain, wind and frost."""
        return await self._section("protection", user_input)

    async def async_step_special(self, user_input=None) -> ConfigFlowResult:
        """Force, pause, party, advent, trigger, wiggle."""
        return await self._section("special", user_input)

    async def async_step_extra(self, user_input=None) -> ConfigFlowResult:
        """Extra conditions and actions."""
        return await self._section("extra", user_input)

    async def async_step_reset(self, user_input=None) -> ConfigFlowResult:
        """Reset fields to the default."""
        if user_input is not None:
            for key in user_input.get("keys", []):
                self.settings.pop(key, None)
            return await self.async_step_init()
        return self.async_show_form(
            step_id=STEP_RESET, data_schema=_reset_schema(LEVEL_GLOBAL, self.settings)
        )

    async def async_step_save(self, user_input=None) -> ConfigFlowResult:
        """Close (every page is already stored)."""
        return self.async_create_entry(
            data={**self.config_entry.options, CONF_SETTINGS: self._merged()}
        )

    # --- export and import ----------------------------------------------------

    async def async_step_export(self, user_input=None) -> ConfigFlowResult:
        """Show all settings as text."""
        if user_input is not None:
            return await self.async_step_init()
        text = export_all(self.hass, self.config_entry, self.settings)
        return self.async_show_form(
            step_id=STEP_EXPORT,
            data_schema=vol.Schema({}),
            description_placeholders={"text": _code(text)},
        )

    async def async_step_import(self, user_input=None) -> ConfigFlowResult:
        """Paste an export."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                self._backup = backup.parse(user_input.get(CONF_TEXT, ""))
            except backup.BackupError:
                errors[CONF_TEXT] = "backup_invalid"
            else:
                self._backup_replace = bool(user_input.get(CONF_REPLACE))
                return await self.async_step_import_done()
        return self.async_show_form(
            step_id=STEP_IMPORT,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_TEXT): selector.TextSelector(
                        selector.TextSelectorConfig(multiline=True)
                    ),
                    vol.Optional(CONF_REPLACE, default=False): bool,
                }
            ),
            errors=errors,
        )

    def _import_plan(self) -> dict[str, list[str]]:
        """What the import does: new and changed profiles and covers."""
        assert self._backup is not None
        entry = self.config_entry
        profiles = set(_profile_names(entry).values())
        covers = {
            sub.data.get(CONF_COVER_ENTITY)
            for sub in entry.subentries.values()
            if sub.subentry_type == SUBENTRY_COVER
        }
        plan: dict[str, list[str]] = {
            "profiles_new": [],
            "profiles_changed": [],
            "covers_new": [],
            "covers_changed": [],
            "covers_missing": [],
        }
        for item in self._backup.profiles:
            plan["profiles_changed" if item.name in profiles else "profiles_new"].append(item.name)
        for item in self._backup.covers:
            if item.cover in covers:
                plan["covers_changed"].append(item.cover)
            elif item.cover and self.hass.states.get(item.cover) is not None:
                plan["covers_new"].append(item.cover)
            else:
                plan["covers_missing"].append(item.cover or item.name)
        return plan

    async def async_step_import_done(self, user_input=None) -> ConfigFlowResult:
        """Summary, then take over and save."""
        assert self._backup is not None
        data = self._backup
        plan = self._import_plan()
        if user_input is not None:
            self._apply_import(plan)
            return await self.async_step_save()
        dash = "–"
        return self.async_show_form(
            step_id=STEP_IMPORT_DONE,
            data_schema=vol.Schema({}),
            description_placeholders={
                "global": str(len(data.global_settings or {}))
                if data.global_settings is not None
                else dash,
                "replace": "✓" if self._backup_replace else "✗",
                **{key: ", ".join(values) or dash for key, values in plan.items()},
                "skipped": ", ".join(data.skipped) or dash,
            },
        )

    def _apply_import(self, plan: dict[str, list[str]]) -> None:
        assert self._backup is not None
        data, replace = self._backup, self._backup_replace
        entry = self.config_entry
        hass = self.hass
        if data.global_settings is not None:
            merged = _merged(self.settings, data.global_settings, replace)
            self.settings.clear()
            self.settings.update(merged)
        by_name = {
            sub.title: sub
            for sub in entry.subentries.values()
            if sub.subentry_type == SUBENTRY_PROFILE
        }
        for item in data.profiles:
            if (sub := by_name.get(item.name)) is not None:
                old = sub.data.get(CONF_SETTINGS) or {}
                hass.config_entries.async_update_subentry(
                    entry,
                    sub,
                    data={**sub.data, CONF_SETTINGS: _merged(old, item.settings, replace)},
                )
            else:
                hass.config_entries.async_add_subentry(
                    entry,
                    ConfigSubentry(
                        data={CONF_SETTINGS: item.settings},
                        subentry_type=SUBENTRY_PROFILE,
                        title=item.name,
                        unique_id=None,
                    ),
                )
        by_cover = {
            sub.data.get(CONF_COVER_ENTITY): sub
            for sub in entry.subentries.values()
            if sub.subentry_type == SUBENTRY_COVER
        }
        for item in data.covers:
            links = {
                CONF_PROFILE: _profile_id(entry, item.profile),
                CONF_PROFILE_ALT: _profile_id(entry, item.profile_alt),
                **{key: item.extra.get(key) for key in backup.COVER_KEYS},
            }
            if (sub := by_cover.get(item.cover)) is not None:
                old = sub.data.get(CONF_SETTINGS) or {}
                hass.config_entries.async_update_subentry(
                    entry,
                    sub,
                    data={
                        **sub.data,
                        **links,
                        CONF_SETTINGS: _merged(old, item.settings, replace),
                    },
                )
            elif item.cover in plan["covers_new"]:
                hass.config_entries.async_add_subentry(
                    entry,
                    ConfigSubentry(
                        data={CONF_COVER_ENTITY: item.cover, **links, CONF_SETTINGS: item.settings},
                        subentry_type=SUBENTRY_COVER,
                        title=item.name or item.cover,
                        unique_id=item.cover,
                    ),
                )

    # --- import from FHEM ---------------------------------------------------

    def _candidates(self, domain: str | None = None) -> dict[str, str]:
        return {
            state.entity_id: str(state.attributes.get("friendly_name", state.entity_id))
            for state in self.hass.states.async_all(domain)
        }

    async def async_step_fhem_import(self, user_input=None) -> ConfigFlowResult:
        """Paste fhem.cfg (or the lines of the ASC device and the shutters)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            self._fhem = fhem.convert(user_input.get(CONF_FHEM_CFG, ""))
            if not (self._fhem.shutters or self._fhem.global_settings or self._fhem.switches):
                errors[CONF_FHEM_CFG] = "fhem_nothing_found"
            else:
                return await self.async_step_fhem_covers()
        return self.async_show_form(
            step_id=STEP_FHEM,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_FHEM_CFG): selector.TextSelector(
                        selector.TextSelectorConfig(multiline=True)
                    )
                }
            ),
            errors=errors,
        )

    async def async_step_fhem_covers(self, user_input=None) -> ConfigFlowResult:
        """FHEM shutter -> Home Assistant cover."""
        assert self._fhem is not None
        if user_input is not None or not self._fhem.shutters:
            self._fhem_covers = dict(user_input or {})
            return await self.async_step_fhem_entities()
        guesses = await async_suggest(
            self.hass, ((name, ()) for name in self._fhem.shutters), self._candidates("cover")
        )
        fields: dict[Any, Any] = {}
        for name in self._fhem.shutters:
            guess = guesses[name]
            key = (
                vol.Optional(name, description={"suggested_value": guess})
                if guess
                else vol.Optional(name)
            )
            fields[key] = selector.EntitySelector(selector.EntitySelectorConfig(domain="cover"))
        return self.async_show_form(
            step_id="fhem_covers",
            data_schema=vol.Schema(fields),
            description_placeholders={"count": str(len(self._fhem.shutters))},
        )

    async def async_step_fhem_entities(self, user_input=None) -> ConfigFlowResult:
        """FHEM sensors, contacts, residents -> Home Assistant entities."""
        assert self._fhem is not None
        references = self._fhem.references()
        if user_input is not None or not references:
            self._fhem_plan = fhem.plan(
                self._fhem,
                self._fhem_covers,
                dict(user_input or {}),
                self.settings,
                lambda values: _effective(values),
            )
            return await self.async_step_fhem_done()
        used: dict[str, set[str]] = {}
        for values in (self._fhem.global_settings, *self._fhem.shutters.values()):
            for device, keys in fhem.reference_keys(values).items():
                used.setdefault(device, set()).update(keys)
        guesses = await async_suggest(
            self.hass, ((name, used.get(name, ())) for name in references)
        )
        fields: dict[Any, Any] = {}
        for name in references:
            guess = guesses[name]
            key = (
                vol.Optional(name, description={"suggested_value": guess})
                if guess
                else vol.Optional(name)
            )
            fields[key] = selector.EntitySelector()
        return self.async_show_form(step_id="fhem_entities", data_schema=vol.Schema(fields))

    async def async_step_fhem_done(self, user_input=None) -> ConfigFlowResult:
        """Summary, then create the covers and save the global settings."""
        plan = self._fhem_plan
        assert plan is not None and self._fhem is not None
        entry = self.config_entry
        existing = {
            sub.data.get(CONF_COVER_ENTITY)
            for sub in entry.subentries.values()
            if sub.subentry_type == SUBENTRY_COVER
        }
        new = [c for c in plan.covers if c[0] not in existing]
        manager = getattr(entry, "runtime_data", None)
        if user_input is not None:
            take = set(user_input.get("take", []))

            def chosen(prefix: str, values: dict[str, Any]) -> dict[str, Any]:
                # Without the check boxes (nothing to choose) everything is taken
                if "take" not in user_input:
                    return values
                return {k: v for k, v in values.items() if f"{prefix}{k}" in take}

            for key, value in chosen("global:", plan.global_settings).items():
                self.settings[key] = to_storage(BY_KEY[key], value)
            if manager is not None:
                # Switches and saved states of the ASC device
                for key, value in chosen("switch:", self._fhem.switches).items():
                    manager.set_switch(key, value)
            # Saved state ASC_Enable of the shutters: switch "Automatic" of the cover
            enabled = {
                cover: self._fhem.enabled[name]
                for cover, name, _v in plan.covers
                if name in self._fhem.enabled
            }
            enabled = chosen("enable:", enabled)
            if user_input.get("update_existing"):
                by_cover = {
                    sub.data.get(CONF_COVER_ENTITY): sub
                    for sub in entry.subentries.values()
                    if sub.subentry_type == SUBENTRY_COVER
                }
                for cover, _name, values in plan.covers:
                    if (sub := by_cover.get(cover)) is None:
                        continue
                    merged = dict(sub.data.get(CONF_SETTINGS, {}))
                    # FHEM has the global (or default) value here: inherit it again
                    for key in plan.inherited.get(cover, []):
                        merged.pop(key, None)
                    merged.update(
                        {
                            k: to_storage(BY_KEY[k], v)
                            for k, v in chosen(f"{cover}:", values).items()
                        }
                    )
                    self.hass.config_entries.async_update_subentry(
                        entry, sub, data={**sub.data, CONF_SETTINGS: merged}
                    )
                    if manager is not None and cover in enabled:
                        manager.set_cover_switch(sub.subentry_id, SWITCH_AUTOMATIC, enabled[cover])
            for cover, _name, values in new:
                state = self.hass.states.get(cover)
                title = str(state.attributes.get("friendly_name", cover)) if state else cover
                subentry = ConfigSubentry(
                    data={
                        CONF_COVER_ENTITY: cover,
                        CONF_PROFILE: None,
                        CONF_SETTINGS: {
                            k: to_storage(BY_KEY[k], v)
                            for k, v in chosen(f"{cover}:", values).items()
                        },
                    },
                    subentry_type=SUBENTRY_COVER,
                    title=title,
                    unique_id=cover,
                )
                if manager is not None and cover in enabled:
                    # Before the cover exists: its state starts with the switch
                    manager.set_cover_switch(subentry.subentry_id, SWITCH_AUTOMATIC, enabled[cover])
                self.hass.config_entries.async_add_subentry(entry, subentry)
            return await self.async_step_save()
        dash = "–"
        sel_texts = await translation.async_get_translations(
            self.hass, self.hass.config.language, "selector", [DOMAIN]
        )

        def label(key: str) -> str:
            return sel_texts.get(f"component.{DOMAIN}.selector.setting_key.options.{key}", key)

        def switch(key: str, value: bool) -> str:
            name = manager.text(f"entity.switch.global_{key}.name") if manager else key
            state = (
                manager.text(f"selector.tristate.options.{'on' if value else 'off'}")
                if manager
                else value
            )
            return f"{name}: {state}"

        def shown(key: str, value: Any) -> str:
            if BY_KEY[key].kind == SELECT:
                return sel_texts.get(
                    f"component.{DOMAIN}.selector.{key}.options.{value}", str(value)
                )
            return _display(BY_KEY[key], value)

        options = [
            selector.SelectOptionDict(value=f"global:{k}", label=f"{label(k)}: {shown(k, v)}")
            for k, v in sorted(plan.global_settings.items(), key=lambda kv: label(kv[0]))
        ] + [
            selector.SelectOptionDict(value=f"switch:{k}", label=switch(k, v))
            for k, v in self._fhem.switches.items()
        ]
        cover_switch = (
            manager.text("entity.switch.cover_automatic.name") if manager else SWITCH_AUTOMATIC
        )
        for cover, name, values in plan.covers:
            if name in self._fhem.enabled:
                state = (
                    manager.text(
                        f"selector.tristate.options.{'on' if self._fhem.enabled[name] else 'off'}"
                    )
                    if manager
                    else self._fhem.enabled[name]
                )
                options.append(
                    selector.SelectOptionDict(
                        value=f"enable:{cover}", label=f"{name} → {cover_switch}: {state}"
                    )
                )
            options += [
                selector.SelectOptionDict(
                    value=f"{cover}:{k}", label=f"{name} → {label(k)}: {shown(k, v)}"
                )
                for k, v in sorted(values.items(), key=lambda kv: label(kv[0]))
            ]
        fields: dict[Any, Any] = {}
        if options:
            fields[vol.Optional("take", default=[o["value"] for o in options])] = _choice(options)
        if any(c in existing for c, _n, _v in plan.covers):
            fields[vol.Optional("update_existing", default=True)] = bool
        schema = vol.Schema(fields)
        global_items = [
            o["label"] for o in options if o["value"].startswith(("global:", "switch:"))
        ]
        return self.async_show_form(
            step_id="fhem_done",
            data_schema=schema,
            description_placeholders={
                "global": ", ".join(global_items) or dash,
                "covers": ", ".join(f"{name} → {cover}" for cover, name, _v in new) or dash,
                "existing": ", ".join(c for c, _n, _v in plan.covers if c in existing) or dash,
                "skipped": ", ".join(plan.skipped_shutters) or dash,
                "unmapped": ", ".join(plan.unmapped) or dash,
                "not_transferred": ", ".join(self._fhem.not_transferred) or dash,
                # FHEM values equal to the global ones: the covers inherit them
                "inherited": "; ".join(
                    f"{name}: {', '.join(sorted(label(k) for k in plan.inherited[cover]))}"
                    for cover, name, _v in plan.covers
                    if plan.inherited.get(cover)
                )
                or dash,
            },
        )


# --- subentries -------------------------------------------------------------


class _SettingsSubentryFlow(ConfigSubentryFlow):
    """Menu with sections, reset and save for profiles and covers."""

    level: str

    def __init__(self) -> None:
        self._data: dict[str, Any] = {CONF_SETTINGS: {}}
        self._title: str | None = None

    @property
    def settings(self) -> dict[str, Any]:
        return self._data[CONF_SETTINGS]

    def _load(self) -> None:
        sub = self._get_reconfigure_subentry()
        self._data = {**sub.data, CONF_SETTINGS: dict(sub.data.get(CONF_SETTINGS, {}))}
        self._title = sub.title

    def _profile_settings(self) -> Mapping[str, Any] | None:
        return None

    extra_menu: tuple[str, ...] = (STEP_EXPORT, STEP_IMPORT)
    _import_item: backup.Item | None = None
    _import_skipped: list[str] | None = None
    _import_replace = False

    def _export_text(self) -> str:
        entry = self._get_entry()
        if self.level == LEVEL_PROFILE:
            return backup.dump(
                None,
                [(self._title or "", self.settings)],
                [],
                kind=backup.KIND_PROFILE,
                version=_version(self.hass),
            )
        return backup.dump(
            None,
            [],
            [_cover_item(entry, self._title or "", self._data)],
            kind=backup.KIND_COVER,
            version=_version(self.hass),
        )

    async def async_step_export(self, user_input=None) -> SubentryFlowResult:
        """Show the settings of this profile or cover as text."""
        if user_input is not None:
            return self._menu()
        return self.async_show_form(
            step_id=STEP_EXPORT,
            data_schema=vol.Schema({}),
            description_placeholders={
                "name": self._title or "",
                "text": _code(self._export_text()),
            },
        )

    async def async_step_import(self, user_input=None) -> SubentryFlowResult:
        """Paste an export (of this one or of everything)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                data = backup.parse(user_input.get(CONF_TEXT, ""))
            except backup.BackupError:
                errors[CONF_TEXT] = "backup_invalid"
            else:
                item = backup.pick(
                    data, self.level, self._title or "", self._data.get(CONF_COVER_ENTITY)
                )
                if item is None:
                    errors[CONF_TEXT] = "backup_no_item"
                else:
                    self._import_item = item
                    self._import_skipped = [
                        s.removeprefix(f"{item.name}: ")
                        for s in data.skipped
                        if s.startswith(f"{item.name}: ")
                    ]
                    self._import_replace = bool(user_input.get(CONF_REPLACE))
                    return await self.async_step_import_done()
        return self.async_show_form(
            step_id=STEP_IMPORT,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_TEXT): selector.TextSelector(
                        selector.TextSelectorConfig(multiline=True)
                    ),
                    vol.Optional(CONF_REPLACE, default=False): bool,
                }
            ),
            errors=errors,
            description_placeholders={"name": self._title or ""},
        )

    async def async_step_import_done(self, user_input=None) -> SubentryFlowResult:
        """What is taken over; back to the menu (then save)."""
        item = self._import_item
        assert item is not None
        if user_input is not None:
            merged = _merged(self.settings, item.settings, self._import_replace)
            self.settings.clear()
            self.settings.update(merged)
            return self._menu()
        return self.async_show_form(
            step_id=STEP_IMPORT_DONE,
            data_schema=vol.Schema({}),
            description_placeholders={
                "name": self._title or "",
                "source": item.name,
                "count": str(len(item.settings)),
                "replace": "✓" if self._import_replace else "✗",
                "skipped": ", ".join(self._import_skipped or []) or "–",
            },
        )

    def _persist(self) -> None:
        """Store an existing profile or cover at once after each page.

        A new one is only created with "Done", because it needs its name first.
        """
        if self.source == "user":
            return
        entry = self._get_entry()
        subentry = self._get_reconfigure_subentry()
        if subentry.data == self._data and subentry.title == (self._title or subentry.title):
            return
        self.hass.config_entries.async_update_subentry(
            entry,
            subentry,
            title=self._title or subentry.title,
            data={**self._data, CONF_SETTINGS: dict(self.settings)},
        )

    def _menu(self) -> SubentryFlowResult:
        self._persist()
        extra = list(self.extra_menu) if self.source != "user" else []
        if self.easy:
            extra = [e for e in extra if e != STEP_FHEM]
        view = STEP_VIEW_EXPERT if self.easy else STEP_VIEW_EASY
        return self.async_show_menu(
            step_id="menu",
            menu_options=[STEP_BASE, *self._sections(), view, *extra, STEP_RESET, STEP_SAVE],
            description_placeholders={"name": self._title or "", "docs": DOCS_URL},
        )

    async def async_step_menu(self, user_input=None) -> SubentryFlowResult:
        """Menu."""
        return self._menu()

    @property
    def easy(self) -> bool:
        return view_easy(self._get_entry().options.get(CONF_SETTINGS, {}))

    def _set_view(self, mode: str) -> None:
        """The view is one global setting for all dialogs."""
        entry = self._get_entry()
        settings = {**entry.options.get(CONF_SETTINGS, {}), "view_mode": mode}
        self.hass.config_entries.async_update_entry(
            entry, options={**entry.options, CONF_SETTINGS: settings}
        )

    async def async_step_view_expert(self, user_input=None) -> SubentryFlowResult:
        """Show every setting."""
        self._set_view(VIEW_EXPERT)
        return self._menu()

    async def async_step_view_easy(self, user_input=None) -> SubentryFlowResult:
        """Show the basic settings only."""
        self._set_view(VIEW_EASY)
        return self._menu()

    def _effective(self) -> Mapping[str, Any]:
        """Values in effect on this level (to leave out the fields not needed)."""
        global_settings = self._get_entry().options.get(CONF_SETTINGS, {})
        if self.level == LEVEL_PROFILE:
            return resolve(global_settings, self.settings)
        return resolve(global_settings, self._profile_settings(), self.settings)

    def _sections(self) -> list[str]:
        """Pages of the menu: slats only for a blind (on the cover level)."""
        sections = sections_for(self.level)
        if self.level == LEVEL_COVER and self.settings.get("cover_type") != TYPE_BLIND:
            sections = [s for s in sections if s != SEC_TILT]
        if self.easy:
            sections = easy_sections(self.level, sections, self.settings)
        return sections

    async def _section(self, section: str, user_input: dict[str, Any] | None) -> SubentryFlowResult:
        if user_input is not None:
            self._data[CONF_SETTINGS] = apply_section(
                self.level, section, self.settings, user_input, self._effective(), easy=self.easy
            )
            return self._menu()
        entry = self._get_entry()
        return self.async_show_form(
            step_id=section,
            data_schema=build_schema(
                self.level, section, self.settings, self._effective(), easy=self.easy
            ),
            description_placeholders=inherited_placeholders(
                self.level,
                section,
                entry.options.get(CONF_SETTINGS, {}),
                self._profile_settings(),
                self.settings,
            ),
        )

    async def async_step_schedule(self, user_input=None) -> SubentryFlowResult:
        """Schedule."""
        return await self._section("schedule", user_input)

    async def async_step_sensors(self, user_input=None) -> SubentryFlowResult:
        """Sensors."""
        return await self._section("sensors", user_input)

    async def async_step_positions(self, user_input=None) -> SubentryFlowResult:
        """Positions."""
        return await self._section("positions", user_input)

    async def async_step_drive(self, user_input=None) -> SubentryFlowResult:
        """Drive behaviour."""
        return await self._section("drive", user_input)

    async def async_step_override(self, user_input=None) -> SubentryFlowResult:
        """Manual override."""
        return await self._section("override", user_input)

    async def async_step_light(self, user_input=None) -> SubentryFlowResult:
        """Brightness and sun elevation."""
        return await self._section("light", user_input)

    async def async_step_window(self, user_input=None) -> SubentryFlowResult:
        """Window contacts."""
        return await self._section("window", user_input)

    async def async_step_privacy(self, user_input=None) -> SubentryFlowResult:
        """Privacy."""
        return await self._section("privacy", user_input)

    async def async_step_residents(self, user_input=None) -> SubentryFlowResult:
        """Residents and self defense."""
        return await self._section("residents", user_input)

    async def async_step_shading(self, user_input=None) -> SubentryFlowResult:
        """Shading."""
        return await self._section("shading", user_input)

    async def async_step_tilt(self, user_input=None) -> SubentryFlowResult:
        """Slats."""
        return await self._section("tilt", user_input)

    async def async_step_protection(self, user_input=None) -> SubentryFlowResult:
        """Rain, wind and frost."""
        return await self._section("protection", user_input)

    async def async_step_special(self, user_input=None) -> SubentryFlowResult:
        """Force, pause, party, advent, trigger, wiggle."""
        return await self._section("special", user_input)

    async def async_step_extra(self, user_input=None) -> SubentryFlowResult:
        """Extra conditions and actions."""
        return await self._section("extra", user_input)

    async def async_step_reset(self, user_input=None) -> SubentryFlowResult:
        """Back to the inherited value."""
        if user_input is not None:
            for key in user_input.get("keys", []):
                self.settings.pop(key, None)
            return self._menu()
        return self.async_show_form(
            step_id=STEP_RESET, data_schema=_reset_schema(self.level, self.settings)
        )

    async def async_step_save(self, user_input=None) -> SubentryFlowResult:
        """Save."""
        if self.source == "user":
            return self.async_create_entry(title=self._title or "", data=self._data)
        return self.async_update_and_abort(
            self._get_entry(), self._get_reconfigure_subentry(), title=self._title, data=self._data
        )

    async def async_step_reconfigure(self, user_input=None) -> SubentryFlowResult:
        """Edit."""
        self._load()
        return self._menu()


class ProfileSubentryFlow(_SettingsSubentryFlow):
    """A profile groups settings for several covers."""

    level = LEVEL_PROFILE

    async def async_step_user(self, user_input=None) -> SubentryFlowResult:
        """Name of the new profile."""
        return await self.async_step_base(user_input)

    async def async_step_base(self, user_input=None) -> SubentryFlowResult:
        """Name."""
        if user_input is not None:
            self._title = user_input[CONF_NAME]
            return self._menu()
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_NAME, description={"suggested_value": self._title}
                ): selector.TextSelector()
            }
        )
        return self.async_show_form(step_id=STEP_BASE, data_schema=schema)


class CoverSubentryFlow(_SettingsSubentryFlow):
    """One cover; several can be added at once."""

    level = LEVEL_COVER
    extra_menu = (STEP_FHEM, STEP_EXPORT, STEP_IMPORT)

    def __init__(self) -> None:
        super().__init__()
        self._fhem: fhem.FhemImport | None = None
        self._fhem_name: str | None = None
        self._fhem_values: dict[str, Any] = {}
        self._fhem_unmapped: list[str] = []
        self._fhem_resolved: set[str] = set()

    def _profiles(self) -> dict[str, ConfigSubentry]:
        return {
            sub_id: sub
            for sub_id, sub in self._get_entry().subentries.items()
            if sub.subentry_type == SUBENTRY_PROFILE
        }

    def _profile_settings(self) -> Mapping[str, Any] | None:
        profile = self._profiles().get(self._data.get(CONF_PROFILE) or "")
        return profile.data.get(CONF_SETTINGS, {}) if profile else None

    def _profile_selector(self) -> selector.SelectSelector:
        options = [selector.SelectOptionDict(value=NO_PROFILE, label="–")]
        options += [
            selector.SelectOptionDict(value=sub_id, label=sub.title)
            for sub_id, sub in self._profiles().items()
        ]
        return selector.SelectSelector(
            selector.SelectSelectorConfig(
                options=options, mode=selector.SelectSelectorMode.DROPDOWN
            )
        )

    def _configured(self) -> set[str]:
        return {
            sub.data.get(CONF_COVER_ENTITY)
            for sub in self._get_entry().subentries.values()
            if sub.subentry_type == SUBENTRY_COVER
        }

    def _cover_title(self, entity_id: str) -> str:
        state = self.hass.states.get(entity_id)
        return state.name if state else entity_id

    async def async_step_user(self, user_input=None) -> SubentryFlowResult:
        """Choose one or more covers and a profile."""
        errors: dict[str, str] = {}
        if user_input is not None:
            covers = [c for c in user_input[CONF_COVER_ENTITY] if c not in self._configured()]
            profile = user_input.get(CONF_PROFILE)
            profile = None if profile in (None, NO_PROFILE) else profile
            # Quick start: window contact (one cover only) and window direction
            contacts = user_input.get(QUICK_WINDOW) or []
            azimuth = user_input.get(QUICK_DIRECTION)
            if not covers:
                errors[CONF_COVER_ENTITY] = "no_new_cover"
            elif contacts and len(covers) > 1:
                errors[QUICK_WINDOW] = "window_one_cover"
            else:
                shared: dict[str, Any] = {}
                preset = SETUP_PRESETS.get(user_input.get(QUICK_PRESET) or "")
                if preset:
                    shared.update({k: to_storage(BY_KEY[k], v) for k, v in preset.items()})
                if azimuth not in (None, ""):
                    # Same as FHEM's ASC_Shading_Direction: sun range around the window direction
                    shared["shading_azimuth_start"] = int(round(azimuth - fhem.FHEM_ANGLE)) % 360
                    shared["shading_azimuth_end"] = int(round(azimuth + fhem.FHEM_ANGLE)) % 360
                first = dict(shared)
                if contacts:
                    first[QUICK_WINDOW] = to_storage(BY_KEY[QUICK_WINDOW], contacts)
                entry = self._get_entry()
                for cover in covers[1:]:
                    self.hass.config_entries.async_add_subentry(
                        entry,
                        ConfigSubentry(
                            data={
                                CONF_COVER_ENTITY: cover,
                                CONF_PROFILE: profile,
                                CONF_SETTINGS: dict(shared),
                            },
                            subentry_type=SUBENTRY_COVER,
                            title=self._cover_title(cover),
                            unique_id=cover,
                        ),
                    )
                return self.async_create_entry(
                    title=self._cover_title(covers[0]),
                    data={
                        CONF_COVER_ENTITY: covers[0],
                        CONF_PROFILE: profile,
                        CONF_SETTINGS: first,
                    },
                    unique_id=covers[0],
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_COVER_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain="cover", multiple=True, exclude_entities=sorted(self._configured())
                    )
                ),
                vol.Optional(CONF_PROFILE, default=NO_PROFILE): self._profile_selector(),
                vol.Optional(QUICK_PRESET, default=PRESET_NORMAL): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[PRESET_NORMAL, *SETUP_PRESETS],
                        translation_key=QUICK_PRESET,
                        mode=selector.SelectSelectorMode.LIST,
                    )
                ),
                vol.Optional(QUICK_WINDOW): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain="binary_sensor", multiple=True)
                ),
                vol.Optional(QUICK_DIRECTION): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0,
                        max=360,
                        step=1,
                        unit_of_measurement="°",
                        mode=selector.NumberSelectorMode.BOX,
                    )
                ),
            }
        )
        if user_input is not None:
            schema = self.add_suggested_values_to_schema(schema, user_input)
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_base(self, user_input=None) -> SubentryFlowResult:
        """Name and profile of the cover."""
        errors: dict[str, str] = {}
        if user_input is not None:
            for key in (CONF_PROFILE_ALT_FROM, CONF_PROFILE_ALT_TO):
                if not valid_day(user_input.get(key)):
                    errors[key] = "invalid_day"
            if bool(user_input.get(CONF_PROFILE_ALT_FROM)) != bool(
                user_input.get(CONF_PROFILE_ALT_TO)
            ):
                errors[
                    CONF_PROFILE_ALT_TO
                    if user_input.get(CONF_PROFILE_ALT_FROM)
                    else CONF_PROFILE_ALT_FROM
                ] = "period_incomplete"
        if user_input is not None and not errors:
            self._title = user_input[CONF_NAME]
            for key in (CONF_PROFILE_ALT_FROM, CONF_PROFILE_ALT_TO):
                self._data[key] = (user_input.get(key) or "").strip() or None
            for key in (CONF_PROFILE, CONF_PROFILE_ALT):
                profile = user_input.get(key)
                self._data[key] = None if profile in (None, NO_PROFILE) else profile
            self._data[CONF_PROFILE_SWITCH] = user_input.get(CONF_PROFILE_SWITCH) or None
            self._data[CONF_PROFILE_SWITCH_VALUE] = (
                user_input.get(CONF_PROFILE_SWITCH_VALUE) or None
            )
            return self._menu()
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_NAME, description={"suggested_value": self._title}
                ): selector.TextSelector(),
                vol.Optional(
                    CONF_PROFILE, default=self._data.get(CONF_PROFILE) or NO_PROFILE
                ): self._profile_selector(),
                vol.Optional(
                    CONF_PROFILE_ALT, default=self._data.get(CONF_PROFILE_ALT) or NO_PROFILE
                ): self._profile_selector(),
                _optional(CONF_PROFILE_SWITCH, self._data.get(CONF_PROFILE_SWITCH)): (
                    selector.EntitySelector()
                ),
                _optional(
                    CONF_PROFILE_SWITCH_VALUE, self._data.get(CONF_PROFILE_SWITCH_VALUE)
                ): selector.TextSelector(),
                _optional(CONF_PROFILE_ALT_FROM, self._data.get(CONF_PROFILE_ALT_FROM)): (
                    selector.TextSelector()
                ),
                _optional(CONF_PROFILE_ALT_TO, self._data.get(CONF_PROFILE_ALT_TO)): (
                    selector.TextSelector()
                ),
            }
        )
        if user_input is not None:
            schema = self.add_suggested_values_to_schema(schema, user_input)
        return self.async_show_form(
            step_id=STEP_BASE,
            data_schema=schema,
            errors=errors,
            description_placeholders={"entity_id": self._data.get(CONF_COVER_ENTITY, "")},
        )

    # --- import of one shutter from FHEM ---------------------------------------

    async def async_step_fhem_import(self, user_input=None) -> SubentryFlowResult:
        """Paste the FHEM export of one shutter (list -r <name>)."""
        errors: dict[str, str] = {}
        if user_input is not None:
            self._fhem = fhem.convert(user_input.get(CONF_FHEM_CFG, ""), loose=True)
            if not self._fhem.shutters:
                errors[CONF_FHEM_CFG] = "fhem_nothing_found"
            elif len(self._fhem.shutters) == 1:
                self._fhem_name = next(iter(self._fhem.shutters))
                return await self.async_step_fhem_entities()
            else:
                return await self.async_step_fhem_pick()
        return self.async_show_form(
            step_id=STEP_FHEM,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_FHEM_CFG): selector.TextSelector(
                        selector.TextSelectorConfig(multiline=True)
                    )
                }
            ),
            errors=errors,
            description_placeholders={"name": self._title or ""},
        )

    async def async_step_fhem_pick(self, user_input=None) -> SubentryFlowResult:
        """Several shutters in the text: which one belongs to this cover."""
        assert self._fhem is not None
        names = list(self._fhem.shutters)
        if user_input is not None:
            self._fhem_name = user_input["shutter"]
            return await self.async_step_fhem_entities()
        guess = fhem.suggest(self._title or "", {n: n for n in names}, minimum=0.0) or names[0]
        entity = self._data.get(CONF_COVER_ENTITY) or ""
        guess = fhem.suggest(entity, {n: n for n in names}) or guess
        return self.async_show_form(
            step_id="fhem_pick",
            data_schema=vol.Schema(
                {
                    vol.Required("shutter", default=guess): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=names, mode=selector.SelectSelectorMode.DROPDOWN
                        )
                    )
                }
            ),
            description_placeholders={"name": self._title or "", "count": str(len(names))},
        )

    async def async_step_fhem_entities(self, user_input=None) -> SubentryFlowResult:
        """FHEM sensors and contacts of this shutter -> Home Assistant entities."""
        assert self._fhem is not None and self._fhem_name is not None
        values = self._fhem.shutters[self._fhem_name]
        references = [r for r in fhem.references_in(values) if r != self._fhem_name]
        if user_input is not None or not references:
            resolved, self._fhem_unmapped = fhem.resolve(
                values, dict(user_input or {}), LEVEL_COVER
            )
            inherited = dict(
                resolve(self._get_entry().options.get(CONF_SETTINGS, {}), self._profile_settings())
            )
            self._fhem_resolved = set(resolved)
            self._fhem_all = dict(resolved)
            self._fhem_values = fhem.without_defaults(resolved, inherited)
            return await self.async_step_fhem_done()
        used = fhem.reference_keys(values)
        guesses = await async_suggest(
            self.hass, ((name, used.get(name, ())) for name in references)
        )
        fields: dict[Any, Any] = {}
        for name in references:
            guess = guesses[name]
            key = (
                vol.Optional(name, description={"suggested_value": guess})
                if guess
                else vol.Optional(name)
            )
            fields[key] = selector.EntitySelector()
        return self.async_show_form(
            step_id="fhem_entities",
            data_schema=vol.Schema(fields),
            description_placeholders={"shutter": self._fhem_name},
        )

    async def async_step_fhem_done(self, user_input=None) -> SubentryFlowResult:
        """What is taken over; back to the menu (then save)."""
        assert self._fhem is not None and self._fhem_name is not None
        if user_input is not None:
            chosen = set(user_input.get("take", list(self._fhem_values)))
            if user_input.get("replace"):
                self.settings.clear()
            for key in self._fhem_resolved - set(self._fhem_values):
                # FHEM value equals the inherited one: inherit again
                self.settings.pop(key, None)
            for key, value in self._fhem_values.items():
                if key in chosen:
                    self.settings[key] = to_storage(BY_KEY[key], value)
            return self._menu()
        texts = await translation.async_get_translations(
            self.hass, self.hass.config.language, "selector", [DOMAIN]
        )

        def label(key: str) -> str:
            return texts.get(f"component.{DOMAIN}.selector.setting_key.options.{key}", key)

        def shown(key: str, value: Any) -> str:
            # Options in the language of Home Assistant
            if BY_KEY[key].kind == SELECT:
                return texts.get(f"component.{DOMAIN}.selector.{key}.options.{value}", str(value))
            return _display(BY_KEY[key], value)

        items = sorted(self._fhem_values.items(), key=lambda kv: label(kv[0]))
        options = [
            selector.SelectOptionDict(value=key, label=f"{label(key)}: {shown(key, value)}")
            for key, value in items
        ]
        prefix = f"{self._fhem_name}: "
        not_transferred = [
            item.removeprefix(prefix)
            for item in self._fhem.not_transferred
            if item.startswith(prefix)
        ]
        dash = "–"
        return self.async_show_form(
            step_id="fhem_done",
            data_schema=vol.Schema(
                {
                    vol.Optional("take", default=[o["value"] for o in options]): _choice(options),
                    vol.Optional("replace", default=False): bool,
                }
                if options
                else {vol.Optional("replace", default=False): bool}
            ),
            description_placeholders={
                "name": self._title or "",
                "shutter": self._fhem_name,
                "count": str(len(options)),
                "unmapped": ", ".join(sorted(set(self._fhem_unmapped))) or dash,
                "not_transferred": ", ".join(not_transferred) or dash,
                # Values from FHEM that equal the inherited ones (stay inherited)
                "inherited": ", ".join(
                    f"{label(key)}: {shown(key, value)}"
                    for key, value in sorted(self._fhem_all.items(), key=lambda kv: label(kv[0]))
                    if key not in self._fhem_values
                )
                or dash,
            },
        )
