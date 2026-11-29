"""Constants for Regionaal Meetnet ILM Eindhoven."""

DOMAIN = "ilm_eindhoven"
CONF_WEATHER_AQI = "weather_aqi"
CONF_POLLEN = "pollen"
CONF_WARNING_SOURCE = "nl_weather_warnings"
AQI_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
NAME = "Regionaal Meetnet ILM Eindhoven"
DATASET = "real-time-fijnstof-monitoring"
API_URL = f"https://data.eindhoven.nl/api/explore/v2.1/catalog/datasets/{DATASET}/records"
DATA_URL = f"https://data.eindhoven.nl/explore/dataset/{DATASET}/"
CONF_STATION = "station"
CONF_INTERVAL = "scan_interval"
CONF_MAX_AGE = "max_age"
DEFAULT_INTERVAL = 900
DEFAULT_MAX_AGE = 10800
POLLUTANTS = ("pm1", "pm25", "pm10", "no2", "ufp")
