"""2026.12.1-beta.3: FHEM import takes saved states and slat values."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.autoshutterscontrol.engine import fhem

from .helpers import COVER, COVER2, mock_cover_services, set_cover, setup_entry, setup_hass

LIST = """defmod ASC AutoShuttersControl
attr ASC ASC_autoShuttersControlMorning on
setstate ASC active
setstate ASC 2026-12-01 10:00:00 ascEnable on
setstate ASC 2026-12-01 10:00:00 controlShading off
setstate ASC 2026-12-01 10:00:00 partyMode on
setstate ASC 2026-12-01 10:00:00 selfDefense on
setstate ASC 2026-12-01 10:00:00 sunriseTimeWeHoliday off
setstate ASC 2026-12-01 10:00:00 hardLockOut off
setstate ASC 2026-12-01 10:00:00 Rollo_Kitchen_nextAstroTimeEvent 08:00
defmod Rollo_Living_Room CUL_HM 1234
attr Rollo_Living_Room ASC 2
attr Rollo_Living_Room ASC_Closed_Pos 10
setstate Rollo_Living_Room 2026-12-01 10:00:00 ASC_Enable on
defmod Rollo_Kitchen CUL_HM 5678
attr Rollo_Kitchen ASC 2
attr Rollo_Kitchen ASC_SlatPosCmd_SlatDevice dim:Kitchen_Slats
attr Rollo_Kitchen ASC_Shading_Pos 30:75
attr Rollo_Kitchen ASC_Closed_Pos 0:0
attr Rollo_Kitchen ASC_Open_Pos 100:100
attr Rollo_Kitchen ASC_Ventilate_Pos 70:Lueften
attr Rollo_Kitchen ASC_PrivacyDown_Pos 50:40
setstate Rollo_Kitchen 2026-12-01 10:00:00 ASC_Enable off
"""


def test_saved_states() -> None:
    imp = fhem.convert(LIST)
    assert imp.switches == {
        "morning": True,
        "automatic": True,
        "shading": False,
        "party": True,
        "self_defense": True,
        "weekend_times": False,
        "hardware_lock": False,
    }
    assert imp.enabled == {"Rollo_Living_Room": True, "Rollo_Kitchen": False}


def test_slat_values() -> None:
    kitchen = fhem.convert(LIST).shutters["Rollo_Kitchen"]
    assert (kitchen["pos_shading"], kitchen["tilt_shading"]) == (30, 75)
    assert (kitchen["tilt_open"], kitchen["tilt_closed"], kitchen["tilt_privacy"]) == (100, 0, 40)
    # "70:Lueften" is a fixed command of the actuator: only the position
    assert kitchen["pos_ventilate"] == 70 and "tilt_ventilate" not in kitchen
    assert kitchen["tilt_entity"] == fhem.Ref("Kitchen_Slats")
    assert kitchen["cover_type"] == "blind"
    assert "Rollo_Kitchen: ASC_SlatPosCmd_SlatDevice" not in fhem.convert(LIST).not_transferred


async def test_import_applies_states(hass: HomeAssistant) -> None:
    await setup_hass(hass)
    set_cover(hass, COVER, position=100)
    set_cover(hass, COVER2, position=100)
    hass.states.async_set("cover.kitchen_slats", "open", {"friendly_name": "Kitchen slats"})
    mock_cover_services(hass)
    entry = await setup_entry(hass, {}, [])
    manager = entry.runtime_data
    result = await hass.config_entries.options.async_init(entry.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "fhem_import"}
    )
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"fhem_cfg": LIST}
    )
    assert result["step_id"] == "fhem_covers"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"Rollo_Living_Room": COVER, "Rollo_Kitchen": COVER2}
    )
    assert result["step_id"] == "fhem_entities"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"Kitchen_Slats": "cover.kitchen_slats"}
    )
    assert result["step_id"] == "fhem_done"
    result = await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert manager.switches["party"] is True
    assert manager.switches["shading"] is False
    assert manager.switches["hardware_lock"] is False
    by_cover = {c.cover_entity: c for c in entry.runtime_data.controllers.values()}
    assert by_cover[COVER2].switches["automatic"] is False
    assert by_cover[COVER].switches["automatic"] is True
    kitchen = next(
        sub.data["settings"]
        for sub in entry.subentries.values()
        if sub.data.get("cover_entity") == COVER2
    )
    assert kitchen["tilt_entity"] == "cover.kitchen_slats"
    assert kitchen["tilt_shading"] == 75
