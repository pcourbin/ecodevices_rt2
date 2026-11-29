"""Base sensor entity for GCE Ecodevices RT2."""

import logging
from typing import Any

from homeassistant.components.sensor import DEVICE_CLASS_UNITS
from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.components.sensor import SensorEntity
from homeassistant.components.sensor import SensorStateClass
from homeassistant.const import CONF_UNIT_OF_MEASUREMENT
from homeassistant.const import UnitOfEnergy
from homeassistant.const import UnitOfPower
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import EcoDevicesRT2

from ..const import CONF_ALLOW_ZERO
from ..const import CONF_ICON_HUMIDITY
from ..const import CONF_ICON_ILLUMINANCE
from ..const import CONF_ICON_INDEX
from ..const import CONF_ICON_INSTANT
from ..const import CONF_ICON_PRICE
from ..const import CONF_ICON_TEMPERATURE
from ..const import CONF_STATE_CLASS
from ..const import CONF_UNIT_HUMIDITY
from ..const import CONF_UNIT_ILLUMINANCE
from ..const import CONF_UNIT_INDEX
from ..const import CONF_UNIT_INSTANT
from ..const import CONF_UNIT_PRICE
from ..const import CONF_UNIT_TEMPERATURE
from ..device_ecodevicesrt2 import EcoDevicesRT2Device

_LOGGER = logging.getLogger(__name__)


def update_unit_icon(
    entity: Sensor_EcoDevicesRT2,
    device_config: dict,
    conf_unit: str | None,
    default_unit: str | None,
    conf_icon: str | None,
) -> None:
    """Apply unit of measurement and icon defaults from device configuration."""
    if not entity._attr_native_unit_of_measurement:
        entity._attr_native_unit_of_measurement = (device_config.get(conf_unit) if conf_unit else None) or default_unit
    if not entity._icon and conf_icon and device_config.get(conf_icon):
        entity._icon = device_config.get(conf_icon)


class Sensor_EcoDevicesRT2(EcoDevicesRT2Device, SensorEntity):
    """Base sensor for GCE Ecodevices RT2."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        suffix_name: str = "",
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(
            device_config,
            ecort2,
            coordinator,
            suffix_name,
            parent_device_id=parent_device_id,
        )
        self._available = True
        self._allow_zero = device_config.get(CONF_ALLOW_ZERO, True)
        self._native_value: Any = None
        self._attr_state_class = device_config.get(CONF_STATE_CLASS)
        self._attr_native_unit_of_measurement = device_config.get(CONF_UNIT_OF_MEASUREMENT)

        default_unit: str | None = None
        if self._device_class and self._device_class in DEVICE_CLASS_UNITS:
            default_unit = str(sorted(DEVICE_CLASS_UNITS[self._device_class], key=str)[0])

        conf_unit: str | None = None
        conf_icon: str | None = None

        if self._device_class == SensorDeviceClass.MONETARY:
            default_unit = hass.config.currency
            conf_unit = CONF_UNIT_PRICE
            conf_icon = CONF_ICON_PRICE
        elif self._device_class == SensorDeviceClass.TEMPERATURE:
            default_unit = UnitOfTemperature.CELSIUS
            conf_unit = CONF_UNIT_TEMPERATURE
            conf_icon = CONF_ICON_TEMPERATURE
        elif self._device_class == SensorDeviceClass.HUMIDITY:
            conf_unit = CONF_UNIT_HUMIDITY
            conf_icon = CONF_ICON_HUMIDITY
        elif self._device_class == SensorDeviceClass.ILLUMINANCE:
            conf_unit = CONF_UNIT_ILLUMINANCE
            conf_icon = CONF_ICON_ILLUMINANCE
        elif self._device_class == SensorDeviceClass.ENERGY:
            default_unit = UnitOfEnergy.WATT_HOUR
            conf_unit = CONF_UNIT_INDEX
            conf_icon = CONF_ICON_INDEX
        elif self._device_class == SensorDeviceClass.POWER:
            default_unit = UnitOfPower.WATT
            conf_unit = CONF_UNIT_INSTANT
            conf_icon = CONF_ICON_INSTANT
        elif self._attr_state_class == SensorStateClass.MEASUREMENT:
            conf_unit = CONF_UNIT_INSTANT
            conf_icon = CONF_ICON_INSTANT
        elif self._attr_state_class in (
            SensorStateClass.TOTAL,
            SensorStateClass.TOTAL_INCREASING,
        ):
            conf_unit = CONF_UNIT_INDEX
            conf_icon = CONF_ICON_INDEX

        update_unit_icon(
            self,
            device_config,
            conf_unit,
            default_unit,
            conf_icon,
        )

    @property
    def available(self) -> bool:
        """Return true if sensor is available."""
        return super().available and self._available

    @property
    def native_value(self) -> Any:
        """Return the sensor value."""
        try:
            self._native_value = self.get_property()
            self._available = True
        except Exception as err:
            _LOGGER.error("Device data not retrieved %s: %s", self.name, err)
            self._available = False
        return self._native_value

    def get_property(self, cached_ms: int | None = None) -> Any:
        """Return property value from EcoDevices RT2."""
        return None
