"""Regionaal Meetnet ILM Eindhoven integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .const import CONF_POLLEN, CONF_WEATHER_AQI, DOMAIN
from .coordinator import ILMCoordinator
from .pollen import PollenCoordinator
from .services import async_register_services
from .weather_aqi import WeatherAQICoordinator

PLATFORMS = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config) -> bool:
    async_register_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    coordinator = ILMCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    if entry.options.get(CONF_WEATHER_AQI, False):
        coordinator.weather_coordinator = WeatherAQICoordinator(hass, entry, coordinator)
        await coordinator.weather_coordinator.async_refresh()
    if entry.options.get(CONF_POLLEN, False):
        coordinator.pollen_coordinator = PollenCoordinator(hass, entry, coordinator)
        await coordinator.pollen_coordinator.async_refresh()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)
