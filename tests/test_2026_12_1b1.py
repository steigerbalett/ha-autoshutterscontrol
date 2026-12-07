"""2026.12.1-beta.1: FHEM import checked against the FHEM module."""

from __future__ import annotations

from datetime import time

from custom_components.autoshutterscontrol.engine import fhem

ASC_DEV = """defmod ASC AutoShuttersControl
attr ASC ASC_TempSensor Aussen
attr ASC ASC_shuttersDriveDelay 30
attr ASC ASC_rainSensor Regen:rain 5 40:120
"""

SHUTTER_1 = """defmod R1 ROLLO
attr R1 ASC 1
attr R1 ASC_Open_Pos 0
attr R1 ASC_Closed_Pos 100
attr R1 ASC_Shading_Pos 30:75
attr R1 ASC_Ventilate_Pos 70
attr R1 ASC_Sleep_Pos 80
attr R1 ASC_ComfortOpen_Pos 20
attr R1 ASC_Antifreeze_Pos 85
attr R1 ASC_PrivacyDown_Pos 60
attr R1 ASC_PrivacyUp_Pos 40
attr R1 ASC_RainProtection on
attr R1 ASC_WindProtection on
attr R1 ASC_WindParameters 60:15
attr R1 ASC_ExternalTrigger TV:state on:off 66:100 standby:50
attr R1 ASC_TempSensor Sued_Temp:temperature
attr R1 ASC_Time_Up_Early 06:30
attr R1 ASC_Time_Up_Late 08:00
attr R1 ASC_Time_Up_WE_Holiday 09:00
"""

SHUTTER_2 = """defmod R2 CUL_HM 123456
attr R2 ASC 2
attr R2 ASC_Closed_Pos 10
attr R2 ASC_Shading_Pos 30:Beschattung
attr R2 ASC_RainProtection on
attr R2 ASC_WindParameters -1
"""


def test_temp_sensor_is_outdoor() -> None:
    imp = fhem.convert(ASC_DEV + SHUTTER_1)
    assert imp.global_settings["outdoor_temperature_sensor"] == fhem.Ref("Aussen")
    r1 = imp.shutters["R1"]
    assert r1["outdoor_temperature_sensor"] == fhem.Ref("Sued_Temp")
    assert "indoor_temperature_sensor" not in r1


def test_asc_1_positions_are_turned_round() -> None:
    r1 = fhem.convert(ASC_DEV + SHUTTER_1).shutters["R1"]
    assert (r1["pos_open"], r1["pos_closed"]) == (100, 0)
    assert r1["pos_shading"] == 70  # slat position after the colon is left out
    assert r1["pos_ventilate"] == 30 and r1["pos_sleep"] == 20 and r1["pos_comfort"] == 80
    assert r1["pos_frost"] == 15
    assert (r1["pos_privacy"], r1["pos_privacy_up"]) == (40, 60)
    assert (r1["trigger_position"], r1["trigger_value2"], r1["trigger_position2"]) == (
        34,
        "standby",
        50,
    )
    # Rain position of the ASC device, in the scale of this shutter
    assert r1["pos_rain"] == 60
    # FHEM default for wind: the open position
    assert (r1["wind_threshold"], r1["wind_hysteresis"], r1["pos_wind"]) == (60, 15, 100)


def test_asc_2_positions_stay() -> None:
    r2 = fhem.convert(SHUTTER_2).shutters["R2"]
    assert r2["pos_closed"] == 10 and r2["pos_shading"] == 30
    # No rain position on the ASC device: FHEM drives to the closed position
    assert r2["pos_rain"] == 10
    # -1: no wind protection for this shutter
    assert r2["wind_protection"] is False and "pos_wind" not in r2


def test_weekend_time_is_the_earliest_opening() -> None:
    r1 = fhem.convert(SHUTTER_1).shutters["R1"]
    assert r1["time_up_early_free"] == time(9, 0)
    # The latest time comes from the workday; the later earliest time wins
    assert "time_up_late_free" not in r1


def test_asc_device_delay_and_rain() -> None:
    g = fhem.convert(ASC_DEV).global_settings
    assert g["delay_random"] == 30 and "drive_stagger" not in g
    # Without a hysteresis FHEM ends rain protection only at 0
    assert (g["rain_threshold"], g["rain_hysteresis"]) == (5, 5)
    assert (g["pos_rain"], g["rain_delay_end"]) == (40, 2)
    assert "rain_delay_start" not in g
