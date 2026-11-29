"""API switch entity for GCE Ecodevices RT2."""

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from pyecodevices_rt2 import EcoDevicesRT2

from ..const import CONF_API_RESPONSE_ENTRY
from ..const import CONF_API_RESPONSE_SUCCESS_VALUE
from ..const import DEFAULT_ICON_SWITCH
from . import Switch_EcoDevicesRT2


class Switch_API(Switch_EcoDevicesRT2):
    """Representation of an API switch."""

    def __init__(
        self,
        device_config: dict,
        ecort2: EcoDevicesRT2,
        coordinator: DataUpdateCoordinator,
        get: str,
        get_value: str,
        get_entry: str,
        on_get: str,
        on_get_value: str,
        off_get: str,
        off_get_value: str,
        parent_device_id: str | None = None,
    ) -> None:
        """Initialize the API switch."""
        super().__init__(device_config, ecort2, coordinator, parent_device_id=parent_device_id)
        self._get = get
        self._get_value = get_value
        self._get_entry = get_entry
        ecort2._cached.setdefault(f"{self._get}={self._get_value}", {})

        self._on_get = on_get
        self._on_get_value = on_get_value
        self._off_get = off_get
        self._off_get_value = off_get_value

        if not self._icon:
            self._icon = DEFAULT_ICON_SWITCH

    def get_status(self, cached_ms: int | None = None) -> bool | None:
        """Return switch status from cached API response."""
        value = self.ecort2.get(self._get, self._get_value, self._get_entry, cached_ms=cached_ms)
        return None if value is None else value == 1

    def set_on(self) -> bool:
        """Turn switch on via API."""
        api_response = self.ecort2.get(self._on_get, self._on_get_value, CONF_API_RESPONSE_ENTRY, cached_ms=0)
        return api_response == CONF_API_RESPONSE_SUCCESS_VALUE

    def set_off(self) -> bool:
        """Turn switch off via API."""
        api_response = self.ecort2.get(self._off_get, self._off_get_value, CONF_API_RESPONSE_ENTRY, cached_ms=0)
        return api_response == CONF_API_RESPONSE_SUCCESS_VALUE
