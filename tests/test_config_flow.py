"""Tests for the GCE Ecodevices RT2 config flow."""

from unittest.mock import MagicMock

from homeassistant.config_entries import SOURCE_IMPORT
from homeassistant.config_entries import SOURCE_USER
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.ecodevices_rt2.const import DOMAIN


async def test_user_flow_aborts_yaml_only(hass: HomeAssistant) -> None:
    """Test user config flow shows form then aborts with yaml_only."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert result["description_placeholders"] == {"doc_url": "https://github.com/pcourbin/ecodevices_rt2"}
    assert result["description_placeholders"] == {
        "doc_url": "https://github.com/pcourbin/ecodevices_rt2"
    }

    result2 = await hass.config_entries.flow.async_configure(result["flow_id"], user_input={})
    assert result2["type"] is FlowResultType.ABORT
    assert result2["reason"] == "yaml_only"


async def test_import_flow_creates_and_updates_entry(
    hass: HomeAssistant, mock_ecort2: MagicMock, sample_entry_data: dict, caplog
) -> None:
    """Test YAML import flow creates and updates a config entry cleanly."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_IMPORT}, data=sample_entry_data
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "EcoRT2"
    entry = result["result"]
    assert entry.state is ConfigEntryState.LOADED

    updated_data = {**sample_entry_data, "scan_interval": 30}
    result2 = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_IMPORT}, data=updated_data)
    await hass.async_block_till_done()

    assert result2["type"] is FlowResultType.ABORT
    assert result2["reason"] == "already_configured"
    assert entry.data["scan_interval"] == 30
    assert "update listener" not in caplog.text
