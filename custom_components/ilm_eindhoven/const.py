"""Constants for Regionaal Meetnet ILM Eindhoven."""

DOMAIN = "ilm_eindhoven"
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
