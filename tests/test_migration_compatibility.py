"""Existing settings survive the dashboard/data split."""


async def test_options_preserve_retired_settings_for_bridge_import(hass, entry):
    hass.config_entries.async_update_entry(
        entry, options={"nl_weather_warnings": "sensor.synthetic_warnings", "pollen": True}
    )
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {"scan_interval": 900, "max_age": 10800}
    )
    assert entry.options["nl_weather_warnings"] == "sensor.synthetic_warnings"
    assert "pollen" not in entry.options
