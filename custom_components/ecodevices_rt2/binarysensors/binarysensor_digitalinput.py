"""DigitalInput binary sensor for GCE Ecodevices RT2."""

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import DigitalInput
from pyecodevices_rt2 import EcoDevicesRT2

from . import BinarySensor_EcoDevicesRT2


class BinarySensor_DigitalInput(BinarySensor_EcoDevicesRT2):
    """Representation of a BinarySensor_DigitalInput."""

    def __init__(
        self,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the digital input binary sensor."""
        super().__init__(
            device_config,
            ecort2,
            coordinator,
            parent_device_id=parent_device_id,
        )
        self.control = DigitalInput(ecort2, self._id)

    def get_status(self, cached_ms: int | None = None) -> bool | None:
        """Return the digital input status."""
        return self.control.get_status(cached_ms=cached_ms)
