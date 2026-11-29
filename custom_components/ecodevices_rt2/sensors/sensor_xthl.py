"""X-THL sensor entities for GCE Ecodevices RT2."""

import logging

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.components.sensor import SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import XTHL
from pyecodevices_rt2 import EcoDevicesRT2

from ..const import CONF_DEVICE_CLASS
from ..const import CONF_STATE_CLASS
from . import Sensor_EcoDevicesRT2

_LOGGER = logging.getLogger(__name__)


class Sensor_XTHL(Sensor_EcoDevicesRT2):
    """Representation of an X-THL sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        suffix_name: str,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the X-THL sensor."""
        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            suffix_name,
            parent_device_id=parent_device_id,
        )
        self.control = XTHL(ecort2, self._id)


class Sensor_XTHL_Temp(Sensor_XTHL):
    """X-THL temperature sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the X-THL temperature sensor."""
        device_config = dict(device_config_g)
        device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.TEMPERATURE
        device_config[CONF_STATE_CLASS] = SensorStateClass.MEASUREMENT
        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "Temperature",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return temperature value."""
        value = self.control.get_temperature(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None


class Sensor_XTHL_Hum(Sensor_XTHL):
    """X-THL humidity sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the X-THL humidity sensor."""
        device_config = dict(device_config_g)
        device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.HUMIDITY
        device_config[CONF_STATE_CLASS] = SensorStateClass.MEASUREMENT
        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "Humidity",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return humidity value."""
        value = self.control.get_humidity(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None


class Sensor_XTHL_Lum(Sensor_XTHL):
    """X-THL illuminance sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the X-THL illuminance sensor."""
        device_config = dict(device_config_g)
        device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.ILLUMINANCE
        device_config[CONF_STATE_CLASS] = SensorStateClass.MEASUREMENT
        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "Luminance",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return illuminance value."""
        value = self.control.get_luminosity(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None
