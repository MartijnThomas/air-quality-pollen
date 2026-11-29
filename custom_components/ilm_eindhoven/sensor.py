"""Pollutant sensors grouped under a single public monitoring station."""

from datetime import timedelta

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, UnitOfDensity
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import CONF_WARNING_SOURCE, DATA_URL, DOMAIN
from .pollen import SPECIES, PollenSensor
from .warnings import NLWeatherWarningSensor
from .weather_aqi import WeatherAQISensor

SENSORS = (
    SensorEntityDescription(key="pm1", name="PM1", device_class=SensorDeviceClass.PM1),
    SensorEntityDescription(key="pm25", name="PM2.5", device_class=SensorDeviceClass.PM25),
    SensorEntityDescription(key="pm10", name="PM10", device_class=SensorDeviceClass.PM10),
    SensorEntityDescription(key="no2", name="NO₂", device_class=SensorDeviceClass.NITROGEN_DIOXIDE),
    SensorEntityDescription(key="ufp", name="UFP", icon="mdi:blur"),
    SensorEntityDescription(
        key="timestamp",
        translation_key="measurement_time",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(ILMSensor(entry.runtime_data, description) for description in SENSORS)
    if source := entry.options.get(CONF_WARNING_SOURCE):
        async_add_entities([NLWeatherWarningSensor(entry, source)])
    if entry.runtime_data.weather_coordinator is not None:
        async_add_entities([WeatherAQISensor(entry.runtime_data.weather_coordinator)])
    if entry.runtime_data.pollen_coordinator is not None:
        async_add_entities(
            PollenSensor(entry.runtime_data.pollen_coordinator, species, level)
            for species in SPECIES
            for level in (False, True)
        )


class ILMSensor(CoordinatorEntity, SensorEntity):
    """Represent one field from the latest row; null is never zero."""

    _attr_has_entity_name = True
    _attr_attribution = "Data: TNO / Gemeente Eindhoven, CC BY-SA 4.0"

    def __init__(self, coordinator, description):
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.station}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.station)},
            name=f"ILM {coordinator.station}",
            manufacturer="Regionaal Meetnet ILM / TNO",
            model="ILM2.0 openbaar meetstation",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=DATA_URL,
        )
        if description.key != "timestamp":
            self._attr_native_unit_of_measurement = (
                "particles/cm³"
                if description.key == "ufp"
                else UnitOfDensity.MICROGRAMS_PER_CUBIC_METER
            )
            self._attr_state_class = SensorStateClass.MEASUREMENT

    @property
    def available(self):
        if not super().available or not self.coordinator.data:
            return False
        age = dt_util.utcnow() - self.coordinator.data["timestamp"]
        return (
            -timedelta(minutes=5) <= age <= timedelta(seconds=self.coordinator.max_age)
            and self.coordinator.data.get(self.entity_description.key) is not None
        )

    @property
    def native_value(self):
        return self.coordinator.data.get(self.entity_description.key)
