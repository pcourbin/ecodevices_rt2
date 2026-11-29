"""VirtualOutput switch entity for GCE Ecodevices RT2."""

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import EcoDevicesRT2
from pyecodevices_rt2 import VirtualOutput

from ..const import DEFAULT_ICON_SWITCH
from . import Switch_EcoDevicesRT2


class Switch_VirtualOutput(Switch_EcoDevicesRT2):
    """Representation of a VirtualOutput switch."""

    def __init__(
        self,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the virtual output switch."""
        super().__init__(device_config, ecort2, coordinator, parent_device_id=parent_device_id)
        self.control = VirtualOutput(ecort2, self._id)

        if not self._icon:
            self._icon = DEFAULT_ICON_SWITCH

    def get_status(self, cached_ms: int | None = None) -> bool | None:
        """Return switch status."""
        return self.control.get_status(cached_ms=cached_ms)

    def set_on(self) -> bool:
        """Turn switch on."""
        return self.control.on()

    def set_off(self) -> bool:
        """Turn switch off."""
        return self.control.off()
