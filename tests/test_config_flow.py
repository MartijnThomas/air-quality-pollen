"""Test UI discovery, nearest default, duplicate prevention and options."""

from unittest.mock import patch

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType

from custom_components.ilm_eindhoven.api import ILMError
from custom_components.ilm_eindhoven.config_flow import station_distance
from custom_components.ilm_eindhoven.const import DOMAIN


async def test_nearest_and_choose_another(hass, row, records):
    hass.config.latitude = 0.0
    hass.config.longitude = 0.0
    farther = {**row, "location": 1002, "latitude": "1.0", "longitude": "1.0"}
    with (
        patch(
            "custom_components.ilm_eindhoven.api.ILMClient.stations",
            return_value={"1002": farther, "1001": row},
        ),
        patch("custom_components.ilm_eindhoven.async_setup_entry", return_value=True),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert result["type"] is FlowResultType.FORM
        station_field = next(iter(result["data_schema"].schema))
        assert station_field.default() == "1001"
        records.return_value = {"results": [farther]}
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {"station": "1002"}
        )
        assert result["type"] is FlowResultType.CREATE_ENTRY
        assert result["data"] == {"station": "1002"}
        await hass.async_block_till_done()


async def test_duplicate(hass, entry, records):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}, data={"station": "1001"}
    )
    assert result["reason"] == "already_configured"


async def test_unavailable_api_and_retry(hass, records):
    records.side_effect = ILMError("offline")
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["errors"] == {"base": "cannot_connect"}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"station": "1001"})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"]["base"] == "cannot_connect"


async def test_options(hass, entry):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"scan_interval": 600, "max_age": 7200}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {
        "nl_weather_warnings": "",
        "scan_interval": 600,
        "max_age": 7200,
        "weather_aqi": False,
        "pollen": False,
    }


def test_distance(row):
    assert 2400 < station_distance(row, 0.0, 0.0) < 2600
    assert station_distance({}, 51, 5) == float("inf")


async def test_home_location_controls_default(hass, row, records):
    hass.config.latitude = 1.0
    hass.config.longitude = 1.0
    near_home = {**row, "location": 1002, "latitude": "1.0", "longitude": "1.0"}
    with patch(
        "custom_components.ilm_eindhoven.api.ILMClient.stations",
        return_value={"1001": row, "1002": near_home},
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
    assert next(iter(result["data_schema"].schema)).default() == "1002"


async def test_stale_nearby_station_not_recommended(hass, row, records):
    hass.config.latitude = 0.01
    hass.config.longitude = 0.02
    stale = {**row, "lossetimestamps_timestamp": "2026-11-28T10:00:00+00:00"}
    fresh = {**row, "location": 1002, "longitude": "1.0"}
    with patch(
        "custom_components.ilm_eindhoven.api.ILMClient.stations",
        return_value={"1001": stale, "1002": fresh},
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
    assert next(iter(result["data_schema"].schema)).default() == "1002"
