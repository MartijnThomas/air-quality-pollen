"""Validate schema, pagination, single-station queries and failures."""

from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from custom_components.ilm_eindhoven.api import (
    ILMClient,
    ILMError,
    measurement,
    number,
    station_id,
    timestamp,
)


@pytest.mark.parametrize("value", [None, True, "12", -1, float("nan"), float("inf")])
def test_invalid_number(value):
    assert number(value) is None


def test_zero_and_decimal():
    assert number(0) == 0
    assert number(12.5) == 12.5


@pytest.mark.parametrize("value", ["1001 OR 1=1", "0", "-1", "5.3", True, None, "５３０"])
def test_invalid_station(value):
    with pytest.raises(ILMError):
        station_id(value)


def test_timestamp_schema():
    for value in [None, "bad", "2026-11-28T16:00:00"]:
        with pytest.raises(ILMError):
            timestamp(value)
    with pytest.raises(ILMError):
        measurement({"location": 1001})


async def test_latest_query(records, now):
    result = await ILMClient(None).latest("01001", 10800, now)
    assert result["pm25"] == 33.69
    assert result["ufp"] is None
    assert records.call_args.args[0] == {
        "where": "location = 1001",
        "order_by": "lossetimestamps_timestamp DESC",
        "limit": 1,
    }


@pytest.mark.parametrize(
    "change", ["stale", "future", "empty", "wrong_station", "missing", "no_pollutants"]
)
async def test_bad_latest(records, row, now, change):
    if change in ("stale", "future"):
        row["lossetimestamps_timestamp"] = (
            now + timedelta(hours=-4 if change == "stale" else 1)
        ).isoformat()
    elif change == "empty":
        records.return_value = {"results": []}
    elif change == "wrong_station":
        row["location"] = 1002
    elif change == "missing":
        del row["lossetimestamps_timestamp"]
    else:
        for key in ("pm1", "pm25", "pm10", "no2", "ufp"):
            row[key] = None
    with pytest.raises(ILMError):
        await ILMClient(None).latest("1001", 10800, now)


async def test_pagination(records, row):
    records.side_effect = [{"results": [row] * 100}, {"results": [{**row, "location": 1002}]}]
    assert set(await ILMClient(None).stations()) == {"1002", "1001"}
    assert records.call_args.args[0]["offset"] == 100


@pytest.mark.parametrize("payload", [{}, [], {"results": [None]}])
async def test_invalid_response(payload):
    response = MagicMock()
    response.json = AsyncMock(return_value=payload)
    context = MagicMock()
    context.__aenter__ = AsyncMock(return_value=response)
    context.__aexit__ = AsyncMock(return_value=False)
    session = MagicMock()
    session.get.return_value = context
    with pytest.raises(ILMError):
        await ILMClient(session)._records({})


@pytest.mark.parametrize(
    "failure",
    [
        TimeoutError(),
        aiohttp.ClientConnectionError(),
        aiohttp.ClientResponseError(MagicMock(), (), status=429),
        ValueError("JSON"),
    ],
)
async def test_transport_failure(failure):
    session = MagicMock()
    session.get.side_effect = failure
    with pytest.raises(ILMError):
        await ILMClient(session)._records({})
