"""Daily model data, meaningful pollen levels and read-only HaCasa export."""

import json
from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, patch
from zoneinfo import ZoneInfo

import aiohttp
import pytest
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from custom_components.ilm_eindhoven.api import ILMError
from custom_components.ilm_eindhoven.const import DOMAIN
from custom_components.ilm_eindhoven.diagnostics import async_get_config_entry_diagnostics
from custom_components.ilm_eindhoven.pollen import SPECIES, PollenClient, parse_pollen, pollen_level


def forecast(now, time_zone="Europe/Amsterdam"):
    zone = ZoneInfo(time_zone)
    day = now.astimezone(zone).date()
    start = datetime.combine(day, datetime.min.time(), zone)
    end = datetime.combine(day + timedelta(days=2), datetime.min.time(), zone)
    instants = list(range(int(start.timestamp()), int(end.timestamp()), 3600))
    return {
        "hourly_units": {
            "time": "unixtime",
            **{f"{species}_pollen": "grains/m³" for species in SPECIES},
        },
        "hourly": {
            "time": instants,
            **{f"{species}_pollen": [10.0] * len(instants) for species in SPECIES},
        },
    }


@pytest.fixture
def pollen_data(now):
    return parse_pollen(forecast(now), now, "Europe/Amsterdam")


@pytest.mark.parametrize(
    "species,moderate,high",
    [
        ("alder", 11, 70),
        ("birch", 11, 70),
        ("grass", 20, 50),
        ("mugwort", 6, 15),
        ("ragweed", 6, 11),
    ],
)
def test_species_specific_boundaries(species, moderate, high):
    assert pollen_level(species, None) is None
    assert pollen_level(species, 0) == 0
    assert pollen_level(species, 0.1) == 1
    assert pollen_level(species, moderate - 0.1) == 1
    assert pollen_level(species, moderate) == 2
    assert pollen_level(species, high - 0.1) == 2
    assert pollen_level(species, high) == 3
    assert pollen_level(species, high * 100) == 3


def test_daily_mean_not_peak(now):
    payload = forecast(now)
    payload["hourly"]["grass_pollen"] = [0.0] * 48
    payload["hourly"]["grass_pollen"][0] = 240.0
    result = parse_pollen(payload, now, "Europe/Amsterdam")
    assert result["species"]["grass"] == {"today": 10.0, "tomorrow": 0.0}


@pytest.mark.parametrize(
    "instant,hours",
    [
        (datetime(2026, 3, 29, 12, tzinfo=timezone.utc), 47),
        (datetime(2026, 10, 25, 12, tzinfo=timezone.utc), 49),
    ],
)
def test_dst_days(instant, hours):
    payload = forecast(instant)
    assert len(payload["hourly"]["time"]) == hours
    assert parse_pollen(payload, instant, "Europe/Amsterdam")["species"]["grass"]["today"] == 10


@pytest.mark.parametrize("change", ["null", "negative", "boolean", "nan", "units", "short_array"])
def test_invalid_species_does_not_become_zero(now, change):
    payload = forecast(now)
    if change == "units":
        payload["hourly_units"]["grass_pollen"] = "index"
    elif change == "short_array":
        payload["hourly"]["grass_pollen"].pop()
    else:
        payload["hourly"]["grass_pollen"][0] = {
            "null": None,
            "negative": -1,
            "boolean": True,
            "nan": float("nan"),
        }[change]
    data = parse_pollen(payload, now, "Europe/Amsterdam")
    assert data["species"]["grass"]["today"] is None
    assert data["species"]["birch"]["today"] == 10


@pytest.mark.parametrize("change", ["duplicate", "gap", "old", "schema", "time_units"])
def test_invalid_forecasts(now, change):
    payload = forecast(now)
    if change == "duplicate":
        payload["hourly"]["time"][1] = payload["hourly"]["time"][0]
    elif change == "gap":
        payload["hourly"]["time"].pop(1)
    elif change == "old":
        payload = forecast(now - timedelta(days=3))
    elif change == "schema":
        payload["hourly"] = []
    else:
        payload["hourly_units"]["time"] = "iso8601"
    with pytest.raises(ILMError):
        parse_pollen(payload, now, "Europe/Amsterdam")


async def test_default_makes_no_pollen_request(hass, entry, records):
    with patch("custom_components.ilm_eindhoven.pollen.PollenClient.latest") as request:
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        request.assert_not_called()


async def pollen_setup(hass, entry, pollen_data):
    hass.config.time_zone = "Europe/Amsterdam"
    hass.config_entries.async_update_entry(entry, options={"pollen": True})
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def test_entities_and_export_uses_renamed_ids(hass, entry, records, pollen_data):
    with patch(
        "custom_components.ilm_eindhoven.pollen.PollenClient.latest", return_value=pollen_data
    ):
        await pollen_setup(hass, entry, pollen_data)
        registry = er.async_get(hass)
        entities = er.async_entries_for_config_entry(registry, entry.entry_id)
        assert len(entities) == 16
        level_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_pollen_grass_level")
        state = hass.states.get(level_id)
        assert float(state.state) == 1
        assert state.attributes["state_tomorrow"] == 1
        assert state.attributes["data_type"] == "model"
        assert state.attributes.get("unit_of_measurement") is None
        raw_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_pollen_grass_concentration")
        assert hass.states.get(raw_id).attributes["unit_of_measurement"] == "grains/m³"
        registry.async_update_entity(level_id, new_entity_id="sensor.custom_grass_pollen")
        await hass.async_block_till_done()
        response = await hass.services.async_call(
            DOMAIN,
            "hacasa_pollen_config",
            {"config_entry_id": entry.entry_id},
            blocking=True,
            return_response=True,
        )
        exported = json.loads(response["configuration"])
        assert list(exported) == ["outPollen"]
        assert len(exported["outPollen"]) == 5
        assert "sensor.custom_grass_pollen" in exported["outPollen"]
        assert raw_id not in exported["outPollen"]
        diagnostic = await async_get_config_entry_diagnostics(hass, entry)
        assert diagnostic["pollen"]["forecast_date"] == pollen_data["date"]
        assert "latitude" not in str(diagnostic)
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()


async def test_missing_tomorrow_not_presented_as_zero(hass, entry, records, pollen_data):
    pollen_data["species"]["grass"]["tomorrow"] = None
    with patch(
        "custom_components.ilm_eindhoven.pollen.PollenClient.latest", return_value=pollen_data
    ):
        await pollen_setup(hass, entry, pollen_data)
        registry = er.async_get(hass)
        level_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_pollen_grass_level")
        raw_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_pollen_grass_concentration")
        assert hass.states.get(level_id).state == "unavailable"
        assert float(hass.states.get(raw_id).state) == 10


async def test_pollen_outage_independent_and_recovers(hass, entry, records, pollen_data):
    with patch(
        "custom_components.ilm_eindhoven.pollen.PollenClient.latest",
        side_effect=ILMError("offline"),
    ) as request:
        await pollen_setup(hass, entry, pollen_data)
        registry = er.async_get(hass)
        level_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_pollen_grass_level")
        pm_id = registry.async_get_entity_id("sensor", DOMAIN, "1001_pm25")
        assert hass.states.get(level_id).state == "unavailable"
        assert float(hass.states.get(pm_id).state) == 33.69
        request.side_effect = None
        request.return_value = pollen_data
        await entry.runtime_data.pollen_coordinator.async_refresh()
        await hass.async_block_till_done()
        assert float(hass.states.get(level_id).state) == 1


async def test_export_requires_enabled_entry(hass, entry, records):
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(
            DOMAIN,
            "hacasa_pollen_config",
            {"config_entry_id": entry.entry_id},
            blocking=True,
            return_response=True,
        )


async def test_request_coordinates_and_failure(now):
    response = MagicMock()
    response.json = AsyncMock(return_value=forecast(now))
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=response)
    context.__aexit__ = AsyncMock(return_value=False)
    session = MagicMock()
    session.get.return_value = context
    client = PollenClient(session, "Europe/Amsterdam")
    await client.latest((0.01, 0.02), now)
    params = session.get.call_args.kwargs["params"]
    assert (params["latitude"], params["longitude"]) == (0.01, 0.02)
    assert len(params["hourly"].split(",")) == 5
    session.get.reset_mock()
    with pytest.raises(ILMError):
        await client.latest(None, now)
    session.get.assert_not_called()
    session.get.side_effect = aiohttp.ClientConnectionError()
    with pytest.raises(ILMError):
        await client.latest((0.01, 0.02), now)
