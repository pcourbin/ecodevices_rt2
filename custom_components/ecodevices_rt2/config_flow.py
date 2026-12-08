"""Config flow to configure the GCE Ecodevices RT2 integration."""  # fmt: skip

from typing import Any

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
import voluptuous as vol

from .const import DOMAIN


class IpxConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a GCE Ecodevices RT2 config flow."""

    VERSION = 1

    async def async_step_import(self, import_info: dict[str, Any]) -> config_entries.ConfigFlowResult:
        """Import a config entry from YAML config."""
        unique_id = f"{DOMAIN}, {import_info.get(CONF_NAME)}"
        await self.async_set_unique_id(unique_id)

        for entry in self._async_current_entries():
            if entry.unique_id == unique_id:
                if dict(entry.data) != import_info:
                    self.hass.config_entries.async_update_entry(entry, data=import_info)
                    await self.hass.config_entries.async_reload(entry.entry_id)
                break

        self._abort_if_unique_id_configured(updates=import_info)

        return self.async_create_entry(title=import_info.get(CONF_NAME), data=import_info)

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> config_entries.ConfigFlowResult:
        """Get configuration from the user."""
        if user_input is None:
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema({}),
                description_placeholders={"doc_url": "https://github.com/pcourbin/ecodevices_rt2"},
                errors={},
            )
        return self.async_abort(reason="yaml_only")
