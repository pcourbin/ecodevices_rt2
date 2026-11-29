"""Upgrade test from previous git release (v2.2.10) to current code."""

import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

_RUNNER_SCRIPT = """
import asyncio
import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

from homeassistant import loader
from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntryState
from homeassistant.helpers import device_registry as dr, entity_registry as er, frame
from homeassistant.helpers.storage import Store
from pytest_homeassistant.common import async_test_home_assistant, mock_component

phase = sys.argv[1]
config_dir = Path(sys.argv[2])
out_file = Path(sys.argv[3])
gateway_config = json.loads(sys.argv[4])

# Make sure HA loads custom_components from config_dir first
sys.path.insert(0, str(config_dir))


def build_fake_pyecodevices():
    client = MagicMock()
    client.host = "192.168.0.20"
    client.port = 80
    client._port = 80
    client._cached = {
        "Get=D": {}, "Get=R": {}, "Get=S": {}, "Get=VO": {},
        "Get=FP": {}, "Get=XENO": {}, "Get=XTHL": {}, "Index=All": {},
        "Index=S": {}, "DIndex=S": {}, "Price=S": {}, "DPrice=S": {},
        "Price=E": {}, "Price=all": {},
    }
    client._cached_ms = -1
    client.ping.return_value = True
    client.get_all_cached.return_value = client._cached
    client.get.return_value = 1

    fake_di = MagicMock()
    fake_di.status = True
    fake_di.get_status.return_value = True

    fake_x4fp = MagicMock()
    fake_x4fp.get_mode.return_value = 0

    fake_actuator = MagicMock()
    fake_actuator.get_status.return_value = True
    fake_actuator.on.return_value = True
    fake_actuator.off.return_value = True

    fake_counter = MagicMock()
    fake_counter.get_value.return_value = 1234
    fake_counter.get_price.return_value = 12.34

    fake_post = MagicMock()
    fake_post.get_index.return_value = 100.5
    fake_post.get_price.return_value = 20.1
    fake_post.get_index_day.return_value = 5.2
    fake_post.get_price_day.return_value = 1.05
    fake_post.get_instant.return_value = 450

    fake_xthl = MagicMock()
    fake_xthl.get_temperature.return_value = 20.4
    fake_xthl.get_humidity.return_value = 55.0
    fake_xthl.get_luminosity.return_value = 320

    fake_supplier = MagicMock()
    fake_supplier.get_value.return_value = 5000
    fake_supplier.get_price.return_value = 150.0

    fake_toroid = MagicMock()
    fake_toroid.get_value.return_value = 3000
    fake_toroid.get_price.return_value = 90.0

    fake_eno_sensor = MagicMock()
    fake_eno_sensor.get_value.return_value = 21.5

    return (
        client,
        fake_di,
        fake_x4fp,
        fake_actuator,
        fake_counter,
        fake_post,
        fake_xthl,
        fake_supplier,
        fake_toroid,
        fake_eno_sensor,
    )


async def main():
    (
        client,
        fake_di,
        fake_x4fp,
        fake_actuator,
        fake_counter,
        fake_post,
        fake_xthl,
        fake_supplier,
        fake_toroid,
        fake_eno_sensor,
    ) = build_fake_pyecodevices()

    with (
        patch("pyecodevices_rt2.EcoDevicesRT2", return_value=client),
        patch("pyecodevices_rt2.DigitalInput", return_value=fake_di),
        patch("pyecodevices_rt2.X4FP", return_value=fake_x4fp),
        patch("pyecodevices_rt2.Relay", return_value=fake_actuator),
        patch("pyecodevices_rt2.VirtualOutput", return_value=fake_actuator),
        patch("pyecodevices_rt2.EnOceanSwitch", return_value=fake_actuator),
        patch("pyecodevices_rt2.EnOceanSensor", return_value=fake_eno_sensor),
        patch("pyecodevices_rt2.Counter", return_value=fake_counter),
        patch("pyecodevices_rt2.Post", return_value=fake_post),
        patch("pyecodevices_rt2.SupplierIndex", return_value=fake_supplier),
        patch("pyecodevices_rt2.Toroid", return_value=fake_toroid),
        patch("pyecodevices_rt2.XTHL", return_value=fake_xthl),
    ):
        async with async_test_home_assistant(
            config_dir=str(config_dir), load_registries=True
        ) as hass:
            frame.async_setup(hass)
            hass.data.pop(loader.DATA_CUSTOM_COMPONENTS, None)
            if phase == "old":
                # v2.2.10 declared unused dhcp dependency
                mock_component(hass, "dhcp")
                result = await hass.config_entries.flow.async_init(
                    "ecodevices_rt2",
                    context={"source": SOURCE_IMPORT},
                    data=gateway_config,
                )
                await hass.async_block_till_done()
                entry = result["result"]
                assert entry.state is ConfigEntryState.LOADED
            else:
                await hass.config_entries.async_initialize()
                entries = hass.config_entries.async_entries("ecodevices_rt2")
                assert len(entries) == 1
                entry = entries[0]
                assert await hass.config_entries.async_setup(entry.entry_id)
                await hass.async_block_till_done()
                assert entry.state is ConfigEntryState.LOADED

                # Also simulate YAML re-import on startup after upgrade
                await hass.config_entries.flow.async_init(
                    "ecodevices_rt2",
                    context={"source": SOURCE_IMPORT},
                    data=gateway_config,
                )
                await hass.async_block_till_done()
                assert entry.state is ConfigEntryState.LOADED

            ent_reg = er.async_get(hass)
            dev_reg = dr.async_get(hass)

            entities = {
                e.entity_id: {
                    "unique_id": e.unique_id,
                    "state": hass.states.get(e.entity_id).state if hass.states.get(e.entity_id) else None,
                }
                for e in er.async_entries_for_config_entry(ent_reg, entry.entry_id)
            }
            dev_entries = dr.async_entries_for_config_entry(dev_reg, entry.entry_id)
            devices = sorted(
                [sorted([list(i) for i in d.identifiers]) for d in dev_entries]
            )
            parent_links = {
                d.name: d.via_device_id is not None
                for d in dev_entries
                if d.name != "EcoRT2"
            }

            # Flush registries explicitly to disk before stopping
            for obj in (ent_reg, dev_reg):
                if hasattr(obj, "_store") and isinstance(obj._store, Store):
                    await obj._store.async_save(obj._data_to_save())
            await hass.config_entries._store.async_save(
                hass.config_entries._data_to_save()
            )
            await hass.async_stop()

    out_file.write_text(
        json.dumps(
            {
                "entities": entities,
                "devices": devices,
                "parent_links": parent_links,
            }
        )
    )


asyncio.run(main())
"""


def test_upgrade_from_v2_2_10_preserves_entities_and_devices(tmp_path: Path, sample_entry_data: dict) -> None:
    """Install v2.2.10 from git, persist HA storage, upgrade to current code, and verify."""
    tag_check = subprocess.run(
        ["git", "rev-parse", "--verify", "v2.2.10"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if tag_check.returncode != 0:
        pytest.skip("git tag v2.2.10 not available")

    ha_config_dir = tmp_path / "ha_config"
    ha_config_dir.mkdir()
    custom_comp_dir = ha_config_dir / "custom_components"

    # Extract v2.2.10 custom_components/ecodevices_rt2 from git
    archive = subprocess.run(
        ["git", "archive", "--format=tar", "v2.2.10", "custom_components/ecodevices_rt2"],
        cwd=REPO_ROOT,
        capture_output=True,
        check=True,
    )
    with tarfile.open(fileobj=io.BytesIO(archive.stdout), mode="r:") as tar:
        tar.extractall(path=ha_config_dir, filter="data")

    old_out = tmp_path / "old_state.json"
    new_out = tmp_path / "new_state.json"
    gateway_json = json.dumps(sample_entry_data)

    # Ensure subprocess does not import repo root's custom_components during Phase 1
    env = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}

    res_old = subprocess.run(
        [sys.executable, "-c", _RUNNER_SCRIPT, "old", str(ha_config_dir), str(old_out), gateway_json],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )
    assert res_old.returncode == 0, f"v2.2.10 setup failed:\n{res_old.stderr}\n{res_old.stdout}"

    # Upgrade custom_components/ecodevices_rt2 to current working tree
    shutil.rmtree(custom_comp_dir / "ecodevices_rt2")
    shutil.copytree(
        REPO_ROOT / "custom_components" / "ecodevices_rt2",
        custom_comp_dir / "ecodevices_rt2",
    )

    res_new = subprocess.run(
        [sys.executable, "-c", _RUNNER_SCRIPT, "new", str(ha_config_dir), str(new_out), gateway_json],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )
    assert res_new.returncode == 0, f"Upgrade setup failed:\n{res_new.stderr}\n{res_new.stdout}"

    old_data = json.loads(old_out.read_text())
    new_data = json.loads(new_out.read_text())

    # Exact same entity_ids and unique_ids (no _2 duplicates or orphaned entities)
    assert set(new_data["entities"].keys()) == set(old_data["entities"].keys())
    for entity_id, old_info in old_data["entities"].items():
        new_info = new_data["entities"][entity_id]
        assert new_info["unique_id"] == old_info["unique_id"]
        assert new_info["state"] not in (None, "unavailable")

    # Exact same device identifiers and all child devices remain linked to gateway
    assert new_data["devices"] == old_data["devices"]
    assert all(new_data["parent_links"].values())
