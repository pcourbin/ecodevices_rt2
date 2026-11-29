"""Support for the GCE Ecodevices RT2 controller."""  # fmt: skip

import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import EcoDevicesRT2ConfigEntry
from .const import CONF_API_GET
from .const import CONF_API_GET_ENTRY
from .const import CONF_API_GET_VALUE
from .const import CONF_API_OFF_GET
from .const import CONF_API_OFF_GET_VALUE
from .const import CONF_API_ON_GET
from .const import CONF_API_ON_GET_VALUE
from .const import CONF_TYPE
from .const import TYPE_API
from .const import TYPE_ENOCEAN
from .const import TYPE_RELAY
from .const import TYPE_VIRTUALOUTPUT
from .lights import Light_API
from .lights import Light_EnOcean
from .lights import Light_Relay
from .lights import Light_VirtualOutput

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EcoDevicesRT2ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the GCE Ecodevices RT2 lights."""
    runtime_data = entry.runtime_data
    controller = runtime_data.controller
    coordinator = runtime_data.coordinator
    parent_device_id = runtime_data.parent_device_id
    devices = runtime_data.devices[Platform.LIGHT]

    entities = []

    for device in devices:
        device_type = device.get(CONF_TYPE)
        if device_type == TYPE_API:
            entities.append(
                Light_API(
                    device,
                    controller,
                    coordinator,
                    device.get(CONF_API_GET),
                    device.get(CONF_API_GET_VALUE),
                    device.get(CONF_API_GET_ENTRY),
                    device.get(CONF_API_ON_GET),
                    device.get(CONF_API_ON_GET_VALUE),
                    device.get(CONF_API_OFF_GET),
                    device.get(CONF_API_OFF_GET_VALUE),
                    parent_device_id=parent_device_id,
                )
            )
        elif device_type == TYPE_ENOCEAN:
            entities.append(Light_EnOcean(device, controller, coordinator, parent_device_id=parent_device_id))
        elif device_type == TYPE_RELAY:
            entities.append(Light_Relay(device, controller, coordinator, parent_device_id=parent_device_id))
        elif device_type == TYPE_VIRTUALOUTPUT:
            entities.append(Light_VirtualOutput(device, controller, coordinator, parent_device_id=parent_device_id))

    async_add_entities(entities)
