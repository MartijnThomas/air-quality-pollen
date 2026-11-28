"""Verify an actual building-block automation using our registered sensor."""

from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import async_mock_service

from custom_components.ilm_eindhoven.const import DOMAIN


async def test_building_block_threshold(hass, entry, records, row):
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, "1001_pm25")
    calls = async_mock_service(hass, "test", "notify")
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": {
                "alias": "ILM building block test",
                "triggers": [
                    {
                        "trigger": "air_quality.pm25_crossed_threshold",
                        "target": {"entity_id": entity_id},
                        "options": {"threshold": {"type": "above", "value": {"number": 35}}},
                    }
                ],
                "conditions": [
                    {
                        "condition": "air_quality.is_pm25_value",
                        "target": {"entity_id": entity_id},
                        "options": {
                            "threshold": {"type": "above", "value": {"number": 35}},
                            "behavior": "any",
                        },
                    }
                ],
                "actions": [{"action": "test.notify"}],
            }
        },
    )
    await hass.async_block_till_done()
    assert not calls
    row["pm25"] = 40.0
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()
    assert len(calls) == 1
