"""Own values of a cover beat the profile and the global settings."""

from homeassistant.core import HomeAssistant

from custom_components.autoshutterscontrol.engine.settings import (
    BOOL,
    INT,
    LEVEL_COVER,
    LEVEL_GLOBAL,
    SELECT,
    SETTINGS,
    to_storage,
)
from custom_components.autoshutterscontrol.services import write_cover_setting

from .helpers import COVER, cover_subentry, mock_cover_services, set_cover, setup_entry, setup_hass


def _two(s):
    if s.kind == BOOL:
        return (not s.default, s.default)
    if s.kind == INT:
        lo = s.minimum if s.minimum is not None else 0
        hi = s.maximum if s.maximum is not None else lo + 10
        return (lo, hi) if s.default != lo else (hi, lo)
    if s.kind == SELECT and len(s.options) > 1:
        o = [x for x in s.options if x != s.default]
        return (o[0], s.default)
    return None


async def test_cover_beats_global(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    mock_cover_services(hass)
    glob, cov = {}, {}
    for s in SETTINGS:
        if LEVEL_COVER in s.levels and LEVEL_GLOBAL in s.levels and (p := _two(s)):
            glob[s.key] = to_storage(s, p[0])
            cov[s.key] = to_storage(s, p[1])
    entry = await setup_entry(hass, glob, [cover_subentry(settings=cov)])
    ctl = next(iter(entry.runtime_data.controllers.values()))
    bad = {k: (ctl.cfg[k], ctl.cfg.source(k)) for k in cov if ctl.cfg.source(k) != "cover"}
    assert len(cov) > 100
    # Change one cover value through the entity path
    sid = ctl.subentry_id
    for k in list(cov)[:40]:
        write_cover_setting(hass, entry.runtime_data, sid, k, glob[k])
        await hass.async_block_till_done()
        assert ctl.cfg[k] == entry.runtime_data.resolve_cover(sid)[k], k
    assert not bad


def test_free_evening_takes_workday_of_same_level() -> None:
    from datetime import time

    from custom_components.autoshutterscontrol.engine.resolve import inherited_value, resolve

    glob = {"time_down_early_free": "18:00:00", "time_down_early_workday": "17:00:00"}
    prof = {"time_down_late_workday": "21:00:00"}
    cover = {"time_down_early_workday": "17:30:00"}
    cfg = resolve(glob, prof, cover)
    # Own workday time before the global time of the day off
    assert cfg["time_down_early_free"] == time(17, 30)
    assert cfg.source("time_down_early_free") == "cover"
    assert cfg["time_down_late_free"] == time(21, 0)
    assert cfg.source("time_down_late_free") == "profile"
    # Without own values: the global value of the day off wins over the global workday
    cfg = resolve(glob, None, {})
    assert cfg["time_down_early_free"] == time(18, 0)
    # Global without a day off value: the global workday value
    cfg = resolve({"time_down_early_workday": "17:00:00"}, None, {})
    assert cfg["time_down_early_free"] == time(17, 0)
    # Own value of the day off wins
    cfg = resolve(glob, None, {**cover, "time_down_early_free": "16:30:00"})
    assert cfg["time_down_early_free"] == time(16, 30)
    # Placeholder in the editor
    assert inherited_value("time_down_early_free", "cover", glob, prof, cover) == (
        time(17, 30),
        "time_down_early_workday",
    )
    assert inherited_value("time_down_late_free", "cover", glob, prof, {}) == (
        time(21, 0),
        "profile",
    )


def test_special_values_take_the_general_value_of_the_same_level() -> None:
    from datetime import time

    from custom_components.autoshutterscontrol.engine.resolve import inherited_value, resolve

    glob = {"pos_sleep": 20, "time_up_early_free": "09:00:00", "pos_privacy_up": 70}
    cover = {"pos_closed": 40, "time_up_early_workday": "06:15:00", "pos_privacy": 60}
    cfg = resolve(glob, None, cover)
    assert cfg["pos_sleep"] == 40
    assert cfg["time_up_early_free"] == time(6, 15)
    assert cfg["pos_privacy_up"] == 60
    # Nothing on the cover: the global special values
    cfg = resolve(glob, None, {})
    assert cfg["pos_sleep"] == 20
    assert cfg["time_up_early_free"] == time(9, 0)
    assert inherited_value("pos_sleep", "cover", glob, None, cover) == (40, "pos_closed")
    assert inherited_value("pos_sleep", "cover", glob, None, {}) == (20, "global")
    # Global level: own general value before the default of the special value
    assert inherited_value("pos_shading_alt", "global", {}, None, {"pos_shading": 25}) == (
        25,
        "pos_shading",
    )


async def test_window_fields_migrated(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    mock_cover_services(hass)
    entry = await setup_entry(
        hass,
        {},
        [
            cover_subentry(
                settings={
                    "window_state_sensor": ["binary_sensor.fenster", "sensor.griff"],
                    "window_open_sensor": ["binary_sensor.tuer", "sensor.falsch"],
                }
            )
        ],
    )
    sub = next(s for s in entry.subentries.values() if s.subentry_type == "cover")
    settings = sub.data["settings"]
    assert settings["window_open_sensor"] == ["binary_sensor.tuer", "binary_sensor.fenster"]
    assert settings["window_state_sensor"] == ["sensor.griff", "sensor.falsch"]
