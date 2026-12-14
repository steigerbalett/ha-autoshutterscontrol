"""Entities of Home Assistant as candidates for the FHEM import."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .engine.fhem import Candidate, suggest_all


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


async def async_suggest(
    hass: HomeAssistant,
    requests: Iterable[tuple[str, Iterable[str]]],
    candidates: Mapping[str, str | Candidate] | None = None,
) -> dict[str, str | None]:
    """Suggested entity per FHEM device, matched in the executor.

    The candidates are collected on the event loop (states and registries), the
    similarity matching runs in a worker thread so it cannot block Home Assistant.
    """
    if candidates is None:
        candidates = fhem_candidates(hass)
    jobs = [(device, tuple(keys)) for device, keys in requests]
    if not jobs:
        return {}
    return await hass.async_add_executor_job(suggest_all, jobs, candidates)
