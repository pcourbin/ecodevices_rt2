"""Tests for GCE Ecodevices RT2 setup and unload."""

from unittest.mock import MagicMock

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component
from pyecodevices_rt2.exceptions import EcoDevicesRT2ConnectError
from pytest_homeassistant.common import MockConfigEntry
from requests.exceptions import Timeout

from custom_components.ecodevices_rt2 import build_device_list
from custom_components.ecodevices_rt2.const import DOMAIN


async def test_async_setup_yaml_import(hass: HomeAssistant, mock_ecort2: MagicMock) -> None:
    """Test YAML setup imports gateway config entry."""
    config = {
        DOMAIN: [
            {
                "name": "EcoRT2",
                "host": "192.168.0.20",
                "api_key": "secret_key",
                "scan_interval": 10,
                "devices": [],
            }
        ]
    }
    assert await async_setup_component(hass, DOMAIN, config)
    await hass.async_block_till_done()

    entries = hass.config_entries.async_entries(DOMAIN)
    assert len(entries) == 1
    assert entries[0].state is ConfigEntryState.LOADED


async def test_setup_and_unload_multiple_entries(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test unloading one gateway keeps other gateways intact."""
    entry1 = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry2_data = {**sample_entry_data, "name": "EcoRT2_2", "host": "192.168.0.21", "devices": []}
    entry2 = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2_2",
        data=entry2_data,
        unique_id=f"{DOMAIN}, EcoRT2_2",
    )
    entry1.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry1.entry_id)
    await hass.async_block_till_done()

    entry2.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry2.entry_id)
    await hass.async_block_till_done()

    assert entry1.state is ConfigEntryState.LOADED
    assert entry2.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(entry1.entry_id)
    await hass.async_block_till_done()

    assert entry1.state is ConfigEntryState.NOT_LOADED
    assert entry1.entry_id not in hass.data[DOMAIN]
    assert entry2.entry_id in hass.data[DOMAIN]


async def test_setup_entry_connection_error(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test setup retries when EcoDevices RT2 ping fails or raises."""
    mock_ecort2.ping.return_value = False

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert not await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_entry_first_refresh_failure(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test setup retries when initial coordinator refresh fails."""
    mock_ecort2.get_all_cached.side_effect = Timeout("timed out")

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert not await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_entry_without_devices_key(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test setup and unload succeed when devices key is missing."""
    data = dict(sample_entry_data)
    data.pop("devices")
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_coordinator_update_failed_marks_entities_unavailable(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test coordinator failure marks entities unavailable."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("switch.relay_1").state == "on"

    mock_ecort2.get_all_cached.side_effect = EcoDevicesRT2ConnectError("auth error")
    coordinator = hass.data[DOMAIN][entry.entry_id]["coordinator"]
    await coordinator.async_refresh()
    await hass.async_block_till_done()

    assert hass.states.get("switch.relay_1").state == "unavailable"
    assert hass.states.get("light.relay_2").state == "unavailable"
    assert hass.states.get("climate.heater_z1").state == "unavailable"


def test_build_device_list_skips_invalid_configs() -> None:
    """Test build_device_list filters invalid types, components, and missing params."""
    devices = build_device_list(
        [
            {"name": "Bad type", "type": "unknown"},
            {"name": "Bad component", "type": "counter", "component": "switch", "id": 1},
            {"name": "Missing id", "type": "counter"},
            {"name": "Valid", "type": "counter", "id": 1},
        ]
    )
    assert len(devices) == 1
    assert devices[0]["name"] == "Valid"
