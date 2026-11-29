"""API sensor entity for GCE Ecodevices RT2."""

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import EcoDevicesRT2

from . import Sensor_EcoDevicesRT2


class Sensor_API(Sensor_EcoDevicesRT2):
    """Representation of an API sensor."""

    def __init__(
        self,
        hass: HomeAssistant,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        get: str,
        get_value: str,
        get_entry: str,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the API sensor."""
        super().__init__(
            hass,
            device_config,
            ecort2,
            coordinator,
            parent_device_id=parent_device_id,
        )
        self._get = get
        self._get_value = get_value
        self._get_entry = get_entry

        ecort2._cached.setdefault(f"{self._get}={self._get_value}", {})

    def get_property(self, cached_ms: int | None = None):
        """Return sensor value from cached API response."""
        value = self.ecort2.get(self._get, self._get_value, self._get_entry, cached_ms=cached_ms)
        if value is not None and (self._allow_zero or float(value) != 0):
            return value
        return None
