"""Export and import of the settings as text (YAML, JSON is read too).

One document for everything (global settings, profiles, covers) or for one
profile or cover. Values are written as they are stored in the config
entries. On import every value is checked against the settings registry;
unknown keys and values that do not fit are reported, not taken over.

This module has no Home Assistant imports.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

import yaml

from .settings import (
    ACTION,
    BOOL,
    BY_KEY,
    CONDITION,
    ENTITIES,
    ENTITY,
    FLOAT,
    INT,
    MULTI,
    SELECT,
    TEXT,
    TIME,
    rain_window_values,
    to_storage,
)

FORMAT = "autoshutterscontrol/1"
KIND_ALL = "all"
KIND_PROFILE = "profile"
KIND_COVER = "cover"
# Cover data next to the settings (profile names instead of ids)
COVER_KEYS = (
    "profile_switch_entity",
    "profile_switch_value",
    "profile_alt_from",
    "profile_alt_to",
)


class BackupError(ValueError):
    """The text is not an export of this integration."""


@dataclass
class Item:
    """One profile or cover of an import."""

    name: str
    settings: dict[str, Any]
    cover: str | None = None
    profile: str | None = None
    profile_alt: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class Backup:
    """Parsed import."""

    kind: str
    global_settings: dict[str, Any] | None = None
    profiles: list[Item] = field(default_factory=list)
    covers: list[Item] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)


def _clean(settings: Mapping[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in sorted(settings.items()) if v is not None}


def dump(
    global_settings: Mapping[str, Any] | None,
    profiles: list[tuple[str, Mapping[str, Any]]],
    covers: list[tuple[str, Mapping[str, Any]]],
    *,
    kind: str = KIND_ALL,
    version: str = "",
) -> str:
    """Export as YAML.

    ``profiles`` are (name, settings). ``covers`` are (name, data) with the
    keys cover, profile, profile_alt (names), the cover keys and settings.
    """
    doc: dict[str, Any] = {"format": FORMAT, "kind": kind}
    if version:
        doc["version"] = version
    if global_settings is not None:
        doc["global"] = _clean(global_settings)
    if profiles:
        doc["profiles"] = [{"name": n, "settings": _clean(s)} for n, s in profiles]
    if covers:
        out = []
        for name, data in covers:
            item: dict[str, Any] = {"name": name, "cover": data.get("cover")}
            for key in ("profile", "profile_alt", *COVER_KEYS):
                if data.get(key) not in (None, ""):
                    item[key] = data[key]
            item["settings"] = _clean(data.get("settings") or {})
            out.append(item)
        doc["covers"] = out
    return yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=100)


def _value(key: str, value: Any, level: str) -> Any:
    """Checked value in the storage format; ValueError if it does not fit."""
    setting = BY_KEY.get(key)
    if setting is None or not setting.active:
        raise KeyError(key)
    if level not in setting.levels:
        raise KeyError(key)
    kind = setting.kind
    if kind == BOOL:
        if not isinstance(value, bool):
            raise ValueError(key)
    elif kind in (INT, FLOAT):
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise ValueError(key)
        number = float(value)
        if kind == INT and number != int(number):
            raise ValueError(key)
        if setting.minimum is not None and number < setting.minimum:
            raise ValueError(key)
        if setting.maximum is not None and number > setting.maximum:
            raise ValueError(key)
    elif kind == SELECT:
        if value not in setting.options:
            raise ValueError(key)
    elif kind == MULTI:
        if not isinstance(value, list) or any(v not in setting.options for v in value):
            raise ValueError(key)
    elif kind == ENTITIES:
        if isinstance(value, str):
            # Export of an older version: one entity
            value = [value]
        if not isinstance(value, list) or not all(isinstance(v, str) and "." in v for v in value):
            raise ValueError(key)
    elif kind == ENTITY:
        if not isinstance(value, str) or "." not in value:
            raise ValueError(key)
    elif kind in (CONDITION, ACTION):
        if not isinstance(value, list) or not all(isinstance(v, dict) for v in value):
            raise ValueError(key)
    elif kind == TEXT:
        value = str(value)
    elif kind == TIME:
        value = str(value)
    return to_storage(setting, value)


def settings_from(raw: Any, level: str, where: str, skipped: list[str]) -> dict[str, Any]:
    """Checked settings of one level; what does not fit goes to ``skipped``."""
    if not isinstance(raw, Mapping):
        return {}
    raw = rain_window_values(raw) or raw
    out: dict[str, Any] = {}
    for key, value in raw.items():
        if value is None:
            continue
        try:
            out[str(key)] = _value(str(key), value, level)
        except KeyError:
            skipped.append(f"{where}: {key}")
        except (TypeError, ValueError):
            skipped.append(f"{where}: {key} = {value}")
    return out


def parse(text: str) -> Backup:
    """Read an export (YAML or JSON)."""
    try:
        doc = yaml.safe_load(text)
    except yaml.YAMLError as err:
        raise BackupError("yaml") from err
    if not isinstance(doc, Mapping) or doc.get("format") != FORMAT:
        raise BackupError("format")
    skipped: list[str] = []
    result = Backup(kind=str(doc.get("kind") or KIND_ALL), skipped=skipped)
    if "global" in doc:
        result.global_settings = settings_from(doc["global"], "global", "global", skipped)
    for raw in doc.get("profiles") or []:
        if not isinstance(raw, Mapping) or not raw.get("name"):
            continue
        name = str(raw["name"])
        result.profiles.append(
            Item(name, settings_from(raw.get("settings"), "profile", name, skipped))
        )
    for raw in doc.get("covers") or []:
        if not isinstance(raw, Mapping):
            continue
        name = str(raw.get("name") or raw.get("cover") or "")
        cover = raw.get("cover")
        result.covers.append(
            Item(
                name,
                settings_from(raw.get("settings"), "cover", name, skipped),
                cover=str(cover) if cover else None,
                profile=str(raw["profile"]) if raw.get("profile") else None,
                profile_alt=str(raw["profile_alt"]) if raw.get("profile_alt") else None,
                extra={k: raw[k] for k in COVER_KEYS if raw.get(k) not in (None, "")},
            )
        )
    return result


def pick(backup: Backup, level: str, name: str, cover: str | None = None) -> Item | None:
    """The item of an import that fits one profile or cover.

    By cover entity, then by name, then the only one of that level.
    """
    items = backup.covers if level == "cover" else backup.profiles
    if cover:
        for item in items:
            if item.cover == cover:
                return item
    for item in items:
        if item.name == name:
            return item
    if len(items) == 1:
        return items[0]
    return None
