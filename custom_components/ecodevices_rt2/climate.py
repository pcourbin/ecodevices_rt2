"""Support for the GCE Ecodevices RT2 controller."""  # fmt: skip

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .climates import Climate_X4FP
from .const import CONF_DEVICES
from .const import CONF_MODULE_ID
from .const import CONF_TYPE
from .const import CONF_ZONE_ID
from .const import CONTROLLER
from .const import COORDINATOR
from .const import DOMAIN
from .const import PARENT_DEVICE_ID
from .const import TYPE_X4FP

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the GCE Ecodevices RT2 climates."""
    entry_data = hass.data[DOMAIN][entry.entry_id]
    controller = entry_data[CONTROLLER]
    coordinator = entry_data[COORDINATOR]
    parent_device_id = entry_data[PARENT_DEVICE_ID]
    devices = entry_data[CONF_DEVICES]["climate"]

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
