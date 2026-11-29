"""X4FP switch entity for GCE Ecodevices RT2."""

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import X4FP
from pyecodevices_rt2 import EcoDevicesRT2

from ..const import DEFAULT_ICON_HEATER
from . import Switch_EcoDevicesRT2


class Switch_X4FP(Switch_EcoDevicesRT2):
    """Representation of an X4FP switch."""

    # ON -> CONFORT MODE == 0
    # OFF -> NONE MODE == 3
    def __init__(
        self,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        module_id: int,
        zone_id: int,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the X4FP switch."""
        super().__init__(device_config, ecort2, coordinator, parent_device_id=parent_device_id)
        self._module_id = module_id
        self._zone_id = zone_id
        self.control = X4FP(ecort2, self._module_id, self._zone_id)

        if not self._icon:
            self._icon = DEFAULT_ICON_HEATER

    def get_status(self, cached_ms: int | None = None) -> bool | None:
        """Return true if X4FP is in Comfort mode."""
        mode = self.control.get_mode(cached_ms=cached_ms)
        return None if mode is None else mode == 0

    def set_on(self) -> bool:
        """Set X4FP to Comfort mode."""
        self.control.mode = 0
        return True

    def set_off(self) -> bool:
        """Set X4FP to Off/None mode."""
        self.control.mode = 3
        return True
