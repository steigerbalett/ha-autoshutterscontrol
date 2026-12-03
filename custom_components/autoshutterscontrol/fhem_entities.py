"""Entities of Home Assistant as candidates for the FHEM import."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .engine.fhem import Candidate


def fhem_candidates(hass: HomeAssistant) -> dict[str, Candidate]:
    """Every entity with its name, device class, category and device name."""
    entities = er.async_get(hass)
    devices = dr.async_get(hass)
    result: dict[str, Candidate] = {}
    for state in hass.states.async_all():
        entry = entities.async_get(state.entity_id)
        device = devices.async_get(entry.device_id) if entry and entry.device_id else None
        result[state.entity_id] = Candidate(
            name=str(state.attributes.get("friendly_name", state.entity_id)),
            device_class=state.attributes.get("device_class")
            or (entry and (entry.device_class or entry.original_device_class))
            or None,
            category=str(entry.entity_category) if entry and entry.entity_category else None,
            device=(device.name_by_user or device.name) if device else None,
        )
    return result
