"""Config flow for the Neverdark integration."""

import logging
from typing import Any

import voluptuous as vol
from aioneverdark import FireplaceInfo, NeverdarkApiError, NeverdarkClient
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_IP_ADDRESS

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class NeverdarkConfigFlowHandler(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Neverdark."""

    VERSION = 1
    MINOR_VERSION = 0

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""

        errors: dict[str, str] = {}
        if user_input is not None:
            ndc = NeverdarkClient(user_input[CONF_IP_ADDRESS])
            try:
                info: FireplaceInfo = await ndc.get_info()
            except NeverdarkApiError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(info.dev_id)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=info.model,
                    data=user_input,
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_IP_ADDRESS): str}),
            errors=errors,
        )
