"""CAMS pollen concentration forecasts, independent of any dashboard."""

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import aiohttp
from homeassistant.components.sensor import SensorEntity, SensorStateClass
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
SPECIES = ("alder", "birch", "grass", "mugwort", "ragweed")


def parse_pollen(payload, now, time_zone):
    """Require complete local calendar days, including 23/25-hour DST days."""
    local_zone = ZoneInfo(time_zone)
    today = now.astimezone(local_zone).date()
    try:
        hourly, units = payload["hourly"], payload["hourly_units"]
        if not isinstance(hourly, dict) or not isinstance(units, dict):
            raise ILMError("Invalid pollen forecast containers")
        instants = hourly["time"]
        if units["time"] != "unixtime" or not isinstance(instants, list):
            raise ILMError("Unexpected pollen time units")
        if any(
            isinstance(value, bool) or not isinstance(value, (int, float)) for value in instants
        ):
            raise ILMError("Invalid pollen timestamps")
        if any(later - earlier != 3600 for earlier, later in zip(instants, instants[1:])):
            raise ILMError("Pollen forecast has missing or duplicate hours")
        local_days = [
            datetime.fromtimestamp(value, timezone.utc).astimezone(local_zone).date()
            for value in instants
        ]
        if today not in local_days:
            raise ILMError("Pollen forecast does not cover today")
        result = {"timestamp": now, "date": today.isoformat(), "species": {}}
        for species in SPECIES:
            key = f"{species}_pollen"
            values = hourly.get(key)
            daily = []
            for offset in (0, 1):
                day = today + timedelta(days=offset)
                start = datetime.combine(day, datetime.min.time(), local_zone)
                end = datetime.combine(day + timedelta(days=1), datetime.min.time(), local_zone)
                expected = list(range(int(start.timestamp()), int(end.timestamp()), 3600))
                indices = [index for index, local_day in enumerate(local_days) if local_day == day]
                valid = (
                    units.get(key) == "grains/m³"
                    and isinstance(values, list)
                    and len(values) == len(instants)
                    and [instants[index] for index in indices] == expected
                )
                numbers = [number(values[index]) for index in indices] if valid else []
                daily.append(
                    sum(numbers) / len(numbers)
                    if numbers and all(value is not None for value in numbers)
                    else None
                )
            result["species"][species] = {"today": daily[0], "tomorrow": daily[1]}
        return result
    except (KeyError, TypeError, ValueError, OverflowError, OSError) as err:
        raise ILMError("Unexpected pollen forecast schema") from err


class PollenClient:
    """Use public station coordinates and a local calendar timezone."""

    def __init__(self, session, time_zone):
        self.session = session
        self.time_zone = time_zone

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
                        "hourly": ",".join(f"{species}_pollen" for species in SPECIES),
                        "timezone": self.time_zone,
                        "timeformat": "unixtime",
                        "forecast_days": 3,
                        "domains": "cams_europe",
                    },
                ) as response:
                    response.raise_for_status()
                    payload = await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise ILMError("Unable to read Open-Meteo pollen") from err
        return parse_pollen(payload, now, self.time_zone)


class PollenCoordinator(DataUpdateCoordinator):
    """Keep pollen failures independent of ILM and AQI."""

    def __init__(self, hass, entry, station_coordinator):
        self.station_coordinator = station_coordinator
        self.station = station_coordinator.station
        self.time_zone = hass.config.time_zone
        self.client = PollenClient(async_get_clientsession(hass), self.time_zone)
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{self.station}_pollen",
            update_interval=timedelta(hours=1),
        )

    async def _async_update_data(self):
        try:
            return await self.client.latest(
                self.station_coordinator.client.station_coordinates, dt_util.utcnow()
            )
        except ILMError as err:
            raise UpdateFailed(str(err)) from err


class PollenSensor(CoordinatorEntity, SensorEntity):
    """Expose daily mean pollen concentrations with source metadata."""

    _attr_has_entity_name = True
    _attr_attribution = "Open-Meteo / CAMS ENSEMBLE, CC BY 4.0"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_icon = "mdi:flower-pollen"

    def __init__(self, coordinator, species):
        super().__init__(coordinator)
        self.species = species
        suffix = "concentration"
        self._attr_translation_key = f"pollen_{species}_{suffix}"
        self._attr_unique_id = f"{coordinator.station}_pollen_{species}_{suffix}"
        self._attr_native_unit_of_measurement = "grains/m³"
        self._attr_suggested_display_precision = 2
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{coordinator.station}_weather")},
            name=f"Regio {coordinator.station} Modeldata",
            manufacturer="Open-Meteo / CAMS",
            model="CAMS Europe model",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://open-meteo.com/en/docs/air-quality-api",
            via_device=(DOMAIN, coordinator.station),
        )

    @property
    def available(self):
        if not super().available or not self.coordinator.data:
            return False
        data = self.coordinator.data
        age = dt_util.utcnow() - data["timestamp"]
        day = dt_util.utcnow().astimezone(ZoneInfo(self.coordinator.time_zone)).date().isoformat()
        values = data["species"][self.species]
        return (
            timedelta(0) <= age <= timedelta(hours=3)
            and data["date"] == day
            and values["today"] is not None
        )

    @property
    def native_value(self):
        if not self.coordinator.data:
            return None
        value = self.coordinator.data["species"][self.species]["today"]
        return value

    @property
    def extra_state_attributes(self):
        data = self.coordinator.data
        values = data["species"][self.species] if data else {"today": None, "tomorrow": None}
        return {
            "data_source": "Open-Meteo / CAMS Europe",
            "data_type": "model",
            "pollen_species": self.species,
            "forecast_date": data["date"] if data else None,
            "aggregation": "local calendar day mean",
            "concentration_tomorrow": values["tomorrow"],
        }
