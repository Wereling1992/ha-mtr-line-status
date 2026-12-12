"""Config flow for MTR Line Status."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN


class MTRConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for MTR Line Status."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        # Abort immediately if already configured (before showing the form)
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        if user_input is not None:
            scan_interval = user_input.get("scan_interval", DEFAULT_SCAN_INTERVAL)
            return self.async_create_entry(
                title="MTR Line Status",
                data={},
                options={"scan_interval": scan_interval},
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        "scan_interval",
                        default=DEFAULT_SCAN_INTERVAL,
                    ): vol.All(vol.Coerce(int), vol.Range(min=30, max=600)),
                }
            ),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return MTROptionsFlowHandler(config_entry)


class MTROptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options; a config entry update listener reloads the entry."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Keep the entry from the options flow factory.

        ``OptionsFlow.config_entry`` only exists from Home Assistant 2024.4
        onwards, while this integration supports 2024.3.
        """
        super().__init__()
        self._entry = config_entry

    @property
    def _options_entry(self) -> config_entries.ConfigEntry:
        """Return the config entry on every supported Home Assistant release."""
        if self._entry is not None:
            return self._entry
        return self.config_entry  # type: ignore[attr-defined, no-any-return]

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        "scan_interval",
                        default=self._options_entry.options.get(
                            "scan_interval", DEFAULT_SCAN_INTERVAL
                        ),
                    ): vol.All(vol.Coerce(int), vol.Range(min=30, max=600)),
                }
            ),
        )
