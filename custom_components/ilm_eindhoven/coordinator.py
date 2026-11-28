"""One request per station per polling cycle."""

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .api import ILMClient, ILMError
from .const import (
    CONF_INTERVAL,
    CONF_MAX_AGE,
    CONF_STATION,
    DEFAULT_INTERVAL,
    DEFAULT_MAX_AGE,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


class ILMCoordinator(DataUpdateCoordinator):
    """Fetch current data; stale and failed requests make entities unavailable."""

    def __init__(self, hass: HomeAssistant, entry) -> None:
        self.station = entry.data[CONF_STATION]
        self.max_age = entry.options.get(CONF_MAX_AGE, DEFAULT_MAX_AGE)
        self.client = ILMClient(async_get_clientsession(hass))
        self.weather_coordinator = None
        self.pollen_coordinator = None
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{self.station}",
            update_interval=timedelta(seconds=entry.options.get(CONF_INTERVAL, DEFAULT_INTERVAL)),
        )

    async def _async_update_data(self):
        try:
            return await self.client.latest(self.station, self.max_age, dt_util.utcnow())
        except ILMError as err:
            raise UpdateFailed(str(err)) from err
