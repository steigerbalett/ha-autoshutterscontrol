"""Edit covers in the sidebar page: list, change several at once, add, duplicate, delete.

The values stay in the subentries, exactly as the dialog stores them. Only
administrators may change anything.
"""

from __future__ import annotations

import asyncio
from collections.abc import Mapping, Sequence
from datetime import time
from typing import Any

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry, ConfigEntryState, ConfigSubentry
from homeassistant.core import HomeAssistant, callback
import voluptuous as vol

from .const import (
    CONF_COVER_ENTITY,
    CONF_PROFILE,
    CONF_SETTINGS,
    DOMAIN,
    SUBENTRY_COVER,
    SUBENTRY_PROFILE,
)
from .engine import fhem
from .engine.resolve import inherited_value, resolve
from .engine.settings import (
    ACTION,
    BASIC,
    BOOL,
    BY_KEY,
    CONDITION,
    COVER_ONLY,
    ENTITIES,
    ENTITY,
    FLOAT,
    INT,
    LEVEL_COVER,
    LEVEL_GLOBAL,
    LEVEL_PROFILE,
    MULTI,
    SELECT,
    SETUP_PRESETS,
    TEXT,
    TIME,
    VIEW_EASY,
    VIEW_EXPERT,
    Setting,
    parse_time,
    sections_for,
    settings_for,
    text_step,
    to_storage,
    view_easy,
)
from .fhem_entities import async_suggest

WS_DATA = f"{DOMAIN}/editor/data"
WS_UPDATE = f"{DOMAIN}/editor/update"
WS_ADD = f"{DOMAIN}/editor/add"
WS_DUPLICATE = f"{DOMAIN}/editor/duplicate"
WS_DELETE = f"{DOMAIN}/editor/delete"
WS_LEVEL_DATA = f"{DOMAIN}/editor/level_data"
WS_LEVEL_UPDATE = f"{DOMAIN}/editor/level_update"
WS_FHEM_READ = f"{DOMAIN}/editor/fhem_read"
WS_FHEM_VALUES = f"{DOMAIN}/editor/fhem_values"
WS_LINK_MOVE = f"{DOMAIN}/editor/link_move"

# Conditions and actions are edited in the dialog only
_SKIP = (CONDITION, ACTION)


@callback
def async_setup_editor(hass: HomeAssistant) -> None:
    """Register the websocket commands of the editor."""
    for command in (
        ws_data,
        ws_update,
        ws_add,
        ws_duplicate,
        ws_delete,
        ws_fhem_read,
        ws_fhem_values,
        ws_level_data,
        ws_level_update,
        ws_link_move,
    ):
        websocket_api.async_register_command(hass, command)


def editable(level: str = LEVEL_COVER) -> list[Setting]:
    """Settings of a level (cover, profile, global) that the page can edit."""
    return [s for s in settings_for(level) if s.kind not in _SKIP]


def _json(value: Any) -> Any:
    if isinstance(value, time):
        return value.strftime("%H:%M")
    if isinstance(value, tuple):
        return list(value)
    return value


def check_value(setting: Setting, value: Any) -> Any:
    """Check one value from the page and return it as it is stored."""
    kind = setting.kind
    if kind in _SKIP:
        raise vol.Invalid(f"{setting.key} can only be changed in the dialog")
    if kind == BOOL:
        if not isinstance(value, bool):
            raise vol.Invalid(f"{setting.key}: true or false")
        return value
    if kind in (INT, FLOAT):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise vol.Invalid(f"{setting.key}: a number")
        if setting.minimum is not None and value < setting.minimum:
            raise vol.Invalid(f"{setting.key}: at least {setting.minimum:g}")
        if setting.maximum is not None and value > setting.maximum:
            raise vol.Invalid(f"{setting.key}: at most {setting.maximum:g}")
        return to_storage(setting, value)
    if kind == TIME:
        try:
            return to_storage(setting, parse_time(str(value)))
        except (ValueError, TypeError) as err:
            raise vol.Invalid(f"{setting.key}: a time HH:MM") from err
    if kind == SELECT:
        if value not in setting.options:
            raise vol.Invalid(f"{setting.key}: one of {', '.join(setting.options)}")
        return value
    if kind == MULTI:
        if not isinstance(value, list) or any(v not in setting.options for v in value):
            raise vol.Invalid(f"{setting.key}: a list of {', '.join(setting.options)}")
        return list(value)
    if kind == ENTITY:
        _check_entity(setting, value)
        return value
    if kind == ENTITIES:
        if not isinstance(value, list):
            raise vol.Invalid(f"{setting.key}: a list of entities")
        for item in value:
            _check_entity(setting, item)
        return list(value)
    if kind == TEXT:
        if not isinstance(value, str):
            raise vol.Invalid(f"{setting.key}: a text")
        return value
    raise vol.Invalid(f"{setting.key}: unknown kind")


def _check_entity(setting: Setting, value: Any) -> None:
    if not isinstance(value, str) or "." not in value:
        raise vol.Invalid(f"{setting.key}: an entity id")
    if setting.domains and value.split(".", 1)[0] not in setting.domains:
        raise vol.Invalid(f"{setting.key}: an entity of {', '.join(setting.domains)}")


def apply_changes(
    current: Mapping[str, Any],
    set_values: Mapping[str, Any],
    clear: list[str],
    level: str = LEVEL_COVER,
) -> dict[str, Any]:
    """New stored settings: only the changed fields, everything else stays."""
    allowed = {s.key for s in editable(level)}
    result = dict(current)
    for key in clear:
        if key not in allowed:
            raise vol.Invalid(f"unknown setting {key}")
        result.pop(key, None)
    for key, value in set_values.items():
        if key not in allowed:
            raise vol.Invalid(f"unknown setting {key}")
        if value is None:
            result.pop(key, None)
        else:
            result[key] = check_value(BY_KEY[key], value)
    return result


def _entry(hass: HomeAssistant) -> ConfigEntry | None:
    entries = hass.config_entries.async_loaded_entries(DOMAIN)
    return entries[0] if entries else None


def _profiles(entry: ConfigEntry) -> dict[str, ConfigSubentry]:
    return {k: s for k, s in entry.subentries.items() if s.subentry_type == SUBENTRY_PROFILE}


def _covers(entry: ConfigEntry) -> dict[str, ConfigSubentry]:
    return {k: s for k, s in entry.subentries.items() if s.subentry_type == SUBENTRY_COVER}


def _fields(level: str) -> list[dict[str, Any]]:
    return [
        {
            "key": s.key,
            "kind": s.kind,
            "section": s.section,
            "texts": text_step(s.key),
            "options": list(s.options),
            "min": s.minimum,
            "max": s.maximum,
            "step": s.step,
            "unit": s.unit,
            "domains": list(s.domains),
            "default": _json(s.default),
            "basic": s.key in BASIC,
        }
        for s in editable(level)
    ]


def _sections(level: str) -> list[str]:
    return [sec for sec in sections_for(level) if any(s.section == sec for s in editable(level))]


def level_data(entry: ConfigEntry, level: str, profile_id: str | None) -> dict[str, Any]:
    """Fields, own and inherited values of the global settings or of one profile."""
    global_settings = entry.options.get(CONF_SETTINGS, {})
    if level == LEVEL_GLOBAL:
        own, title = global_settings, None
    else:
        profile = _profiles(entry)[profile_id]  # type: ignore[index]
        own, title = profile.data.get(CONF_SETTINGS, {}), profile.title
    inherited = {}
    for s in editable(level):
        value, source = inherited_value(s.key, level, global_settings, None, own)
        inherited[s.key] = [_json(value), source]
    return {
        "level": level,
        "id": profile_id,
        "title": title,
        "sections": _sections(level),
        "fields": _fields(level),
        "settings": dict(own),
        "inherited": inherited,
        "admin": False,
    }


def editor_data(entry: ConfigEntry) -> dict[str, Any]:
    """Everything the page needs."""
    global_settings = entry.options.get(CONF_SETTINGS, {})
    profiles = _profiles(entry)
    fields = _fields(LEVEL_COVER)
    covers = []
    for sub_id, sub in sorted(_covers(entry).items(), key=lambda item: item[1].title.lower()):
        profile_id = sub.data.get(CONF_PROFILE)
        profile = profiles.get(profile_id) if profile_id else None
        profile_settings = profile.data.get(CONF_SETTINGS, {}) if profile else None
        inherited = {}
        for s in editable():
            value, source = inherited_value(
                s.key,
                LEVEL_COVER,
                global_settings,
                profile_settings,
                sub.data.get(CONF_SETTINGS, {}),
            )
            inherited[s.key] = [_json(value), source]
        covers.append(
            {
                "subentry_id": sub_id,
                "title": sub.title,
                "cover_entity": sub.data.get(CONF_COVER_ENTITY),
                "profile": profile_id,
                "settings": dict(sub.data.get(CONF_SETTINGS, {})),
                "inherited": inherited,
            }
        )
    return {
        "sections": _sections(LEVEL_COVER),
        "fields": fields,
        "view": VIEW_EASY if view_easy(global_settings) else VIEW_EXPERT,
        # Presets the page can load into the fields (saved with Submit)
        "presets": {name: dict(values) for name, values in SETUP_PRESETS.items()},
        "profiles": [
            {
                "id": k,
                "title": p.title,
                "own": len(p.data.get(CONF_SETTINGS, {})),
                "covers": sum(1 for c in _covers(entry).values() if c.data.get(CONF_PROFILE) == k),
            }
            for k, p in sorted(profiles.items(), key=lambda item: item[1].title.lower())
        ],
        "covers": covers,
    }


def _not_loaded(connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    connection.send_error(msg["id"], "not_loaded", "AutoShuttersControl is not loaded")


@websocket_api.websocket_command({vol.Required("type"): WS_DATA})
@websocket_api.require_admin
@callback
def ws_data(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Fields, profiles and covers with their own and inherited values."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    data = editor_data(entry)
    data["admin"] = bool(connection.user and connection.user.is_admin)
    connection.send_result(msg["id"], data)


def _cover_ids(
    entry: ConfigEntry, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> list[str] | None:
    covers = _covers(entry)
    unknown = [i for i in msg["subentry_ids"] if i not in covers]
    if unknown:
        connection.send_error(msg["id"], "not_found", f"Unknown cover {', '.join(unknown)}")
        return None
    return list(msg["subentry_ids"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_UPDATE,
        vol.Required("subentry_ids"): [str],
        vol.Optional("set", default={}): {str: vol.Any(None, bool, int, float, str, [str])},
        vol.Optional("clear", default=[]): [str],
        # Profile: missing = unchanged, None = no profile
        vol.Optional("profile"): vol.Any(None, str),
        vol.Optional("title"): str,
    }
)
@websocket_api.require_admin
@callback
def ws_update(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Apply the changed fields to every selected cover."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    ids = _cover_ids(entry, connection, msg)
    if ids is None:
        return
    if "profile" in msg and msg["profile"] is not None and msg["profile"] not in _profiles(entry):
        connection.send_error(msg["id"], "not_found", "Unknown profile")
        return
    if "title" in msg and (len(ids) != 1 or not msg["title"].strip()):
        connection.send_error(msg["id"], "invalid_format", "A name needs exactly one cover")
        return
    new: dict[str, dict[str, Any]] = {}
    try:
        for sub_id in ids:
            sub = entry.subentries[sub_id]
            data = dict(sub.data)
            data[CONF_SETTINGS] = apply_changes(
                sub.data.get(CONF_SETTINGS, {}), msg["set"], msg["clear"]
            )
            if "profile" in msg:
                data[CONF_PROFILE] = msg["profile"]
            new[sub_id] = data
    except vol.Invalid as err:
        connection.send_error(msg["id"], "invalid_format", str(err))
        return
    changed = 0
    for sub_id, data in new.items():
        sub = entry.subentries[sub_id]
        kwargs: dict[str, Any] = {"data": data}
        if "title" in msg:
            kwargs["title"] = msg["title"].strip()
        if hass.config_entries.async_update_subentry(entry, sub, **kwargs):
            changed += 1
    connection.send_result(msg["id"], {"changed": changed})


def _configured(entry: ConfigEntry) -> set[str]:
    return {s.data.get(CONF_COVER_ENTITY) for s in _covers(entry).values()}


def _title(hass: HomeAssistant, entity_id: str) -> str:
    state = hass.states.get(entity_id)
    return state.name if state else entity_id


def _check_new(
    hass: HomeAssistant,
    entry: ConfigEntry,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> list[str] | None:
    entities = list(dict.fromkeys(msg["cover_entities"]))
    taken = _configured(entry)
    bad = [e for e in entities if not e.startswith("cover.") or e in taken]
    if bad or not entities:
        connection.send_error(
            msg["id"], "invalid_format", f"Not a new cover: {', '.join(bad) or '–'}"
        )
        return None
    return entities


async def _settled(
    hass: HomeAssistant,
    entry_id: str,
    present: Sequence[str] = (),
    absent: Sequence[str] = (),
    timeout: float = 60,
) -> None:
    """Wait until the covers run (or are gone), so the page shows them at once."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + timeout
    while loop.time() < deadline:
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry is not None and entry.state is ConfigEntryState.LOADED:
            controllers = entry.runtime_data.controllers
            if all(i in controllers for i in present) and not any(i in controllers for i in absent):
                return
        await asyncio.sleep(0.05)


def _add(
    hass: HomeAssistant, entry: ConfigEntry, entity_id: str, profile: str | None, settings: dict
) -> str:
    sub = ConfigSubentry(
        data={CONF_COVER_ENTITY: entity_id, CONF_PROFILE: profile, CONF_SETTINGS: settings},
        subentry_type=SUBENTRY_COVER,
        title=_title(hass, entity_id),
        unique_id=entity_id,
    )
    hass.config_entries.async_add_subentry(entry, sub)
    return sub.subentry_id


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_ADD,
        vol.Required("cover_entities"): [str],
        vol.Optional("profile"): vol.Any(None, str),
        vol.Optional("preset"): vol.Any(None, vol.In(list(SETUP_PRESETS))),
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_add(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Add covers (as *Add covers* on the entry)."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    entities = _check_new(hass, entry, connection, msg)
    if entities is None:
        return
    profile = msg.get("profile")
    if profile is not None and profile not in _profiles(entry):
        connection.send_error(msg["id"], "not_found", "Unknown profile")
        return
    preset = SETUP_PRESETS.get(msg.get("preset") or "", {})
    settings = {k: to_storage(BY_KEY[k], v) for k, v in preset.items()}
    ids = [_add(hass, entry, e, profile, dict(settings)) for e in entities]
    await _settled(hass, entry.entry_id, present=ids)
    connection.send_result(msg["id"], {"subentry_ids": ids})


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_DUPLICATE,
        vol.Required("subentry_id"): str,
        vol.Required("cover_entities"): [str],
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_duplicate(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """New covers with the profile and the own values of an existing one."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    source = _covers(entry).get(msg["subentry_id"])
    if source is None:
        connection.send_error(msg["id"], "not_found", "Unknown cover")
        return
    entities = _check_new(hass, entry, connection, msg)
    if entities is None:
        return
    # Devices of this one window (contacts, room sensors) do not fit the new cover
    settings = {
        k: v
        for k, v in source.data.get(CONF_SETTINGS, {}).items()
        if not (
            k in BY_KEY and BY_KEY[k].levels == COVER_ONLY and BY_KEY[k].kind in (ENTITY, ENTITIES)
        )
    }
    profile = source.data.get(CONF_PROFILE)
    ids = [_add(hass, entry, e, profile, dict(settings)) for e in entities]
    await _settled(hass, entry.entry_id, present=ids)
    connection.send_result(msg["id"], {"subentry_ids": ids})


@websocket_api.websocket_command(
    {vol.Required("type"): WS_DELETE, vol.Required("subentry_ids"): [str]}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Remove covers from AutoShuttersControl (the cover itself stays)."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    ids = _cover_ids(entry, connection, msg)
    if ids is None:
        return
    for sub_id in ids:
        hass.config_entries.async_remove_subentry(entry, sub_id)
    await _settled(hass, entry.entry_id, absent=ids)
    connection.send_result(msg["id"], {"removed": len(ids)})


# --- import of one cover from FHEM ------------------------------------------------


def _fhem_shutter(imp: fhem.FhemImport, sub: ConfigSubentry, wanted: str | None) -> str | None:
    """The FHEM shutter for this cover: the wanted one, else the most similar name."""
    names = list(imp.shutters)
    if not names:
        return None
    if wanted in imp.shutters:
        return wanted
    options = {n: n for n in names}
    guess = fhem.suggest(sub.title, options, minimum=0.0) or names[0]
    return fhem.suggest(sub.data.get(CONF_COVER_ENTITY) or "", options) or guess


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_FHEM_READ,
        vol.Required("subentry_id"): str,
        vol.Required("text"): str,
        vol.Optional("shutter"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_fhem_read(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Read the FHEM export: shutters, the FHEM devices used and a suggested entity each."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    sub = _covers(entry).get(msg["subentry_id"])
    if sub is None:
        connection.send_error(msg["id"], "not_found", "Unknown cover")
        return
    imp = fhem.convert(msg["text"], loose=True)
    shutter = _fhem_shutter(imp, sub, msg.get("shutter"))
    references: list[dict[str, Any]] = []
    not_transferred: list[str] = []
    if shutter is not None:
        used = fhem.reference_keys(imp.shutters[shutter])
        devices = [device for device in sorted(used) if device != shutter]
        guesses = await async_suggest(hass, ((device, used[device]) for device in devices))
        for device in devices:
            keys = sorted(used[device])
            references.append(
                {
                    "device": device,
                    "keys": keys,
                    "domains": sorted(fhem.allowed_domains(keys)),
                    "suggestion": guesses[device],
                }
            )
        prefix = f"{shutter}: "
        not_transferred = [
            item.removeprefix(prefix) for item in imp.not_transferred if item.startswith(prefix)
        ]
    connection.send_result(
        msg["id"],
        {
            "shutters": list(imp.shutters),
            "shutter": shutter,
            "references": references,
            "not_transferred": not_transferred,
        },
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_FHEM_VALUES,
        vol.Required("subentry_id"): str,
        vol.Required("text"): str,
        vol.Required("shutter"): str,
        vol.Optional("entities", default={}): {str: vol.Any(None, str)},
    }
)
@websocket_api.require_admin
@callback
def ws_fhem_values(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """The values of the FHEM shutter for this cover, as the page stores them.

    Nothing is saved: the page shows the values as changes, the user checks
    them and saves. ``inherit``: FHEM has the inherited value, so an own value
    of the cover is removed.
    """
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    sub = _covers(entry).get(msg["subentry_id"])
    if sub is None:
        connection.send_error(msg["id"], "not_found", "Unknown cover")
        return
    imp = fhem.convert(msg["text"], loose=True)
    if msg["shutter"] not in imp.shutters:
        connection.send_error(msg["id"], "not_found", "Unknown FHEM device")
        return
    mapping = {k: v for k, v in msg["entities"].items() if v}
    resolved, unmapped = fhem.resolve(imp.shutters[msg["shutter"]], mapping, LEVEL_COVER)
    profile_id = sub.data.get(CONF_PROFILE)
    profile = _profiles(entry).get(profile_id) if profile_id else None
    inherited = dict(
        resolve(
            entry.options.get(CONF_SETTINGS, {}),
            profile.data.get(CONF_SETTINGS, {}) if profile else None,
        )
    )
    allowed = {s.key for s in editable()}
    own = fhem.without_defaults(resolved, inherited)
    values = {k: to_storage(BY_KEY[k], v) for k, v in own.items() if k in allowed}
    connection.send_result(
        msg["id"],
        {
            "values": values,
            "inherit": sorted(k for k in set(resolved) - set(own) if k in allowed),
            "skipped": sorted(k for k in own if k not in allowed),
            "unmapped": sorted(set(unmapped)),
            # FHEM: window handle with tilted, Home Assistant: only an open/closed contact
            "tilted_lost": fhem.tilted_lost(imp.shutters[msg["shutter"]], resolved),
            # Every value taken from FHEM (also those that stay inherited), for the report
            "all": {k: to_storage(BY_KEY[k], v) for k, v in resolved.items() if k in allowed},
        },
    )


# --- global settings and profiles --------------------------------------------------

_LEVEL = vol.In([LEVEL_GLOBAL, LEVEL_PROFILE])


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_LEVEL_DATA,
        vol.Required("level"): _LEVEL,
        vol.Optional("profile_id"): str,
    }
)
@websocket_api.require_admin
@callback
def ws_level_data(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Global settings or one profile for the edit form."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    profile_id = msg.get("profile_id")
    if msg["level"] == LEVEL_PROFILE and profile_id not in _profiles(entry):
        connection.send_error(msg["id"], "not_found", "Unknown profile")
        return
    data = level_data(entry, msg["level"], profile_id)
    data["admin"] = bool(connection.user and connection.user.is_admin)
    connection.send_result(msg["id"], data)


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_LEVEL_UPDATE,
        vol.Required("level"): _LEVEL,
        vol.Optional("profile_id"): str,
        vol.Optional("set", default={}): {str: vol.Any(None, bool, int, float, str, [str])},
        vol.Optional("clear", default=[]): [str],
        vol.Optional("title"): str,
    }
)
@websocket_api.require_admin
@callback
def ws_level_update(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Save the changed fields of the global settings or of one profile."""
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    level = msg["level"]
    profile = None
    if level == LEVEL_PROFILE:
        profile = _profiles(entry).get(msg.get("profile_id") or "")
        if profile is None:
            connection.send_error(msg["id"], "not_found", "Unknown profile")
            return
        current = profile.data.get(CONF_SETTINGS, {})
    else:
        current = entry.options.get(CONF_SETTINGS, {})
    if "title" in msg and (profile is None or not msg["title"].strip()):
        connection.send_error(msg["id"], "invalid_format", "Only a profile has a name")
        return
    try:
        new = apply_changes(current, msg["set"], msg["clear"], level)
    except vol.Invalid as err:
        connection.send_error(msg["id"], "invalid_format", str(err))
        return
    if profile is None:
        changed = hass.config_entries.async_update_entry(
            entry, options={**entry.options, CONF_SETTINGS: new}
        )
    else:
        kwargs: dict[str, Any] = {"data": {**profile.data, CONF_SETTINGS: new}}
        if "title" in msg:
            kwargs["title"] = msg["title"].strip()
        changed = hass.config_entries.async_update_subentry(entry, profile, **kwargs)
    connection.send_result(msg["id"], {"changed": int(bool(changed))})


def move_link(
    values: Mapping[str, Any], entity_id: str, key: str, to: str | None, level: str
) -> dict[str, Any] | None:
    """Own settings of one level with the entity moved from ``key`` to ``to``.

    ``to`` None removes the link. None: the entity is not an own value of
    ``key`` on this level (nothing to change).
    """
    old = values.get(key)
    items = [old] if isinstance(old, str) else list(old or [])
    if entity_id not in items:
        return None
    out = dict(values)
    items.remove(entity_id)
    if BY_KEY[key].kind == ENTITY or not items:
        out.pop(key, None)
    else:
        out[key] = items
    if to is not None and level in BY_KEY[to].levels:
        target = BY_KEY[to]
        if target.kind == ENTITY:
            out[to] = entity_id
        else:
            current = out.get(to)
            listed = [current] if isinstance(current, str) else list(current or [])
            if entity_id not in listed:
                listed.append(entity_id)
            out[to] = listed
    return out


@websocket_api.websocket_command(
    {
        vol.Required("type"): WS_LINK_MOVE,
        vol.Required("entity_id"): str,
        vol.Required("setting"): str,
        vol.Optional("to"): vol.Any(None, str),
    }
)
@websocket_api.require_admin
@callback
def ws_link_move(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Move a linked entity to another field of its page, or remove the link.

    Changes every level where the entity is an own value of the field: the
    global settings, the profiles and the covers.
    """
    entry = _entry(hass)
    if entry is None:
        _not_loaded(connection, msg)
        return
    entity_id, key, to = msg["entity_id"], msg["setting"], msg.get("to")
    setting = BY_KEY.get(key)
    if setting is None or setting.kind not in (ENTITY, ENTITIES):
        connection.send_error(msg["id"], "invalid_format", f"{key}: not an entity field")
        return
    if to is not None:
        target = BY_KEY.get(to)
        if target is None or target.kind not in (ENTITY, ENTITIES):
            connection.send_error(msg["id"], "invalid_format", f"{to}: not an entity field")
            return
        try:
            _check_entity(target, entity_id)
        except vol.Invalid as err:
            connection.send_error(msg["id"], "invalid_format", str(err))
            return
    changed = 0
    new = move_link(entry.options.get(CONF_SETTINGS, {}), entity_id, key, to, LEVEL_GLOBAL)
    if new is not None:
        hass.config_entries.async_update_entry(entry, options={**entry.options, CONF_SETTINGS: new})
        changed += 1
    for sub in list(entry.subentries.values()):
        level = LEVEL_PROFILE if sub.subentry_type == "profile" else LEVEL_COVER
        new = move_link(sub.data.get(CONF_SETTINGS, {}), entity_id, key, to, level)
        if new is not None:
            hass.config_entries.async_update_subentry(
                entry, sub, data={**sub.data, CONF_SETTINGS: new}
            )
            changed += 1
    connection.send_result(msg["id"], {"changed": changed})
