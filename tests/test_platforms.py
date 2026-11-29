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
        await entry.runtime_data.coordinator.async_refresh()
        await hass.async_block_till_done()
        state = hass.states.get("climate.heater_z1")
        assert state.state == HVACMode.OFF
        assert state.attributes[ATTR_PRESET_MODE] == PRESET_NONE

        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_SET_HVAC_MODE,
            {ATTR_ENTITY_ID: "climate.heater_z1", ATTR_HVAC_MODE: HVACMode.HEAT},
            blocking=True,
        )
        assert mock_x4fp.return_value.mode == 0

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

        # Simulate generic exception on mode set and get_mode
        type(mock_x4fp.return_value).mode = property(
            fget=lambda self: 0,
            fset=lambda self, val: (_ for _ in ()).throw(RuntimeError("boom")),
        )
        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_SET_PRESET_MODE,
            {ATTR_ENTITY_ID: "climate.heater_z1", ATTR_PRESET_MODE: PRESET_ECO},
            blocking=True,
        )
        assert hass.states.get("climate.heater_z1").state == "unavailable"

        mock_x4fp.return_value.get_mode.side_effect = RuntimeError("read boom")
        await entry.runtime_data.coordinator.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get("climate.heater_z1").state == "unavailable"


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


async def test_entity_error_branches_and_base_fallbacks(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict
) -> None:
    """Test error handling branches, allow_zero=False on remaining sensors, and base stubs."""
    from custom_components.ecodevices_rt2.binarysensors import BinarySensor_EcoDevicesRT2
    from custom_components.ecodevices_rt2.climates import Climate_X4FP
    from custom_components.ecodevices_rt2.lights import Light_EcoDevicesRT2
    from custom_components.ecodevices_rt2.sensors import Sensor_EcoDevicesRT2
    from custom_components.ecodevices_rt2.switches import Switch_EcoDevicesRT2

    # Prepare allow_zero=False sensors + state_class-only sensors without device_class
    devices = [
        {
            "name": "API Zero",
            "type": "api",
            "component": "sensor",
            "api_get": "G",
            "api_get_value": "V",
            "api_get_entry": "E",
            "allow_zero": False,
            "state_class": "measurement",
            "instant_icon": "mdi:gauge",
            "instant_unit_of_measurement": "pts",
        },
        {
            "name": "API Total",
            "type": "api",
            "component": "sensor",
            "api_get": "G",
            "api_get_value": "V",
            "api_get_entry": "E2",
            "state_class": "total_increasing",
            "index_icon": "mdi:counter",
        },
        {"name": "Counter Zero", "type": "counter", "id": 2, "allow_zero": False},
        {"name": "Eno Zero", "type": "enocean", "id": 2, "allow_zero": False},
        {"name": "Supplier Zero", "type": "supplierindex", "id": 2, "allow_zero": False},
        {"name": "Toroid Zero", "type": "toroid", "id": 2, "allow_zero": False},
        {"name": "XTHL Zero", "type": "xthl", "id": 2, "allow_zero": False},
        {"name": "Relay Err", "type": "relay", "id": 3},
        {"name": "Light Err", "type": "relay", "component": "light", "id": 4},
        {"name": "DI Err", "type": "digitalinput", "id": 2},
        {"name": "Heater Err", "type": "x4fp", "module": 1, "zone": 3},
    ]
    data = {**sample_entry_data, "devices": devices}

    with (
        patch("custom_components.ecodevices_rt2.sensors.sensor_counter.Counter") as m_counter,
        patch("custom_components.ecodevices_rt2.sensors.sensor_enocean.EnOceanSensor") as m_eno,
        patch("custom_components.ecodevices_rt2.sensors.sensor_supplierindex.SupplierIndex") as m_sup,
        patch("custom_components.ecodevices_rt2.sensors.sensor_toroid.Toroid") as m_tor,
        patch("custom_components.ecodevices_rt2.sensors.sensor_xthl.XTHL") as m_xthl,
        patch("custom_components.ecodevices_rt2.switches.switch_relay.Relay") as m_sw_relay,
        patch("custom_components.ecodevices_rt2.lights.light_relay.Relay") as m_lt_relay,
        patch("custom_components.ecodevices_rt2.binarysensors.binarysensor_digitalinput.DigitalInput") as m_di,
    ):
        mock_ecort2.get.side_effect = None
        mock_ecort2.get.return_value = 0
        m_counter.return_value.get_value.return_value = 0
        m_counter.return_value.get_price.return_value = 0
        m_eno.return_value.get_value.return_value = 0
        m_sup.return_value.get_value.return_value = 0
        m_sup.return_value.get_price.return_value = 0
        m_tor.return_value.get_value.return_value = 0
        m_tor.return_value.get_price.return_value = 0
        m_xthl.return_value.get_temperature.return_value = 0
        m_xthl.return_value.get_humidity.return_value = 0
        m_xthl.return_value.get_luminosity.return_value = 0

        m_sw_relay.return_value.get_status.side_effect = RuntimeError("sw read")
        m_sw_relay.return_value.on.return_value = False
        m_sw_relay.return_value.off.side_effect = RuntimeError("sw off")
        m_lt_relay.return_value.get_status.side_effect = RuntimeError("lt read")
        m_lt_relay.return_value.on.return_value = False
        m_lt_relay.return_value.off.side_effect = RuntimeError("lt off")
        m_di.return_value.get_status.side_effect = RuntimeError("di read")

        entry = MockConfigEntry(
            domain=DOMAIN,
            title="EcoRT2",
            data=data,
            unique_id=f"{DOMAIN}, EcoRT2",
        )
        entry.add_to_hass(hass)

        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        assert hass.states.get("sensor.api_zero").state == "unknown"
        assert hass.states.get("sensor.counter_zero_index").state == "unknown"
        assert hass.states.get("sensor.counter_zero_price").state == "unknown"
        assert hass.states.get("sensor.eno_zero").state == "unknown"
        assert hass.states.get("sensor.supplier_zero_index").state == "unknown"
        assert hass.states.get("sensor.supplier_zero_price").state == "unknown"
        assert hass.states.get("sensor.toroid_zero_index").state == "unknown"
        assert hass.states.get("sensor.toroid_zero_price").state == "unknown"
        assert hass.states.get("sensor.xthl_zero_temperature").state == "unknown"
        assert hass.states.get("sensor.xthl_zero_humidity").state == "unknown"
        assert hass.states.get("sensor.xthl_zero_luminance").state == "unknown"

        assert hass.states.get("switch.relay_err").state == "off"
        assert hass.states.get("light.light_err").state == "off"
        assert hass.states.get("binary_sensor.di_err").state == "off"

        # A subsequent coordinator refresh reflects _available=False set during failed read
        await entry.runtime_data.coordinator.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get("switch.relay_err").state == "unavailable"
        assert hass.states.get("light.light_err").state == "unavailable"
        assert hass.states.get("binary_sensor.di_err").state == "unavailable"

        # Exercise switch/light turn_on returning False and turn_off raising
        await hass.services.async_call(
            SWITCH_DOMAIN, SERVICE_TURN_ON, {ATTR_ENTITY_ID: "switch.relay_err"}, blocking=True
        )
        await hass.services.async_call(
            SWITCH_DOMAIN, SERVICE_TURN_OFF, {ATTR_ENTITY_ID: "switch.relay_err"}, blocking=True
        )
        await hass.services.async_call(
            LIGHT_DOMAIN, SERVICE_TURN_ON, {ATTR_ENTITY_ID: "light.light_err"}, blocking=True
        )
        await hass.services.async_call(
            LIGHT_DOMAIN, SERVICE_TURN_OFF, {ATTR_ENTITY_ID: "light.light_err"}, blocking=True
        )

        # Exercise turn_on raising and turn_off returning False as well
        m_sw_relay.return_value.on.side_effect = RuntimeError("sw on")
        m_sw_relay.return_value.off.side_effect = None
        m_sw_relay.return_value.off.return_value = False
        m_lt_relay.return_value.on.side_effect = RuntimeError("lt on")
        m_lt_relay.return_value.off.side_effect = None
        m_lt_relay.return_value.off.return_value = False

        await hass.services.async_call(
            SWITCH_DOMAIN, SERVICE_TURN_ON, {ATTR_ENTITY_ID: "switch.relay_err"}, blocking=True
        )
        await hass.services.async_call(
            SWITCH_DOMAIN, SERVICE_TURN_OFF, {ATTR_ENTITY_ID: "switch.relay_err"}, blocking=True
        )
        await hass.services.async_call(
            LIGHT_DOMAIN, SERVICE_TURN_ON, {ATTR_ENTITY_ID: "light.light_err"}, blocking=True
        )
        await hass.services.async_call(
            LIGHT_DOMAIN, SERVICE_TURN_OFF, {ATTR_ENTITY_ID: "light.light_err"}, blocking=True
        )

        # Exercise sensor native_value exception branch
        m_eno.return_value.get_value.side_effect = RuntimeError("sensor read")
        await entry.runtime_data.coordinator.async_refresh()
        await entry.runtime_data.coordinator.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get("sensor.eno_zero").state == "unavailable"

        # Exercise unsupported preset_mode guard on Climate_X4FP
        climate = Climate_X4FP(
            {"name": "Test", "type": "x4fp", "component": "climate"},
            mock_ecort2,
            entry.runtime_data.coordinator,
            1,
            1,
        )
        climate.hass = hass
        await climate.async_set_preset_mode("invalid_preset")

        # Exercise base entity stub methods directly
        base_cfg = {"name": "Base", "type": "api", "component": "sensor"}
        base_bs = BinarySensor_EcoDevicesRT2(base_cfg, mock_ecort2, entry.runtime_data.coordinator)
        base_lt = Light_EcoDevicesRT2(base_cfg, mock_ecort2, entry.runtime_data.coordinator)
        base_sw = Switch_EcoDevicesRT2(base_cfg, mock_ecort2, entry.runtime_data.coordinator)
        base_sn = Sensor_EcoDevicesRT2(hass, base_cfg, mock_ecort2, entry.runtime_data.coordinator)
        assert base_bs.get_status() is None
        assert base_lt.get_status() is None
        assert base_lt.set_on() is False
        assert base_lt.set_off() is False
        assert base_sw.get_status() is None
        assert base_sw.set_on() is False
        assert base_sw.set_off() is False
        assert base_sn.get_property() is None


async def test_real_pyecodevices_rt2_2_0_0_integration(hass: HomeAssistant, sample_entry_data: dict) -> None:
    """End-to-end test against the real pyecodevices-rt2==2.0.0 library (HTTP mocked)."""
    payloads = {
        "Index=All": {
            "product": "EcoDevices_RT",
            "status": "Success",
            "Index_C1": 1234,
            "Index_TI1": 999,
            "Index_TORE1": 3000,
        },
        "Price=all": {
            "product": "EcoDevices_RT",
            "status": "Success",
            "Price_C1": 12.34,
            "Price_TORE1": 90.0,
        },
        "Price=E": {
            "product": "EcoDevices_RT",
            "status": "Success",
            "Price_TI1": 150.0,
        },
        "Get=D": {"product": "EcoDevices_RT", "status": "Success", "D1": 1},
        "Get=R": {"product": "EcoDevices_RT", "status": "Success", "R1": 1, "R2": 0},
        "Get=VO": {"product": "EcoDevices_RT", "status": "Success", "VO1": 1, "VO2": 0},
        "Get=FP": {
            "product": "EcoDevices_RT",
            "status": "Success",
            "FP1 Zone 1": "Eco",
            "FP1 Zone 2": "Confort",
        },
        "Get=XENO": {
            "product": "EcoDevices_RT",
            "status": "Success",
            "ENO ANALOG1": 21.5,
            "ENO ACTIONNEUR1": 1,
            "ENO ACTIONNEUR2": 0,
        },
        "Get=XTHL": {
            "product": "EcoDevices_RT",
            "status": "Success",
            "THL1-TEMP": 20.4,
            "THL1-HUM": 55.0,
            "THL1-LUM": 320,
        },
        "Get=S": {"product": "EcoDevices_RT", "status": "Success", "INSTANT_POSTE1": 450, "P1_SSP2": 0},
        "Index=S": {"product": "EcoDevices_RT", "status": "Success", "INDEX_POSTE1": 100.5, "P1_SSP2": 0},
        "DIndex=S": {"product": "EcoDevices_RT", "status": "Success", "DAY_INDEX_POSTE1": 5.2, "P1_SSP2": 0},
        "Price=S": {"product": "EcoDevices_RT", "status": "Success", "PRICE_POSTE1": 20.1, "P1_SSP2": 0},
        "DPrice=S": {"product": "EcoDevices_RT", "status": "Success", "DAY_PRICE_POSTE1": 1.05, "P1_SSP2": 0},
    }

    def fake_session_get(self, url: str, params: str = "", timeout: int = 10):
        resp = MagicMock()
        resp.raise_for_status.return_value = None
        resp.request.url = f"{url}&{params}"
        resp.json.return_value = payloads.get(params, {"product": "EcoDevices_RT", "status": "Success"})
        return resp

    with patch("requests.Session.get", new=fake_session_get):
        entry = MockConfigEntry(
            domain=DOMAIN,
            title="EcoRT2",
            data=sample_entry_data,
            unique_id=f"{DOMAIN}, EcoRT2",
        )
        entry.add_to_hass(hass)

        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

        assert hass.states.get("sensor.api_sensor").state == "999"
        assert hass.states.get("sensor.counter_1_index").state == "1234"
        assert hass.states.get("binary_sensor.digitalinput_1").state == "on"
        assert hass.states.get("switch.relay_1").state == "on"
        assert hass.states.get("light.relay_2").state == "off"
        assert hass.states.get("climate.heater_z1").attributes[ATTR_PRESET_MODE] == PRESET_ECO
        assert hass.states.get("switch.heater_z2").state == "on"
        assert hass.states.get("sensor.xthl_1_temperature").state == "20.4"

        await hass.services.async_call(
            SWITCH_DOMAIN,
            SERVICE_TURN_OFF,
            {ATTR_ENTITY_ID: "switch.relay_1"},
            blocking=True,
        )
        await hass.services.async_call(
            CLIMATE_DOMAIN,
            SERVICE_SET_PRESET_MODE,
            {ATTR_ENTITY_ID: "climate.heater_z1", ATTR_PRESET_MODE: PRESET_NONE},
            blocking=True,
        )

        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
