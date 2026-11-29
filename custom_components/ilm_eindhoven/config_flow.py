"""User interface station selection and polling options."""

import math
from datetime import timedelta

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util import dt as dt_util

from .api import ILMClient, ILMError, measurement, station_id
from .const import (
    CONF_INTERVAL,
    CONF_MAX_AGE,
    CONF_POLLEN,
    CONF_STATION,
    CONF_WARNING_SOURCE,
    CONF_WEATHER_AQI,
    DEFAULT_INTERVAL,
    DEFAULT_MAX_AGE,
    DOMAIN,
    POLLUTANTS,
)


def station_distance(row, home_latitude, home_longitude):
    """Calculate great-circle metres; missing GPS remains selectable."""
    try:
        latitude, longitude = float(row["latitude"]), float(row["longitude"])
        if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
            return math.inf
        station_lat, station_lon, home_lat, home_lon = map(
            math.radians, (latitude, longitude, home_latitude, home_longitude)
        )
        value = (
            math.sin((station_lat - home_lat) / 2) ** 2
            + math.cos(station_lat)
            * math.cos(home_lat)
            * math.sin((station_lon - home_lon) / 2) ** 2
        )
        return 6371000 * 2 * math.asin(math.sqrt(min(1, value)))
    except KeyError, TypeError, ValueError:
        return math.inf


def station_current(row):
    """Recommend only recent rows with at least one valid pollutant."""
    try:
        data = measurement(row)
    except ILMError:
        return False
    age = dt_util.utcnow() - data["timestamp"]
    return -timedelta(minutes=5) <= age <= timedelta(seconds=DEFAULT_MAX_AGE) and any(
        data[key] is not None for key in POLLUTANTS
    )


class ILMConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Create one entry per fixed station."""

    VERSION = 1

    def __init__(self):
        self._stations = None

    async def async_step_user(self, user_input=None):
        errors = {}
        client = ILMClient(async_get_clientsession(self.hass))
        if user_input is not None:
            try:
                station = station_id(user_input[CONF_STATION])
                await self.async_set_unique_id(station)
                self._abort_if_unique_id_configured()
                await client.latest(station, DEFAULT_MAX_AGE, dt_util.utcnow())
            except ILMError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(title=f"ILM {station}", data={CONF_STATION: station})
        if self._stations is None:
            try:
                self._stations = await client.stations()
            except ILMError:
                errors["base"] = "cannot_connect"
        stations = self._stations or {}
        distances = {
            identifier: station_distance(row, self.hass.config.latitude, self.hass.config.longitude)
            for identifier, row in stations.items()
        }
        ordered = sorted(
            stations,
            key=lambda identifier: (
                not station_current(stations[identifier]),
                distances[identifier],
                int(identifier),
            ),
        )
        choices = {
            identifier: f"ILM {identifier}"
            + (
                f" ({distances[identifier] / 1000:.1f} km)"
                if math.isfinite(distances[identifier])
                else ""
            )
            for identifier in ordered
        }
        field = vol.In(choices) if choices else str
        default = user_input[CONF_STATION] if user_input else (ordered[0] if ordered else "")
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_STATION, default=default): field}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return ILMOptionsFlow()


class ILMOptionsFlow(config_entries.OptionsFlow):
    """Adjust polling and freshness; changing station means adding a new entry."""

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        warning_sources = {"": "—"}
        registry = er.async_get(self.hass)
        for state in self.hass.states.async_all("sensor"):
            entity = registry.async_get(state.entity_id)
            if "alerts" in state.attributes or (
                entity is not None
                and entity.platform == "nl_weather"
                and entity.translation_key == "weather_alert"
            ):
                warning_sources[state.entity_id] = state.name
        current = self.config_entry.options.get(CONF_WARNING_SOURCE, "")
        if current:
            warning_sources.setdefault(current, current)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_WARNING_SOURCE, default=current): vol.In(warning_sources),
                    vol.Optional(
                        CONF_WEATHER_AQI,
                        default=self.config_entry.options.get(CONF_WEATHER_AQI, False),
                    ): bool,
                    vol.Optional(
                        CONF_POLLEN, default=self.config_entry.options.get(CONF_POLLEN, False)
                    ): bool,
                    vol.Required(
                        CONF_INTERVAL,
                        default=self.config_entry.options.get(CONF_INTERVAL, DEFAULT_INTERVAL),
                    ): vol.All(vol.Coerce(int), vol.Range(min=300, max=3600)),
                    vol.Required(
                        CONF_MAX_AGE,
                        default=self.config_entry.options.get(CONF_MAX_AGE, DEFAULT_MAX_AGE),
                    ): vol.All(vol.Coerce(int), vol.Range(min=3600, max=86400)),
                }
            ),
        )
