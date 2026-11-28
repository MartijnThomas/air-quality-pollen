"""Small asynchronous client for the public Eindhoven Open Data API."""

from __future__ import annotations

import asyncio
import math
from datetime import datetime, timedelta, timezone
from typing import Any

import aiohttp

from .const import API_URL, POLLUTANTS


class ILMError(Exception):
    """The service could not supply usable data."""


def station_id(value: Any) -> str:
    """Return a canonical positive integer identifier."""
    text = str(value)
    if not text.isascii() or not text.isdecimal() or int(text) < 1:
        raise ILMError("Invalid station identifier")
    return str(int(text))


def timestamp(value: Any) -> datetime:
    """Require an explicitly timezone-aware timestamp."""
    try:
        result = datetime.fromisoformat(value)
        if result.tzinfo is None:
            raise ValueError("Missing timezone")
        return result.astimezone(timezone.utc)
    except (TypeError, ValueError) as err:
        raise ILMError("Invalid measurement timestamp") from err


def number(value: Any) -> float | None:
    """Reject null, booleans, negative, non-numeric and nonfinite data."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) and value >= 0 else None


def measurement(record: dict[str, Any]) -> dict[str, Any]:
    """Normalize one row without borrowing older individual pollutants."""
    try:
        result = {
            "station": station_id(record["location"]),
            "timestamp": timestamp(record["lossetimestamps_timestamp"]),
            **{key: number(record.get(key)) for key in POLLUTANTS},
        }
    except KeyError as err:
        raise ILMError("Unexpected API schema") from err
    return result


class ILMClient:
    """Use the Home Assistant session; never own or close it."""

    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.session = session
        self.station_coordinates: tuple[float, float] | None = None

    async def _records(self, params: dict[str, Any]) -> dict[str, Any]:
        try:
            async with asyncio.timeout(30):
                async with self.session.get(API_URL, params=params) as response:
                    response.raise_for_status()
                    payload = await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise ILMError("Unable to read Eindhoven Open Data") from err
        if (
            not isinstance(payload, dict)
            or not isinstance(payload.get("results"), list)
            or any(not isinstance(row, dict) for row in payload["results"])
        ):
            raise ILMError("Unexpected API schema")
        return payload

    async def stations(self) -> dict[str, dict[str, Any]]:
        """Page through the rolling dataset, including slower stations."""
        found: dict[str, dict[str, Any]] = {}
        for offset in range(0, 10000, 100):
            payload = await self._records(
                {
                    "order_by": "lossetimestamps_timestamp DESC, location ASC",
                    "limit": 100,
                    "offset": offset,
                }
            )
            for row in payload["results"]:
                try:
                    identifier = station_id(row.get("location"))
                    found.setdefault(identifier, row)
                except ILMError:
                    continue
            if len(payload["results"]) < 100:
                return found
        raise ILMError("Station catalogue exceeds pagination limit")

    async def latest(self, station: str, max_age: int, now: datetime) -> dict[str, Any]:
        identifier = station_id(station)
        payload = await self._records(
            {
                "where": f"location = {identifier}",
                "order_by": "lossetimestamps_timestamp DESC",
                "limit": 1,
            }
        )
        if not payload["results"]:
            raise ILMError("Station has no measurements")
        result = measurement(payload["results"][0])
        if result["station"] != identifier:
            raise ILMError("API returned a different station")
        age = now - result["timestamp"]
        if age > timedelta(seconds=max_age) or age < -timedelta(minutes=5):
            raise ILMError("Measurement is stale or in the future")
        if all(result[key] is None for key in POLLUTANTS):
            raise ILMError("Measurement has no valid pollutants")
        self.station_coordinates = None
        record = payload["results"][0]
        try:
            latitude, longitude = float(record["latitude"]), float(record["longitude"])
            if (
                not isinstance(record["latitude"], bool)
                and not isinstance(record["longitude"], bool)
                and -90 <= latitude <= 90
                and -180 <= longitude <= 180
            ):
                self.station_coordinates = (latitude, longitude)
        except KeyError, TypeError, ValueError, OverflowError:
            pass
        return result
