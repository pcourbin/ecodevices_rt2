"""Counter sensor entities for GCE Ecodevices RT2."""

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.components.sensor import SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import Counter
from pyecodevices_rt2 import EcoDevicesRT2

from ..const import CONF_DEVICE_CLASS
from ..const import CONF_STATE_CLASS
from . import Sensor_EcoDevicesRT2


class Sensor_Counter(Sensor_EcoDevicesRT2):
    """Representation of a Counter sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        suffix_name: str,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the counter sensor."""
        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            suffix_name,
            parent_device_id=parent_device_id,
        )
        self.control = Counter(ecort2, self._id)


class Sensor_Counter_Index(Sensor_Counter):
    """Counter index sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the counter index sensor."""
        device_config = dict(device_config_g)
        if CONF_DEVICE_CLASS not in device_config:
            device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.ENERGY
        device_config[CONF_STATE_CLASS] = SensorStateClass.TOTAL_INCREASING

        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "Index",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return counter index value."""
        value = self.control.get_value(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None


class Sensor_Counter_Price(Sensor_Counter):
    """Counter price sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the counter price sensor."""
        device_config = dict(device_config_g)
        device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.MONETARY
        device_config[CONF_STATE_CLASS] = SensorStateClass.TOTAL

        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "Price",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return counter price value."""
        value = self.control.get_price(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None
