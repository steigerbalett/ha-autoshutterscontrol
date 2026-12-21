"""Fixtures."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import ExitStack
from unittest.mock import AsyncMock, patch

from bleak_retry_connector import bleak_manager
import habluetooth.util
import pytest

# Bluetooth adapter like the fixture of pytest-homeassistant-custom-component
BLUETOOTH_ADAPTERS = {
    "hci0": {
        "address": "00:00:00:00:00:01",
        "hw_version": "usb:v1D6Bp0246d053F",
        "passive_scan": False,
        "sw_version": "homeassistant",
        "manufacturer": "ACME",
        "product": "Bluetooth Adapter 5.0",
        "product_id": "aa01",
        "vendor_id": "cc01",
    },
}


@pytest.fixture(autouse=True, scope="session")
def mock_bluetooth_adapters() -> Iterator[None]:
    """Mock the Bluetooth adapters, replaces the fixture of pytest-homeassistant-custom-component.

    That fixture patches habluetooth.util.recover_adapter, which habluetooth 10 replaced by
    recover_adapter_with_result, so every test failed at setup. This one patches the function
    the installed habluetooth has, so it works with old and new versions.
    """
    bleak_manager.get_global_bluez_manager_with_timeout._has_dbus_socket = False
    recover = (
        "recover_adapter_with_result"
        if hasattr(habluetooth.util, "recover_adapter_with_result")
        else "recover_adapter"
    )
    with ExitStack() as stack:
        # the Bluetooth management API is unavailable, as on CI and most dev machines
        stack.enter_context(
            patch(
                "habluetooth.channels.bluez.MGMTBluetoothCtl.setup",
                AsyncMock(side_effect=OSError),
            )
        )
        stack.enter_context(patch(f"habluetooth.util.{recover}"))
        stack.enter_context(patch("bluetooth_auto_recovery.recover_adapter"))
        stack.enter_context(
            patch("bluetooth_adapters.systems.platform.system", return_value="Linux")
        )
        stack.enter_context(patch("bluetooth_adapters.systems.linux.LinuxAdapters.refresh"))
        stack.enter_context(
            patch(
                "bluetooth_adapters.systems.linux.LinuxAdapters.adapters",
                BLUETOOTH_ADAPTERS,
            )
        )
        yield


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components in every test."""
    return


@pytest.fixture(autouse=True)
def no_startup_grace(request, monkeypatch):
    """Detect manual drives right away (except in the grace test)."""
    if "grace" not in request.node.name:
        monkeypatch.setattr(
            "custom_components.autoshutterscontrol.runtime.controller.STARTUP_GRACE", 0
        )


@pytest.fixture(autouse=True)
def no_drive_check(request, monkeypatch):
    """The fake covers never move: check drives only in the tests about it."""
    if "drive_check" not in request.node.name:
        monkeypatch.setattr(
            "custom_components.autoshutterscontrol.runtime.CoverController._start_drive_check",
            lambda *args, **kwargs: None,
        )


@pytest.fixture(autouse=True)
async def cover_component(hass):
    """Set up the cover integration first (the group covers need it), so that the
    mocked cover services of a test are not replaced when the entry loads."""
    from homeassistant.setup import async_setup_component

    assert await async_setup_component(hass, "cover", {})


@pytest.fixture(autouse=True)
def all_entities_enabled(request):
    """The diagnosis entities are off by default; the tests read them (except the test
    about the default)."""
    if "debug_default" in request.node.name:
        yield
        return
    from unittest.mock import PropertyMock, patch

    from homeassistant.helpers.entity import Entity

    with patch.object(
        Entity, "entity_registry_enabled_default", new_callable=PropertyMock, return_value=True
    ):
        yield


@pytest.fixture(autouse=True)
def expert_view(request, monkeypatch):
    """The older flow tests walk every page: the expert view unless a test sets "easy"."""
    if "easy" not in request.node.name:
        monkeypatch.setattr(
            "custom_components.autoshutterscontrol.config_flow.view_easy",
            lambda settings: (settings or {}).get("view_mode") == "easy",
        )
