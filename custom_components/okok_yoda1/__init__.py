"""OKOK Yoda1 — waga i wzrost z automatycznym BMI."""
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

DOMAIN = "okok_yoda1"
PLATFORMS = ["sensor"]
CONF_HEIGHT = "height"
CONF_WEIGHT_ENTITY = "weight_entity"


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
