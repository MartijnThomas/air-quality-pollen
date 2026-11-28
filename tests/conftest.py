"""Shared offline fixtures."""

from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.ilm_eindhoven.const import DOMAIN


@pytest.fixture(autouse=True)
def custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def now(freezer):
    instant = datetime(2026, 11, 28, 16, 30, tzinfo=timezone.utc)
    freezer.move_to(instant)
    return instant


@pytest.fixture
def row(now):
    return {
        "location": 1001,
        "lossetimestamps_timestamp": "2026-11-28T16:00:00+00:00",
        "latitude": "0.01",
        "longitude": "0.02",
        "pm1": 29.52,
        "pm25": 33.69,
        "pm10": 35.52,
        "no2": 4.0,
        "ufp": None,
    }


@pytest.fixture
def entry(hass):
    config_entry = MockConfigEntry(
        domain=DOMAIN, title="ILM 1001", unique_id="1001", data={"station": "1001"}
    )
    config_entry.add_to_hass(hass)
    return config_entry


@pytest.fixture
def records(row):
    with patch(
        "custom_components.ilm_eindhoven.api.ILMClient._records",
        new_callable=AsyncMock,
        return_value={"results": [row]},
    ) as mocked:
        yield mocked
