"""Post and Sub-Post sensor entities for GCE Ecodevices RT2."""

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.components.sensor import SensorStateClass
from homeassistant.const import CONF_UNIT_OF_MEASUREMENT
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import EcoDevicesRT2
from pyecodevices_rt2 import Post

from ..const import CONF_DEVICE_CLASS
from ..const import CONF_STATE_CLASS
from ..const import CONF_SUBPOST_ID
from ..const import CONF_UNIT_INDEX
from . import Sensor_EcoDevicesRT2


class Sensor_Post(Sensor_EcoDevicesRT2):
    """Representation of a Post sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        suffix_name: str,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the post sensor."""
        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            suffix_name,
            parent_device_id=parent_device_id,
        )

        if CONF_SUBPOST_ID in device_config:
            self.control = Post(ecort2, self._id, device_config[CONF_SUBPOST_ID])
        else:
            self.control = Post(ecort2, self._id)

        if (
            self._device_class == SensorDeviceClass.ENERGY
            and not device_config.get(CONF_UNIT_INDEX)
            and not device_config.get(CONF_UNIT_OF_MEASUREMENT)
        ):
            self._attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR


class Sensor_Post_Index(Sensor_Post):
    """Post total index sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the post index sensor."""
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
        """Return post index value."""
        value = self.control.get_index(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None


class Sensor_Post_Price(Sensor_Post):
    """Post total price sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the post price sensor."""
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
        """Return post price value."""
        value = self.control.get_price(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None


class Sensor_Post_IndexDay(Sensor_Post):
    """Post daily index sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the post daily index sensor."""
        device_config = dict(device_config_g)
        if CONF_DEVICE_CLASS not in device_config:
            device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.ENERGY
        device_config[CONF_STATE_CLASS] = SensorStateClass.TOTAL_INCREASING

        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "IndexDay",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return post daily index value."""
        value = self.control.get_index_day(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None


class Sensor_Post_PriceDay(Sensor_Post):
    """Post daily price sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the post daily price sensor."""
        device_config = dict(device_config_g)
        device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.MONETARY
        device_config[CONF_STATE_CLASS] = SensorStateClass.TOTAL

        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "PriceDay",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return post daily price value."""
        value = self.control.get_price_day(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None


class Sensor_Post_Instant(Sensor_Post):
    """Post instantaneous power sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config_g: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the post instantaneous power sensor."""
        device_config = dict(device_config_g)
        if CONF_DEVICE_CLASS not in device_config:
            device_config[CONF_DEVICE_CLASS] = SensorDeviceClass.POWER
        device_config[CONF_STATE_CLASS] = SensorStateClass.MEASUREMENT

        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            "Instant",
            parent_device_id=parent_device_id,
        )

    def get_property(self, cached_ms: int | None = None):
        """Return post instantaneous value."""
        value = self.control.get_instant(cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None
