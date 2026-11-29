"""Fixtures for GCE Ecodevices RT2 tests."""

from collections.abc import Generator
from unittest.mock import MagicMock
from unittest.mock import patch

import pytest

from custom_components.ecodevices_rt2.const import DOMAIN


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Enable custom integrations in Home Assistant test fixture."""


@pytest.fixture
def mock_ecort2() -> Generator[MagicMock]:
    """Mock EcoDevicesRT2 client and device controllers."""
    client = MagicMock()
    client.host = "192.168.0.20"
    client._port = 80
    client._cached = {}
    client._cached_ms = -1
    client.ping.return_value = True
    client.get_all_cached.return_value = {}

    def fake_get(
        command: str,
        command_value: str | None = None,
        command_entry: str | None = None,
        cached_ms: int | None = None,
    ):
        if command_entry == "status":
            return "Success"
        return 1

    client.get.side_effect = fake_get

    with (
        patch("custom_components.ecodevices_rt2.EcoDevicesRT2", return_value=client),
        patch("custom_components.ecodevices_rt2.binarysensors.binarysensor_digitalinput.DigitalInput") as mock_di,
        patch("custom_components.ecodevices_rt2.climates.climate_x4fp.X4FP") as mock_x4fp_climate,
        patch("custom_components.ecodevices_rt2.switches.switch_x4fp.X4FP") as mock_x4fp_switch,
        patch("custom_components.ecodevices_rt2.lights.light_relay.Relay") as mock_light_relay,
        patch("custom_components.ecodevices_rt2.switches.switch_relay.Relay") as mock_switch_relay,
        patch("custom_components.ecodevices_rt2.lights.light_virtualoutput.VirtualOutput") as mock_light_vo,
        patch("custom_components.ecodevices_rt2.switches.switch_virtualoutput.VirtualOutput") as mock_switch_vo,
        patch("custom_components.ecodevices_rt2.lights.light_enocean.EnOceanSwitch") as mock_light_eno,
        patch("custom_components.ecodevices_rt2.switches.switch_enocean.EnOceanSwitch") as mock_switch_eno,
        patch("custom_components.ecodevices_rt2.sensors.sensor_enocean.EnOceanSensor") as mock_sensor_eno,
        patch("custom_components.ecodevices_rt2.sensors.sensor_counter.Counter") as mock_counter,
        patch("custom_components.ecodevices_rt2.sensors.sensor_post.Post") as mock_post,
        patch("custom_components.ecodevices_rt2.sensors.sensor_supplierindex.SupplierIndex") as mock_supplier,
        patch("custom_components.ecodevices_rt2.sensors.sensor_toroid.Toroid") as mock_toroid,
        patch("custom_components.ecodevices_rt2.sensors.sensor_xthl.XTHL") as mock_xthl,
    ):
        mock_di.return_value.get_status.return_value = True

        for mock_x4fp in (mock_x4fp_climate, mock_x4fp_switch):
            mock_x4fp.return_value.get_mode.return_value = 0

        for mock_actuator in (
            mock_light_relay,
            mock_switch_relay,
            mock_light_vo,
            mock_switch_vo,
            mock_light_eno,
            mock_switch_eno,
        ):
            mock_actuator.return_value.get_status.return_value = True
            mock_actuator.return_value.on.return_value = True
            mock_actuator.return_value.off.return_value = True

        mock_sensor_eno.return_value.get_value.return_value = 21.5

        mock_counter.return_value.get_value.return_value = 1234
        mock_counter.return_value.get_price.return_value = 12.34

        mock_post.return_value.get_index.return_value = 100.5
        mock_post.return_value.get_price.return_value = 20.1
        mock_post.return_value.get_index_day.return_value = 5.2
        mock_post.return_value.get_price_day.return_value = 1.05
        mock_post.return_value.get_instant.return_value = 450

        mock_supplier.return_value.get_value.return_value = 5000
        mock_supplier.return_value.get_price.return_value = 150.0

        mock_toroid.return_value.get_value.return_value = 3000
        mock_toroid.return_value.get_price.return_value = 90.0

        mock_xthl.return_value.get_temperature.return_value = 20.4
        mock_xthl.return_value.get_humidity.return_value = 55.0
        mock_xthl.return_value.get_luminosity.return_value = 320

        yield client


SAMPLE_GATEWAY_CONFIG = {
    "name": "EcoRT2",
    "host": "192.168.0.20",
    "port": 80,
    "api_key": "secret_key",
    "scan_interval": 15,
    "update_after_switch": 0.1,
    "devices": [
        {
            "name": "API Sensor",
            "type": "api",
            "component": "sensor",
            "api_get": "Index",
            "api_get_value": "All",
            "api_get_entry": "Index_TI1",
            "device_class": "energy",
            "unit_of_measurement": "Wh",
            "state_class": "total_increasing",
        },
        {
            "name": "API Switch",
            "type": "api",
            "component": "switch",
            "api_get": "Get",
            "api_get_value": "XENO",
            "api_get_entry": "ENO ACTIONNEUR1",
            "api_on_get": "SetEnoPC",
            "api_on_get_value": "1",
            "api_off_get": "ClearEnoPC",
            "api_off_get_value": "1",
        },
        {
            "name": "API Light",
            "type": "api",
            "component": "light",
            "api_get": "Get",
            "api_get_value": "XENO",
            "api_get_entry": "ENO ACTIONNEUR2",
            "api_on_get": "SetEnoPC",
            "api_on_get_value": "2",
            "api_off_get": "ClearEnoPC",
            "api_off_get_value": "2",
        },
        {
            "name": "Counter 1",
            "type": "counter",
            "id": 1,
            "price_unit_of_measurement": "EUR",
            "price_icon": "mdi:currency-eur",
        },
        {"name": "DigitalInput 1", "type": "digitalinput", "id": 1},
        {
            "name": "Bedroom temperature",
            "type": "enocean",
            "id": 1,
            "device_class": "temperature",
            "state_class": "measurement",
        },
        {"name": "EnOcean Switch 1", "type": "enocean", "component": "switch", "id": 1},
        {"name": "EnOcean Light 2", "type": "enocean", "component": "light", "id": 2},
        {"name": "Post 1", "type": "post", "id": 1},
        {"name": "Subpost 2", "type": "post", "id": 1, "subpost": 2, "allow_zero": False},
        {"name": "Supplier Index 1", "type": "supplierindex", "id": 1},
        {"name": "Toroid 1", "type": "toroid", "id": 1},
        {"name": "Relay 1", "type": "relay", "id": 1},
        {"name": "Relay 2", "type": "relay", "component": "light", "id": 2},
        {"name": "Virtual Output 1", "type": "virtualoutput", "id": 1},
        {
            "name": "Virtual Output 2",
            "type": "virtualoutput",
            "component": "light",
            "id": 2,
        },
        {"name": "Heater Z1", "type": "x4fp", "module": 1, "zone": 1},
        {
            "name": "Heater Z2",
            "type": "x4fp",
            "component": "switch",
            "module": 1,
            "zone": 2,
        },
        {"name": "XTHL 1", "type": "xthl", "id": 1},
    ],
}


@pytest.fixture
def sample_entry_data() -> dict:
    """Return sample config entry data."""
    return {**SAMPLE_GATEWAY_CONFIG, "devices": [dict(d) for d in SAMPLE_GATEWAY_CONFIG["devices"]]}


__all__ = ["DOMAIN", "SAMPLE_GATEWAY_CONFIG"]
