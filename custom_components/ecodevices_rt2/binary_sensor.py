"""Support for the GCE Ecodevices RT2 controller."""  # fmt: skip

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .binarysensors import BinarySensor_DigitalInput
from .const import CONF_DEVICES
from .const import CONF_TYPE
from .const import CONTROLLER
from .const import COORDINATOR
from .const import DOMAIN
from .const import PARENT_DEVICE_ID
from .const import TYPE_DIGITALINPUT

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the GCE Ecodevices RT2 binary_sensors."""
    entry_data = hass.data[DOMAIN][entry.entry_id]
    controller = entry_data[CONTROLLER]
    coordinator = entry_data[COORDINATOR]
    parent_device_id = entry_data[PARENT_DEVICE_ID]
    devices = entry_data[CONF_DEVICES]["binary_sensor"]

    entities = [
        BinarySensor_DigitalInput(device, controller, coordinator, parent_device_id=parent_device_id)
        for device in devices
        if device.get(CONF_TYPE) == TYPE_DIGITALINPUT
    ]

    async_add_entities(entities)
