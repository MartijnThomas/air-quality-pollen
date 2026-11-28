"""Optional dashboard AQI, provenance, privacy and independent failures."""

from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
import pytest
from homeassistant.helpers import entity_registry as er

from custom_components.ilm_eindhoven.api import ILMClient, ILMError
from custom_components.ilm_eindhoven.const import AQI_URL, DOMAIN
from custom_components.ilm_eindhoven.diagnostics import async_get_config_entry_diagnostics
from custom_components.ilm_eindhoven.weather_aqi import WeatherAQIClient, parse_aqi


@pytest.fixture
def aqi_payload(now):
    return {
        "current_units": {"time": "unixtime", "us_aqi": "USAQI"},
        "current": {"time": (now - timedelta(minutes=30)).timestamp(), "us_aqi": 64},
    }


def test_parse(aqi_payload, now):
    assert parse_aqi(aqi_payload, now)["us_aqi"] == 64
    aqi_payload["current"]["us_aqi"] = 0
    assert parse_aqi(aqi_payload, now)["us_aqi"] == 0


@pytest.mark.parametrize(
    "change",
    ["units", "stale", "future", "null", "nan", "negative", "boolean", "timestamp", "missing"],
)
def test_invalid_payload(aqi_payload, now, change):
    if change == "units":
        aqi_payload["current_units"]["us_aqi"] = "EAQI"
    elif change in ("stale", "future"):
        aqi_payload["current"]["time"] = (
            now + timedelta(hours=-4 if change == "stale" else 1)
        ).timestamp()
    elif change in ("null", "nan", "negative", "boolean"):
        aqi_payload["current"]["us_aqi"] = {
            "null": None,
            "nan": float("nan"),
            "negative": -1,
            "boolean": True,
        }[change]
    elif change == "timestamp":
        aqi_payload["current"]["time"] = True
    else:
        del aqi_payload["current"]
    with pytest.raises(ILMError):
        parse_aqi(aqi_payload, now)


async def test_request_uses_public_station_only(aqi_payload, now):
    response = MagicMock()
    response.json = AsyncMock(return_value=aqi_payload)
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=response)
    context.__aexit__ = AsyncMock(return_value=False)
    session = MagicMock()
    session.get.return_value = context
    assert (await WeatherAQIClient(session).latest((0.01, 0.02), now))["us_aqi"] == 64
    session.get.assert_called_once_with(
        AQI_URL,
        params={
            "latitude": 0.01,
            "longitude": 0.02,
            "current": "us_aqi",
            "timezone": "GMT",
            "timeformat": "unixtime",
            "domains": "cams_europe",
        },
    )


@pytest.mark.parametrize(
    "error", [TimeoutError(), aiohttp.ClientConnectionError(), ValueError("JSON")]
)
async def test_request_failures(now, error):
    session = MagicMock()
    session.get.side_effect = error
    with pytest.raises(ILMError):
        await WeatherAQIClient(session).latest((0.01, 0.02), now)


async def test_missing_coordinates_never_requests(now):
    session = MagicMock()
    with pytest.raises(ILMError):
        await WeatherAQIClient(session).latest(None, now)
    session.get.assert_not_called()


async def test_station_coordinates_are_separate_from_data(records, row, now):
    client = ILMClient(None)
    result = await client.latest("1001", 10800, now)
    assert client.station_coordinates == (0.01, 0.02)
    assert "latitude" not in result
    row["latitude"] = "NaN"
    await client.latest("1001", 10800, now)
    assert client.station_coordinates is None


async def test_default_does_not_contact_extra_provider(hass, entry, records):
    with patch("custom_components.ilm_eindhoven.weather_aqi.WeatherAQIClient.latest") as request:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        request.assert_not_called()
        assert entry.runtime_data.weather_coordinator is None


async def test_weather_sensor_matches_hacasa_filter(hass, entry, records, aqi_payload, now):
    hass.config_entries.async_update_entry(entry, options={"weather_aqi": True})
    with patch(
        "custom_components.ilm_eindhoven.weather_aqi.WeatherAQIClient.latest",
        return_value=parse_aqi(aqi_payload, now),
    ) as request:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        registry = er.async_get(hass)
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_weather_us_aqi")
        state = hass.states.get(entity_id)
        assert state.attributes["device_class"] == "aqi"
        assert state.attributes["data_type"] == "model"
        assert state.attributes["aqi_standard"] == "US EPA"
        assert state.state == "64.0"
        assert state.attributes.get("unit_of_measurement") is None
        request.assert_awaited_once_with((0.01, 0.02), now)
        diagnostic = await async_get_config_entry_diagnostics(hass, entry)
        assert diagnostic["weather_aqi"]["us_aqi"] == 64
        assert "latitude" not in str(diagnostic)
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()


async def test_aqi_outage_does_not_break_ilm_and_recovers(hass, entry, records, aqi_payload, now):
    hass.config_entries.async_update_entry(entry, options={"weather_aqi": True})
    with patch(
        "custom_components.ilm_eindhoven.weather_aqi.WeatherAQIClient.latest",
        side_effect=ILMError("offline"),
    ) as request:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        registry = er.async_get(hass)
        aqi_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_weather_us_aqi")
        pm_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_pm25")
        assert hass.states.get(aqi_id).state == "unavailable"
        assert float(hass.states.get(pm_id).state) == 33.69
        request.side_effect = None
        request.return_value = parse_aqi(aqi_payload, now)
        await entry.runtime_data.weather_coordinator.async_refresh()
        await hass.async_block_till_done()
        assert float(hass.states.get(aqi_id).state) == 64


async def test_enabling_from_existing_options(hass, entry, records, aqi_payload, now):
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    with patch(
        "custom_components.ilm_eindhoven.weather_aqi.WeatherAQIClient.latest",
        return_value=parse_aqi(aqi_payload, now),
    ):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        await hass.config_entries.options.async_configure(
            result["flow_id"], {"weather_aqi": True, "scan_interval": 900, "max_age": 10800}
        )
        await hass.async_block_till_done()
        assert entry.runtime_data.weather_coordinator is not None
        assert entry.runtime_data.weather_coordinator.last_update_success
