"""Support for the GCE Ecodevices RT2 controller."""  # fmt: skip

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import EcoDevicesRT2ConfigEntry
from .binarysensors import BinarySensor_DigitalInput
from .const import CONF_TYPE
from .const import TYPE_DIGITALINPUT

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoDevicesRT2ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the GCE Ecodevices RT2 binary_sensors."""
    runtime_data = entry.runtime_data
    controller = runtime_data.controller
    coordinator = runtime_data.coordinator
    parent_device_id = runtime_data.parent_device_id
    devices = runtime_data.devices[Platform.BINARY_SENSOR]

    entities = [
        BinarySensor_DigitalInput(device, controller, coordinator, parent_device_id=parent_device_id)
        for device in devices
        if device.get(CONF_TYPE) == TYPE_DIGITALINPUT
    ]

    async_add_entities(entities)
