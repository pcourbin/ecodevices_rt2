"""Base switch entity for GCE Ecodevices RT2."""

import logging

from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import EcoDevicesRT2

from ..device_ecodevicesrt2 import EcoDevicesRT2Device

_LOGGER = logging.getLogger(__name__)


class Switch_EcoDevicesRT2(EcoDevicesRT2Device, SwitchEntity):
    """Base switch for GCE Ecodevices RT2."""

    def __init__(
        self,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        suffix_name: str = "",
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the switch."""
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
    def is_on(self) -> bool:
        """Return true if switch is on."""
        try:
            status = self.get_status()
            if status is not None:
                self._is_on = status
            self._available = True
        except Exception as err:
            _LOGGER.error("Device data not retrieved %s: %s", self.name, err)
            self._available = False
        return self._is_on

    @property
    def available(self) -> bool:
        """Return true if switch is available."""
        return super().available and self._available

    async def async_turn_on(self, **kwargs) -> None:
        """Turn the switch on and request refresh."""
        try:
            if await self.hass.async_add_executor_job(self.set_on):
                self._available = True
                await self.coordinator.async_request_refresh()
            else:
                _LOGGER.warning("Error while turning on device %s", self.name)
        except Exception as err:
            _LOGGER.error("Device data not retrieved %s: %s", self.name, err)
            self._available = False
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the switch off and request refresh."""
        try:
            if await self.hass.async_add_executor_job(self.set_off):
                self._available = True
                await self.coordinator.async_request_refresh()
            else:
                _LOGGER.warning("Error while turning off device %s", self.name)
        except Exception as err:
            _LOGGER.error("Device data not retrieved %s: %s", self.name, err)
            self._available = False
            self.async_write_ha_state()

    def get_status(self, cached_ms: int | None = None) -> bool | None:
        """Get switch status."""
        return None

    def set_on(self) -> bool:
        """Turn switch on."""
        return False

    def set_off(self) -> bool:
        """Turn switch off."""
        return False
