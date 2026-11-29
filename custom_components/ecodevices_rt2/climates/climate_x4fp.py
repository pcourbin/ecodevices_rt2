"""Climate platform for GCE Ecodevices RT2 X4FP."""

import logging

from homeassistant.components.climate import PRESET_AWAY
from homeassistant.components.climate import PRESET_COMFORT
from homeassistant.components.climate import PRESET_ECO
from homeassistant.components.climate import PRESET_NONE
from homeassistant.components.climate import ClimateEntity
from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.components.climate import HVACMode
from homeassistant.const import UnitOfTemperature
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import X4FP
from pyecodevices_rt2 import EcoDevicesRT2
from pyecodevices_rt2.exceptions import EcoDevicesRT2RequestError

from ..const import PRESET_COMFORT_1
from ..const import PRESET_COMFORT_2
from ..device_ecodevicesrt2 import EcoDevicesRT2Device

_LOGGER = logging.getLogger(__name__)

MODE_LIST = [HVACMode.HEAT, HVACMode.OFF]
PRESET_LIST = [
    PRESET_NONE,
    PRESET_COMFORT,
    PRESET_ECO,
    PRESET_AWAY,
    PRESET_COMFORT_1,
    PRESET_COMFORT_2,
]


class Climate_X4FP(EcoDevicesRT2Device, ClimateEntity):
    """Representation of an X4FP fil pilote heater."""

    _attr_hvac_modes = MODE_LIST
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_preset_modes = PRESET_LIST
    _attr_supported_features = (
        ClimateEntityFeature.PRESET_MODE | ClimateEntityFeature.TURN_OFF | ClimateEntityFeature.TURN_ON
    )
    _attr_translation_key = "climate__x4fp"

    RT2_TO_HA_STATE = {
        0: PRESET_COMFORT,
        1: PRESET_ECO,
        2: PRESET_AWAY,
        3: PRESET_NONE,
        4: PRESET_COMFORT_1,
        5: PRESET_COMFORT_2,
    }
    HA_TO_RT2_STATE = {
        PRESET_COMFORT: 0,
        PRESET_ECO: 1,
        PRESET_AWAY: 2,
        PRESET_NONE: 3,
        PRESET_COMFORT_1: 4,
        PRESET_COMFORT_2: 5,
    }

    def __init__(
        self,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        module_id: int,
        zone_id: int,
        suffix_name: str = "",
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the X4FP climate entity."""
        super().__init__(
            device_config,
            ecort2,
            coordinator,
            suffix_name,
            parent_device_id=parent_device_id,
        )
        self._module_id = module_id
        self._zone_id = zone_id
        self._available = True
        self.control = X4FP(ecort2, self._module_id, self._zone_id)
        self._device_class = None
        self._fp_state = 0

    def get_mode(self, cached_ms: int | None = None) -> int | None:
        """Return the current X4FP mode."""
        return self.control.get_mode(cached_ms=cached_ms)

    def set_mode(self, mode: int) -> None:
        """Set the X4FP mode."""
        self.control.mode = mode

    @property
    def available(self) -> bool:
        """Return true if entity is available."""
        return super().available and self._available

    @property
    def hvac_mode(self) -> HVACMode:
        """Return hvac operation ie. heat, off mode."""
        if self.preset_mode == PRESET_NONE:
            return HVACMode.OFF
        return HVACMode.HEAT

    @property
    def preset_mode(self) -> str | None:
        """Return the current preset mode."""
        try:
            mode = self.get_mode()
            if mode is not None:
                self._fp_state = mode
            self._available = True
        except Exception as err:
            _LOGGER.error("Device data not retrieved %s: %s", self.name, err)
            self._available = False
        return self.RT2_TO_HA_STATE.get(self._fp_state)

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new hvac mode."""
        if hvac_mode == HVACMode.OFF:
            await self.async_turn_off()
        elif hvac_mode == HVACMode.HEAT:
            await self.async_turn_on()

    async def async_turn_on(self) -> None:
        """Turn device on."""
        await self.async_set_preset_mode(PRESET_COMFORT)

    async def async_turn_off(self) -> None:
        """Turn device off."""
        await self.async_set_preset_mode(PRESET_NONE)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        rt2_mode = self.HA_TO_RT2_STATE.get(preset_mode)
        if rt2_mode is None:
            _LOGGER.warning("Unsupported preset mode %s for device %s", preset_mode, self.name)
            return

        try:
            await self.hass.async_add_executor_job(self.set_mode, rt2_mode)
            self._available = True
        except EcoDevicesRT2RequestError as err:
            _LOGGER.warning(
                "Error while changing mode (%s) device %s. Error: %s",
                preset_mode,
                self.name,
                err,
            )
        except Exception as err:
            _LOGGER.error("Device data not retrieved %s: %s", self.name, err)
            self._available = False
            self.async_write_ha_state()
            return

        await self.coordinator.async_request_refresh()
