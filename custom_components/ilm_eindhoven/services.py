"""Export actual pollen entity IDs for the HaCasa fork's config import."""

import json

import voluptuous as vol
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .const import CONF_POLLEN, CONF_STATION, DOMAIN
from .pollen import SPECIES


def async_register_services(hass):
    """Register a read-only response action; never change dashboard settings."""

    async def export_config(call):
        entry = hass.config_entries.async_get_entry(call.data["config_entry_id"])
        if entry is None or entry.domain != DOMAIN or not entry.options.get(CONF_POLLEN, False):
            raise HomeAssistantError("Choose an ILM entry with pollen enabled")
        registry = er.async_get(hass)
        entities = []
        for species in SPECIES:
            entity_id = registry.async_get_entity_id(
                "sensor", DOMAIN, f"{entry.data[CONF_STATION]}_pollen_{species}_level"
            )
            entity = registry.async_get(entity_id) if entity_id else None
            if entity is not None and entity.disabled_by is None:
                entities.append(entity_id)
        if not entities:
            raise HomeAssistantError("Pollen entities are not registered yet")
        return {"configuration": json.dumps({"outPollen": entities}, indent=2)}

    hass.services.async_register(
        DOMAIN,
        "hacasa_pollen_config",
        export_config,
        schema=vol.Schema({vol.Required("config_entry_id"): str}),
        supports_response=SupportsResponse.ONLY,
    )
