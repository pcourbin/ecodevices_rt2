"""Tests for GCE Ecodevices RT2 entity platforms."""

from unittest.mock import MagicMock
from unittest.mock import patch

from homeassistant.components.climate import ATTR_HVAC_MODE
from homeassistant.components.climate import ATTR_PRESET_MODE
from homeassistant.components.climate import DOMAIN as CLIMATE_DOMAIN
from homeassistant.components.climate import PRESET_ECO
from homeassistant.components.climate import PRESET_NONE
from homeassistant.components.climate import SERVICE_SET_HVAC_MODE
from homeassistant.components.climate import SERVICE_SET_PRESET_MODE
from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.components.climate import HVACMode
from homeassistant.components.light import DOMAIN as LIGHT_DOMAIN
from homeassistant.components.sensor import SensorStateClass
from homeassistant.components.switch import DOMAIN as SWITCH_DOMAIN
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.const import ATTR_UNIT_OF_MEASUREMENT
from homeassistant.const import SERVICE_TURN_OFF
from homeassistant.const import SERVICE_TURN_ON
from homeassistant.const import UnitOfEnergy
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from pyecodevices_rt2.exceptions import EcoDevicesRT2RequestError
from pytest_homeassistant.common import MockConfigEntry

from custom_components.ecodevices_rt2.const import DOMAIN


async def test_all_platforms_and_no_deprecations(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict, caplog
) -> None:
    """Test all entity platforms load cleanly without HA deprecation/frame warnings."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    # Sensors
    assert hass.states.get("sensor.api_sensor").state == "1"
    counter_index = hass.states.get("sensor.counter_1_index")
    assert counter_index.state == "1234"
    assert counter_index.attributes[ATTR_UNIT_OF_MEASUREMENT] == UnitOfEnergy.WATT_HOUR
    assert counter_index.attributes["state_class"] == SensorStateClass.TOTAL_INCREASING

    counter_price = hass.states.get("sensor.counter_1_price")
    assert counter_price.state == "12.34"
    assert counter_price.attributes["state_class"] == SensorStateClass.TOTAL

    assert hass.states.get("sensor.bedroom_temperature").state == "21.5"
    assert hass.states.get("sensor.post_1_index").state == "100.5"
    assert hass.states.get("sensor.post_1_index").attributes[ATTR_UNIT_OF_MEASUREMENT] == UnitOfEnergy.KILO_WATT_HOUR
    assert hass.states.get("sensor.post_1_price").attributes["state_class"] == SensorStateClass.TOTAL
    assert hass.states.get("sensor.post_1_instant").state == "450"
    assert hass.states.get("sensor.supplier_index_1_index").state == "5000"
    assert hass.states.get("sensor.supplier_index_1_price").attributes["state_class"] == SensorStateClass.TOTAL
    assert hass.states.get("sensor.toroid_1_index").state == "3000"
    assert hass.states.get("sensor.toroid_1_price").attributes["state_class"] == SensorStateClass.TOTAL

    temp = hass.states.get("sensor.xthl_1_temperature")
    assert temp.state == "20.4"
    assert temp.attributes[ATTR_UNIT_OF_MEASUREMENT] == UnitOfTemperature.CELSIUS
    assert hass.states.get("sensor.xthl_1_humidity").state == "55.0"
    assert hass.states.get("sensor.xthl_1_luminance").state == "320"

    # Binary sensor, switches, lights, climate
    assert hass.states.get("binary_sensor.digitalinput_1").state == "on"
    assert hass.states.get("switch.api_switch").state == "on"
    assert hass.states.get("switch.enocean_switch_1").state == "on"
    assert hass.states.get("switch.relay_1").state == "on"
    assert hass.states.get("switch.virtual_output_1").state == "on"
    assert hass.states.get("switch.heater_z2").state == "on"
    assert hass.states.get("light.api_light").state == "on"
    assert hass.states.get("light.enocean_light_2").state == "on"
    assert hass.states.get("light.relay_2").state == "on"
    assert hass.states.get("light.virtual_output_2").state == "on"

    climate = hass.states.get("climate.heater_z1")
    assert climate.state == HVACMode.HEAT
    assert climate.attributes["temperature_unit"] == UnitOfTemperature.CELSIUS
    expected_features = ClimateEntityFeature.PRESET_MODE | ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF
    assert climate.attributes["supported_features"] == expected_features

    # Ensure no deprecation or frame warnings emitted by our integration
    integration_warnings = [
        r.message
        for r in caplog.records
        if r.levelname == "WARNING"
        and "We found a custom integration" not in r.message
        and ("deprecated" in r.message.lower() or "ecodevices_rt2" in r.message.lower())
    ]
    assert integration_warnings == []


async def test_switch_and_light_services(hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict) -> None:
    """Test switch and light turn_on / turn_off services."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="EcoRT2",
        data=sample_entry_data,
        unique_id=f"{DOMAIN}, EcoRT2",
    )
    entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    for entity_id in (
        "switch.api_switch",
        "switch.enocean_switch_1",
        "switch.relay_1",
        "switch.virtual_output_1",
        "switch.heater_z2",
    ):
        await hass.services.async_call(SWITCH_DOMAIN, SERVICE_TURN_ON, {ATTR_ENTITY_ID: entity_id}, blocking=True)
        await hass.services.async_call(SWITCH_DOMAIN, SERVICE_TURN_OFF, {ATTR_ENTITY_ID: entity_id}, blocking=True)

    for entity_id in (
        "light.api_light",
        "light.enocean_light_2",
        "light.relay_2",
        "light.virtual_output_2",
    ):
        await hass.services.async_call(LIGHT_DOMAIN, SERVICE_TURN_ON, {ATTR_ENTITY_ID: entity_id}, blocking=True)
        await hass.services.async_call(LIGHT_DOMAIN, SERVICE_TURN_OFF, {ATTR_ENTITY_ID: entity_id}, blocking=True)

    # Verify API switch/light set_on/set_off bypassed negative cache (cached_ms=0)
    status_calls = [call for call in mock_ecort2.get.call_args_list if call.kwargs.get("cached_ms") == 0]
    assert len(status_calls) == 4


async def test_climate_services_and_errors(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test climate preset/hvac/turn_on/turn_off services and error handling."""
    with patch("custom_components.ecodevices_rt2.climates.climate_x4fp.X4FP") as mock_x4fp:
        mock_x4fp.return_value.get_mode.return_value = 0

        entry = MockConfigEntry(
            domain=DOMAIN,
            title="EcoRT2",
            data=sample_entry_data,
            unique_id=f"{DOMAIN}, EcoRT2",
        )
        entry.add_to_hass(hass)

        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_SET_PRESET_MODE,
            {ATTR_ENTITY_ID: "climate.heater_z1", ATTR_PRESET_MODE: PRESET_ECO},
            blocking=True,
        )
        assert mock_x4fp.return_value.mode == 1

        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_SET_HVAC_MODE,
            {ATTR_ENTITY_ID: "climate.heater_z1", ATTR_HVAC_MODE: HVACMode.OFF},
            blocking=True,
        )
        assert mock_x4fp.return_value.mode == 3

        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_TURN_ON,
            {ATTR_ENTITY_ID: "climate.heater_z1"},
            blocking=True,
        )
        assert mock_x4fp.return_value.mode == 0

        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_TURN_OFF,
            {ATTR_ENTITY_ID: "climate.heater_z1"},
            blocking=True,
        )
        assert mock_x4fp.return_value.mode == 3

        mock_x4fp.return_value.get_mode.return_value = 3
        await hass.data[DOMAIN][entry.entry_id]["coordinator"].async_refresh()
        await hass.async_block_till_done()
        state = hass.states.get("climate.heater_z1")
        assert state.state == HVACMode.OFF
        assert state.attributes[ATTR_PRESET_MODE] == PRESET_NONE

        # Simulate EcoDevicesRT2RequestError on mode set (logs using self.name without AttributeError)
        type(mock_x4fp.return_value).mode = property(
            fget=lambda self: 0,
            fset=lambda self, val: (_ for _ in ()).throw(EcoDevicesRT2RequestError("fail")),
        )
        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_SET_PRESET_MODE,
            {ATTR_ENTITY_ID: "climate.heater_z1", ATTR_PRESET_MODE: PRESET_ECO},
            blocking=True,
        )


async def test_allow_zero_false_returns_unknown(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test allow_zero=False returns unknown state when sensor value is 0."""
    with patch("custom_components.ecodevices_rt2.sensors.sensor_post.Post") as mock_post:
        mock_post.return_value.get_index.return_value = 0
        mock_post.return_value.get_price.return_value = 0
        mock_post.return_value.get_index_day.return_value = 0
        mock_post.return_value.get_price_day.return_value = 0
        mock_post.return_value.get_instant.return_value = 0

        entry = MockConfigEntry(
            domain=DOMAIN,
            title="EcoRT2",
            data=sample_entry_data,
            unique_id=f"{DOMAIN}, EcoRT2",
        )
        entry.add_to_hass(hass)

        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        assert hass.states.get("sensor.subpost_2_index").state == "unknown"
        assert hass.states.get("sensor.subpost_2_instant").state == "unknown"
