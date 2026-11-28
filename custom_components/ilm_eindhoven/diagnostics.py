"""Minimal diagnostics without HA home coordinates or configuration IDs."""

from homeassistant.util import dt as dt_util

from .const import CONF_INTERVAL, DEFAULT_INTERVAL


async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "station": coordinator.station,
        "scan_interval": entry.options.get(CONF_INTERVAL, DEFAULT_INTERVAL),
        "max_age": coordinator.max_age,
        "last_update_success": coordinator.last_update_success,
        "measurement": {
            key: value.isoformat() if key == "timestamp" else value
            for key, value in (data or {}).items()
        },
        "age_seconds": (dt_util.utcnow() - data["timestamp"]).total_seconds() if data else None,
    }
