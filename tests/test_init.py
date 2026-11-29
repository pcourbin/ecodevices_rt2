"""Tests for GCE Ecodevices RT2 setup and unload."""

from unittest.mock import MagicMock
from unittest.mock import patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.setup import async_setup_component
from pyecodevices_rt2.exceptions import EcoDevicesRT2ConnectError
from pytest_homeassistant.common import MockConfigEntry
from requests.exceptions import Timeout

from custom_components.ecodevices_rt2 import build_device_list
from custom_components.ecodevices_rt2.const import CONTROLLER
from custom_components.ecodevices_rt2.const import DOMAIN
from custom_components.ecodevices_rt2.const import PARENT_DEVICE_ID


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


async def test_multiple_gateways_yaml_with_devices_and_isolated_caches(
    hass: HomeAssistant,
) -> None:
    """Test configuring two EcoDevices RT2 gateways with isolated caches and parent devices."""
    shared_default_cache = {"Get=R": {}}

    def make_client(host: str, port: int = 80, apikey: str = "", cached_ms: int = 0) -> MagicMock:
        client = MagicMock()
        client.host = host
        client._port = port
        client._cached = shared_default_cache
        client._cached_ms = cached_ms
        client.ping.return_value = True
        client.get_all_cached.return_value = {}
        client.get.return_value = 42
        return client

    config = {
        DOMAIN: [
            {
                "name": "EcoRT2 House",
                "host": "192.168.0.20",
                "api_key": "key_house",
                "devices": [
                    {
                        "name": "House API Sensor",
                        "type": "api",
                        "component": "sensor",
                        "api_get": "HouseCmd",
                        "api_get_value": "1",
                        "api_get_entry": "VAL",
                    },
                    {"name": "House Relay 1", "type": "relay", "id": 1},
                ],
            },
            {
                "name": "EcoRT2 Garage",
                "host": "192.168.0.21",
                "api_key": "key_garage",
                "devices": [
                    {"name": "Garage Relay 1", "type": "relay", "id": 1},
                    {"name": "Garage Counter 1", "type": "counter", "id": 1},
                ],
            },
        ]
    }

    with (
        patch("custom_components.ecodevices_rt2.EcoDevicesRT2", side_effect=make_client),
        patch("custom_components.ecodevices_rt2.switches.switch_relay.Relay") as mock_relay,
        patch("custom_components.ecodevices_rt2.sensors.sensor_counter.Counter") as mock_counter,
    ):
        mock_relay.return_value.get_status.return_value = True
        mock_counter.return_value.get_value.return_value = 789
        mock_counter.return_value.get_price.return_value = 9.99

        assert await async_setup_component(hass, DOMAIN, config)
        await hass.async_block_till_done()

        entries = {e.title: e for e in hass.config_entries.async_entries(DOMAIN)}
        assert set(entries.keys()) == {"EcoRT2 House", "EcoRT2 Garage"}
        assert all(e.state is ConfigEntryState.LOADED for e in entries.values())

        house_data = hass.data[DOMAIN][entries["EcoRT2 House"].entry_id]
        garage_data = hass.data[DOMAIN][entries["EcoRT2 Garage"].entry_id]

        # Caches are isolated per gateway instance (HouseCmd=1 must not leak to Garage)
        assert house_data[CONTROLLER]._cached is not garage_data[CONTROLLER]._cached
        assert "HouseCmd=1" in house_data[CONTROLLER]._cached
        assert "HouseCmd=1" not in garage_data[CONTROLLER]._cached

        # Entities from both gateways are loaded
        assert hass.states.get("sensor.house_api_sensor").state == "42"
        assert hass.states.get("switch.house_relay_1").state == "on"
        assert hass.states.get("switch.garage_relay_1").state == "on"
        assert hass.states.get("sensor.garage_counter_1_index").state == "789"
        assert hass.states.get("sensor.garage_counter_1_price").state == "9.99"

        # Child devices link to their respective gateway parent device
        dev_reg = dr.async_get(hass)
        house_devices = dr.async_entries_for_config_entry(dev_reg, entries["EcoRT2 House"].entry_id)
        garage_devices = dr.async_entries_for_config_entry(dev_reg, entries["EcoRT2 Garage"].entry_id)
        assert house_data[PARENT_DEVICE_ID] != garage_data[PARENT_DEVICE_ID]
        assert any(d.via_device_id == house_data[PARENT_DEVICE_ID] for d in house_devices)
        assert any(d.via_device_id == garage_data[PARENT_DEVICE_ID] for d in garage_devices)

        # Unloading House gateway leaves Garage gateway loaded and functional
        assert await hass.config_entries.async_unload(entries["EcoRT2 House"].entry_id)
        await hass.async_block_till_done()
        assert entries["EcoRT2 House"].state is ConfigEntryState.NOT_LOADED
        assert entries["EcoRT2 Garage"].state is ConfigEntryState.LOADED
        assert hass.states.get("switch.garage_relay_1").state == "on"
