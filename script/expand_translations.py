"""Fill the repeated parts of the translation files.

Every field text is written once per language, in ``options.step.<section>``
(fields that do not exist on the global level in
``config_subentries.cover.step.<section>``). This script copies the texts into
the profile and cover steps, the reset lists and the config entities, and
writes ``strings.json`` from ``translations/en.json``.

Run from the repository root:  python script/expand_translations.py
Check only (used by the tests): python script/expand_translations.py --check
"""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
COMPONENT = ROOT / "custom_components" / "autoshutterscontrol"
TRANSLATIONS = COMPONENT / "translations"

_spec = importlib.util.spec_from_file_location("asc_settings", COMPONENT / "engine" / "settings.py")
settings = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
sys.modules["asc_settings"] = settings
_spec.loader.exec_module(settings)  # type: ignore[union-attr]

INHERIT_MARK = "↳ {inh_%s}"

# Names of config entities that differ from the field label: short (the device
# page cuts long names) and sorted morning before evening (Ö < S, M < N)
ENTITY_NAMES = {
    "de": {
        "up_mode": "Öffnen nach",
        "down_mode": "Schließen nach",
        "time_up_early_workday": "Öffnen frühestens (Arbeitstag)",
        "time_up_late_workday": "Öffnen spätestens (Arbeitstag)",
        "time_up_early_free": "Öffnen frühestens (freier Tag)",
        "time_up_late_free": "Öffnen spätestens (freier Tag)",
        "time_down_early_workday": "Schließen frühestens (Arbeitstag)",
        "time_down_late_workday": "Schließen spätestens (Arbeitstag)",
        "time_down_early_free": "Schließen frühestens (freier Tag)",
        "time_down_late_free": "Schließen spätestens (freier Tag)",
        "pause_duration": "Pause endet nach",
        "shading_strategy": "Beschattung Art",
        "brightness_up": "Öffnen ab Helligkeit",
        "brightness_down": "Schließen unter Helligkeit",
        "shading_azimuth_start": "Beschattung Richtung von",
        "shading_azimuth_end": "Beschattung Richtung bis",
        "shading_elevation_min": "Beschattung Sonnenhöhe ab",
        "shading_elevation_max": "Beschattung Sonnenhöhe bis",
        "shading_brightness_start": "Beschattung Helligkeit Beginn",
        "shading_brightness_end": "Beschattung Helligkeit Ende",
        "shading_temp_out_min": "Beschattung Außentemp. ab",
        "rain_window_trigger": "Regenschutz fährt",
        "rain_window_tilted": "Regenschutz: gekippt zählt als",
        "rain_window_lockout": "Regenschutz bei Aussperrschutz",
        "rain_window_lockout_min": "Regenschutz bei Aussperrschutz bis",
        "rain_soon": "Wassertropfenschutz schon bei Regen bald",
        "privacy_up_workday": "Sichtschutz am freien Tag ab Arbeitstag-Zeit",
        "rain_window_soon": "Regenschutz schon bei Regen bald",
    },
    "en": {
        "up_mode": "Morning by",
        "down_mode": "Night by",
        "time_up_early_workday": "Morning earliest (workday)",
        "time_up_late_workday": "Morning latest (workday)",
        "time_up_early_free": "Morning earliest (day off)",
        "time_up_late_free": "Morning latest (day off)",
        "time_down_early_workday": "Night earliest (workday)",
        "time_down_late_workday": "Night latest (workday)",
        "time_down_early_free": "Night earliest (day off)",
        "time_down_late_free": "Night latest (day off)",
        "pause_duration": "Pause ends after",
        "shading_strategy": "Shading kind",
        "brightness_up": "Morning from brightness",
        "brightness_down": "Night below brightness",
        "shading_azimuth_start": "Shading azimuth from",
        "shading_azimuth_end": "Shading azimuth to",
        "shading_elevation_min": "Shading elevation from",
        "shading_elevation_max": "Shading elevation to",
        "shading_brightness_start": "Shading brightness start",
        "shading_brightness_end": "Shading brightness end",
        "shading_temp_out_min": "Shading outdoor temp. from",
        "rain_window_trigger": "Rain protection drives",
        "rain_window_tilted": "Rain protection: tilted counts as",
        "rain_window_lockout": "Rain protection with lock-out",
        "rain_window_lockout_min": "Rain protection with lock-out down to",
        "rain_soon": "Waterdrop protection already at rain soon",
        "privacy_up_workday": "Privacy on days off from workday time",
        "rain_window_soon": "Rain protection already at rain soon",
    },
}


def expand(lang: dict, code: str = "en") -> dict:
    """Return the expanded translation."""
    out = copy.deepcopy(lang)
    options_steps = out["options"]["step"]
    subs = out["config_subentries"]
    cover_steps = subs["cover"]["step"]

    labels: dict[str, str] = {}
    descriptions: dict[str, str] = {}
    # Not on the global level: texts live in the cover steps
    cover_only = {s.key for s in settings.SETTINGS if settings.LEVEL_GLOBAL not in s.levels}
    group_texts: dict[str, dict[str, dict[str, str]]] = {}
    for section in (*settings.SECTIONS, settings.SEC_SUMMARY):
        source = options_steps.get(section, {})
        for part in (source, *source.get("sections", {}).values()):
            labels.update(part.get("data", {}))
            descriptions.update(part.get("data_description", {}))
        group_texts[section] = {
            group: {k: v for k, v in part.items() if k in ("name", "description")}
            for group, part in source.get("sections", {}).items()
        }
        source = cover_steps.get(section, {})
        for part in (source, *source.get("sections", {}).values()):
            for key, text in part.get("data", {}).items():
                if key in cover_only:
                    labels[key] = text
            for key, text in part.get("data_description", {}).items():
                text = text.split("\n↳")[0]
                if key in cover_only and not text.startswith("↳"):
                    descriptions[key] = text
    for section, groups in settings.GROUPS.items():
        missing = [g for g in groups if "name" not in group_texts.get(section, {}).get(g, {})]
        if missing:
            raise SystemExit(f"{code}: options.step.{section}.sections: no name for {missing}")

    def place(step: dict, level: str, section: str, describe) -> None:
        """Field texts of a page: basics in data, the others in their group."""
        step.pop("sections", None)
        groups: dict = {}
        for group, members in settings.grouped(level, section):
            if group is None:
                target = step
            else:
                target = groups[group] = dict(group_texts[section][group])
            target["data"] = {s.key: labels[s.key] for s in members}
            target["data_description"] = {
                s.key: text for s in members if (text := describe(s)) is not None
            }
        if level == settings.LEVEL_GLOBAL:
            # Keep the names of groups that only exist on profiles or covers
            for group, texts in group_texts[section].items():
                groups.setdefault(group, dict(texts))
        if groups:
            step["sections"] = groups

    # Global level never shows the inherit mark
    for section in settings.sections_for(settings.LEVEL_GLOBAL):
        place(
            options_steps[section],
            settings.LEVEL_GLOBAL,
            section,
            lambda s: descriptions.get(s.key),
        )

    # First setup shows the sensors page
    user = out["config"]["step"]["user"]
    sensors = settings.settings_for(settings.LEVEL_GLOBAL, settings.SEC_SENSORS)
    user["data"] = {s.key: labels[s.key] for s in sensors}
    user["data_description"] = {
        s.key: descriptions[s.key] for s in sensors if s.key in descriptions
    }

    section_description = cover_steps[settings.SEC_SCHEDULE]["description"]
    for sub_key, level in (("profile", settings.LEVEL_PROFILE), ("cover", settings.LEVEL_COVER)):
        steps = subs[sub_key]["step"]
        for section in settings.sections_for(level):
            step = steps.setdefault(section, {})
            step["title"] = options_steps[section]["title"]
            step["description"] = section_description

            def inherited(s):
                mark = INHERIT_MARK % s.key
                desc = descriptions.get(s.key)
                return f"{desc}\n{mark}" if desc else mark

            place(step, level, section, inherited)
        steps["reset"] = copy.deepcopy(options_steps["reset"])
        steps["reset"]["description"] = subs[sub_key]["step"]["reset"].get(
            "description", options_steps["reset"].get("description", "")
        )

    selectors = out["selector"]
    inherit_label = selectors["tristate"]["options"]["inherit"]
    selectors["setting_key"] = {
        "options": {s.key: labels[s.key] for s in settings.SETTINGS if s.active}
    }
    for s in settings.SETTINGS:
        if not s.active or s.kind not in (settings.SELECT, settings.MULTI):
            continue
        opts = selectors[s.key]["options"]
        if s.kind == settings.SELECT:
            opts["inherit"] = inherit_label
        missing = [o for o in s.options if o not in opts]
        if missing:
            raise SystemExit(f"selector {s.key}: missing options {missing}")

    entity = out["entity"]
    for s in settings.SETTINGS:
        kind = settings.entity_platform(s)
        if not s.active or not kind or settings.LEVEL_COVER not in s.levels:
            continue
        platform = entity.setdefault(kind, {})
        item: dict = {"name": ENTITY_NAMES.get(code, {}).get(s.key, labels[s.key])}
        if kind == "select":
            item["state"] = {
                "inherit": inherit_label,
                **{o: selectors[s.key]["options"][o] for o in s.options},
            }
        platform[s.key] = item

    # One sub-device per settings page of a cover: "Wohnzimmer · Beschattung"
    menu = cover_steps["menu"]["menu_options"]
    out["device"] = {
        f"section_{section}": {
            "name": "{cover} · " + menu.get(section, options_steps[section]["title"])
        }
        for section in settings.sections_for(settings.LEVEL_COVER)
    }
    return out


def _dump(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main() -> int:
    check = "--check" in sys.argv
    changed = []
    for path in sorted(TRANSLATIONS.glob("*.json")):
        text = path.read_text(encoding="utf-8")
        new = _dump(expand(json.loads(text), path.stem))
        if new != text:
            changed.append(path)
            if not check:
                path.write_text(new, encoding="utf-8")
    strings = COMPONENT / "strings.json"
    en = (TRANSLATIONS / "en.json").read_text(encoding="utf-8")
    if not strings.exists() or strings.read_text(encoding="utf-8") != en:
        changed.append(strings)
        if not check:
            strings.write_text(en, encoding="utf-8")
    if check and changed:
        print("Not expanded:", ", ".join(str(p.relative_to(ROOT)) for p in changed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
