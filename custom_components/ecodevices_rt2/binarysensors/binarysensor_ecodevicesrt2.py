"""Base binary sensor class for GCE Ecodevices RT2."""

import logging

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import EcoDevicesRT2

from ..device_ecodevicesrt2 import EcoDevicesRT2Device

_LOGGER = logging.getLogger(__name__)


class BinarySensor_EcoDevicesRT2(EcoDevicesRT2Device, BinarySensorEntity):
    """Base binary sensor for GCE Ecodevices RT2."""

    def __init__(
        self,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        suffix_name: str = "",
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(
            device_config,
            ecort2,
            coordinator,
            suffix_name,
            parent_device_id=parent_device_id,
        )
        self._available = True
        self._is_on = False

    @property
    def available(self) -> bool:
        """Return true if entity is available."""
        return super().available and self._available

    @property
    def is_on(self) -> bool:
        """Return true if the binary sensor is on."""
        try:
            status = self.get_status()
            if status is not None:
                self._is_on = status
            self._available = True
        except Exception as err:
            _LOGGER.error("Device data not retrieved %s: %s", self.name, err)
            self._available = False
        return self._is_on

    def get_status(self, cached_ms: int | None = None) -> bool | None:
        """Get binary sensor status."""
        return None
