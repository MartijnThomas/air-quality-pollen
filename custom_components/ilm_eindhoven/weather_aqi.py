"""Optional CAMS model AQI for dashboards that require the US AQI scale."""

import asyncio
import logging
from datetime import datetime, timedelta, timezone

import aiohttp
from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
    UpdateFailed,
)
from homeassistant.util import dt as dt_util

from .api import ILMError, number
from .const import AQI_URL, DOMAIN

_LOGGER = logging.getLogger(__name__)
MODEL_MAX_AGE = timedelta(hours=3)


def parse_aqi(payload, now):
    """Require a current, correctly labelled US AQI rather than a concentration."""
    try:
        current = payload["current"]
        units = payload["current_units"]
        if units["us_aqi"] != "USAQI" or units["time"] != "unixtime":
            raise ILMError("Unexpected AQI units")
        instant = current["time"]
        if isinstance(instant, bool) or not isinstance(instant, (int, float)):
            raise ILMError("Invalid AQI timestamp")
        measured_at = datetime.fromtimestamp(instant, timezone.utc)
        value = number(current["us_aqi"])
        if value is None:
            raise ILMError("Missing valid US AQI")
        if not -timedelta(minutes=5) <= now - measured_at <= MODEL_MAX_AGE:
            raise ILMError("AQI model data is stale or in the future")
        return {"us_aqi": value, "timestamp": measured_at}
    except (KeyError, TypeError, ValueError, OverflowError, OSError) as err:
        raise ILMError("Unexpected AQI schema") from err


class WeatherAQIClient:
    """Query only the public station coordinates; never the HA home location."""

    def __init__(self, session):
        self.session = session

    async def latest(self, coordinates, now):
        if coordinates is None:
            raise ILMError("Selected station has no valid coordinates")
        try:
            async with asyncio.timeout(30):
                async with self.session.get(
                    AQI_URL,
                    params={
                        "latitude": coordinates[0],
                        "longitude": coordinates[1],
                        "current": "us_aqi",
                        "timezone": "GMT",
                        "timeformat": "unixtime",
                        "domains": "cams_europe",
                    },
                ) as response:
                    response.raise_for_status()
                    payload = await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise ILMError("Unable to read Open-Meteo AQI") from err
        return parse_aqi(payload, now)


class WeatherAQICoordinator(DataUpdateCoordinator):
    """Keep optional model outages independent of station measurements."""

    def __init__(self, hass, entry, station_coordinator):
        self.station_coordinator = station_coordinator
        self.station = station_coordinator.station
        self.client = WeatherAQIClient(async_get_clientsession(hass))
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{self.station}_weather_aqi",
            update_interval=timedelta(hours=1),
        )

    async def _async_update_data(self):
        try:
            return await self.client.latest(
                self.station_coordinator.client.station_coordinates, dt_util.utcnow()
            )
        except ILMError as err:
            raise UpdateFailed(str(err)) from err


class WeatherAQISensor(CoordinatorEntity, SensorEntity):
    """A real US AQI model value with explicit provenance."""

    _attr_has_entity_name = True
    _attr_translation_key = "weather_aqi"
    _attr_device_class = SensorDeviceClass.AQI
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_attribution = "Open-Meteo / CAMS ENSEMBLE, CC BY 4.0"
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator):
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.station}_weather_us_aqi"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.station}_weather")},
            name=f"ILM {coordinator.station} Weerinfo",
            manufacturer="Open-Meteo / CAMS",
            model="CAMS Europe model",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://open-meteo.com/en/docs/air-quality-api",
            via_device=(DOMAIN, coordinator.station),
        )

    @property
    def available(self):
        return (
            super().available
            and self.coordinator.data is not None
            and -timedelta(minutes=5)
            <= dt_util.utcnow() - self.coordinator.data["timestamp"]
            <= MODEL_MAX_AGE
        )

    @property
    def native_value(self):
        return self.coordinator.data["us_aqi"] if self.coordinator.data else None

    @property
    def extra_state_attributes(self):
        return {
            "aqi_standard": "US EPA",
            "data_source": "Open-Meteo / CAMS Europe",
            "data_type": "model",
            "model_time": self.coordinator.data["timestamp"].isoformat()
            if self.coordinator.data
            else None,
        }
