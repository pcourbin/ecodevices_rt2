"""Tests for GCE Ecodevices RT2 entity platforms."""

from unittest.mock import MagicMock

from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from custom_components.ecodevices_rt2.const import DOMAIN


async def test_platforms_loaded(hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict) -> None:
    """Test entities are created across all platforms."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert hass.states.get("sensor.counter_1_index").state == "1234"
    assert hass.states.get("sensor.counter_1_price").state == "12.34"
    assert hass.states.get("binary_sensor.digitalinput_1").state == "on"
    assert hass.states.get("switch.relay_1").state == "on"
    assert hass.states.get("light.relay_2").state == "on"
    assert hass.states.get("switch.virtual_output_1").state == "on"
    assert hass.states.get("switch.heater_z2").state == "on"
    assert hass.states.get("climate.heater_z1").state == "heat"
    assert hass.states.get("sensor.xthl_1_temperature").state == "20.4"
    assert hass.states.get("sensor.xthl_1_humidity").state == "55.0"
    assert hass.states.get("sensor.xthl_1_luminance").state == "320"
