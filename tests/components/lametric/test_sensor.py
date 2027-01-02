"""Tests for the LaMetric sensor platform."""

import copy
from unittest.mock import MagicMock

import pytest
from pytest_homeassistant.common import (
    MockConfigEntry,
    async_fire_time_changed,
    snapshot_platform,
)
from syrupy.assertion import SnapshotAssertion

from homeassistant.components.lametric.const import DOMAIN, SCAN_INTERVAL
from homeassistant.const import STATE_UNKNOWN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

pytestmark = pytest.mark.usefixtures(
    "entity_registry_enabled_by_default", "init_integration"
)


@pytest.mark.parametrize("init_integration", [Platform.SENSOR], indirect=True)
async def test_wifi_signal(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
    snapshot: SnapshotAssertion,
) -> None:
    """Test the LaMetric Wi-Fi sensor."""
    await snapshot_platform(hass, entity_registry, snapshot, mock_config_entry.entry_id)

    entry = entity_registry.async_get("sensor.frenck_s_lametric_wi_fi_signal")
    assert entry
    assert entry.device_id

    device = device_registry.async_get(entry.device_id)
    assert device
    assert device.configuration_url == "https://127.0.0.1/"
    assert device.connections == {
        (dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:ff"),
        (dr.CONNECTION_BLUETOOTH, "aa:bb:cc:dd:ee:ee"),
    }
    assert device.entry_type is None
    assert device.hw_version is None
    assert device.identifiers == {(DOMAIN, "SA110405124500W00BS9")}
    assert device.manufacturer == "LaMetric Inc."
    assert device.name == "Frenck's LaMetric"
    assert device.serial_number == "SA110405124500W00BS9"
    assert device.sw_version == "2.2.2"


async def test_current_app_visibility_not_reported(
    hass: HomeAssistant,
    mock_lametric: MagicMock,
) -> None:
    """Test the current app is unknown when the device leaves out visibility."""
    state = hass.states.get("sensor.frenck_s_lametric_current_app")
    assert state
    assert state.state == "Clock"

    # Firmware older than 2.3.0 does not report which widget is visible.
    apps = copy.deepcopy(mock_lametric.apps.return_value)
    for app in apps.values():
        for widget in app.widgets.values():
            widget.visible = None
    mock_lametric.apps.return_value = apps
    async_fire_time_changed(hass, dt_util.utcnow() + SCAN_INTERVAL)
    await hass.async_block_till_done()

    state = hass.states.get("sensor.frenck_s_lametric_current_app")
    assert state
    assert state.state == STATE_UNKNOWN
