"""Support for the GCE Ecodevices RT2 controller."""  # fmt: skip

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import EcoDevicesRT2ConfigEntry
from .climates import Climate_X4FP
from .const import CONF_MODULE_ID
from .const import CONF_TYPE
from .const import CONF_ZONE_ID
from .const import TYPE_X4FP

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoDevicesRT2ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the GCE Ecodevices RT2 climates."""
    runtime_data = entry.runtime_data
    controller = runtime_data.controller
    coordinator = runtime_data.coordinator
    parent_device_id = runtime_data.parent_device_id
    devices = runtime_data.devices[Platform.CLIMATE]

    entities = [
        Climate_X4FP(
            device,
            controller,
            coordinator,
            device.get(CONF_MODULE_ID),
            device.get(CONF_ZONE_ID),
            parent_device_id=parent_device_id,
        )
        for device in devices
        if device.get(CONF_TYPE) == TYPE_X4FP
    ]

    async_add_entities(entities)
