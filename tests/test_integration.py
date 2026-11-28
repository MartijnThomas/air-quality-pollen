"""Exercise real HA setup, registry, updates, diagnostics and unloading."""

from datetime import timedelta

from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import UnitOfDensity
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from custom_components.ilm_eindhoven.api import ILMError
from custom_components.ilm_eindhoven.const import DOMAIN
from custom_components.ilm_eindhoven.diagnostics import async_get_config_entry_diagnostics


async def setup(hass, entry):
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_setup_grouping_and_units(hass, entry, records):
    await setup(hass, entry)
    registry = er.async_get(hass)
    entities = er.async_entries_for_config_entry(registry, entry.entry_id)
    assert len(entities) == 6
    assert len({entity.device_id for entity in entities}) == 1
    device = dr.async_get(hass).async_get(next(iter(entities)).device_id)
    assert device is not None
    for key, device_class in [
        ("pm1", "pm1"),
        ("pm25", "pm25"),
        ("pm10", "pm10"),
        ("no2", "nitrogen_dioxide"),
    ]:
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, f"1001_{key}")
        state = hass.states.get(entity_id)
        assert state.attributes["device_class"] == device_class
        assert state.attributes["unit_of_measurement"] == UnitOfDensity.MICROGRAMS_PER_CUBIC_METER
        assert state.attributes["state_class"] == "measurement"
    assert records.call_count == 1
    ufp = registry.async_get_entity_id("sensor", DOMAIN, "1001_ufp")
    assert hass.states.get(ufp).state == "unavailable"
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()


async def test_outage_recovery_and_zero(hass, entry, records, row):
    await setup(hass, entry)
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, "1001_pm25")
    records.side_effect = ILMError("offline")
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert hass.states.get(entity_id).state == "unavailable"
    records.side_effect = None
    row["pm25"] = 0
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert float(hass.states.get(entity_id).state) == 0


async def test_stale_data(hass, entry, records, row):
    await setup(hass, entry)
    row["lossetimestamps_timestamp"] = (dt_util.utcnow() - timedelta(hours=4)).isoformat()
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert not entry.runtime_data.last_update_success


async def test_first_refresh_retry(hass, entry, records):
    records.side_effect = ILMError("offline")
    assert not await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_diagnostics(hass, entry, records):
    await setup(hass, entry)
    result = await async_get_config_entry_diagnostics(hass, entry)
    assert result["station"] == "1001"
    assert result["measurement"]["timestamp"] == "2026-11-28T16:00:00+00:00"
    assert "latitude" not in str(result)
    assert entry.entry_id not in str(result)


async def test_option_reload(hass, entry, records):
    await setup(hass, entry)
    hass.config_entries.async_update_entry(entry, options={"scan_interval": 600, "max_age": 7200})
    await hass.async_block_till_done()
    assert entry.runtime_data.update_interval.total_seconds() == 600
    assert entry.runtime_data.max_age == 7200
