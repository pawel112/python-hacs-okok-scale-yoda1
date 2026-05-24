"""Config flow dla OKOK Yoda1."""
from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback

from . import DOMAIN, CONF_HEIGHT, CONF_WEIGHT_ENTITY

DEFAULT_WEIGHT_ENTITY = "sensor.esp_32_waga"


class OkokYoda1ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Konfiguracja integracji."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        errors = {}
        if user_input is not None:
            try:
                height = float(user_input[CONF_HEIGHT])
                if not 0.5 <= height <= 2.5:
                    errors[CONF_HEIGHT] = "invalid_height"
            except (ValueError, TypeError):
                errors[CONF_HEIGHT] = "invalid_height"

            if not errors:
                return self.async_create_entry(
                    title="OKOK Yoda1",
                    data={
                        CONF_WEIGHT_ENTITY: user_input[CONF_WEIGHT_ENTITY],
                        CONF_HEIGHT: float(user_input[CONF_HEIGHT]),
                    },
                )

        schema = vol.Schema({
            vol.Required(CONF_WEIGHT_ENTITY, default=DEFAULT_WEIGHT_ENTITY): str,
            vol.Required(CONF_HEIGHT, default=1.75): vol.Coerce(float),
        })

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return OkokYoda1OptionsFlow(config_entry)


class OkokYoda1OptionsFlow(config_entries.OptionsFlow):
    """Opcje — zmiana wzrostu i encji wagi po instalacji."""

    def __init__(self, config_entry):
        self._entry = config_entry

    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                height = float(user_input[CONF_HEIGHT])
                if not 0.5 <= height <= 2.5:
                    errors[CONF_HEIGHT] = "invalid_height"
            except (ValueError, TypeError):
                errors[CONF_HEIGHT] = "invalid_height"

            if not errors:
                return self.async_create_entry(
                    title="",
                    data={
                        CONF_WEIGHT_ENTITY: user_input[CONF_WEIGHT_ENTITY],
                        CONF_HEIGHT: float(user_input[CONF_HEIGHT]),
                    },
                )

        current = {**self._entry.data, **self._entry.options}
        schema = vol.Schema({
            vol.Required(CONF_WEIGHT_ENTITY, default=current.get(CONF_WEIGHT_ENTITY, DEFAULT_WEIGHT_ENTITY)): str,
            vol.Required(CONF_HEIGHT, default=current.get(CONF_HEIGHT, 1.75)): vol.Coerce(float),
        })

        return self.async_show_form(
            step_id="init",
            data_schema=schema,
            errors=errors,
        )
