"""Tests for GCE Ecodevices RT2 setup and unload."""

from unittest.mock import MagicMock

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from custom_components.ecodevices_rt2.const import DOMAIN


async def test_setup_and_unload_entry(hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict) -> None:
    """Test setting up and unloading a config entry."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_setup_entry_connection_error(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test setup retries when EcoDevices RT2 ping fails."""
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
