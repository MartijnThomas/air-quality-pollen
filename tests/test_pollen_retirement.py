"""Upgrade removes pollen fetching without deleting old registry/history references."""

from homeassistant.helpers import entity_registry as er

from custom_components.ilm_eindhoven import async_migrate_entry
from custom_components.ilm_eindhoven.const import DOMAIN
from custom_components.ilm_eindhoven.diagnostics import async_get_config_entry_diagnostics


async def test_old_pollen_option_does_not_create_or_fetch_pollen(hass, entry, records):
    registry = er.async_get(hass)
    old = registry.async_get_or_create(
        "sensor", DOMAIN, "1001_pollen_grass_concentration", config_entry=entry
    )
    hass.config_entries.async_update_entry(entry, version=1, options={"pollen": True})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.version == 2
    assert "pollen" not in entry.options
    assert not hasattr(entry.runtime_data, "pollen_coordinator")
    assert registry.async_get(old.entity_id) is not None
    state = hass.states.get(old.entity_id)
    assert state is None or state.state == "unavailable"
    assert records.call_count == 1
    assert "pollen" not in await async_get_config_entry_diagnostics(hass, entry)
    assert await hass.config_entries.async_unload(entry.entry_id)


async def test_future_config_version_is_not_downgraded(hass, entry):
    hass.config_entries.async_update_entry(entry, version=3)
    assert not await async_migrate_entry(hass, entry)
    assert entry.version == 3
