"""Configure all connections and polling through the Home Assistant UI."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.selector import EntitySelector, EntitySelectorConfig
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .timetable import DAYS
from .client import Client
from .const import DEFAULT_DEVICE_NAME, DEFAULTS, DOMAIN
from .coordinator import ERRORS


class ProventFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1
    MINOR_VERSION = 5

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return TimetableOptions()

    async def form(self, step, user_input, entry=None):
        cfg = {**DEFAULTS, **(entry.data if entry else {}), **(user_input or {})}
        errors = {}
        if user_input is not None:
            cfg["host"] = cfg["host"].strip().lower()
            try:
                client = Client(
                    cfg["host"],
                    cfg["port"],
                    cfg["unit"],
                    cfg["web_port"],
                    async_get_clientsession(self.hass),
                )
                await client.web_state()
            except ERRORS:
                errors["base"] = "cannot_connect"
            else:
                data = {k: cfg[k] for k in ("host", *DEFAULTS)}
                if any(
                    other.entry_id != (entry.entry_id if entry else None)
                    and other.data["host"] == cfg["host"]
                    and other.data["unit"] == cfg["unit"]
                    for other in self._async_current_entries()
                ):
                    return self.async_abort(reason="already_configured")
                if entry:
                    if any(data[k] != entry.data[k] for k in ("host", "port", "unit")):
                        data.update(profiles={}, firmware=None)
                    return self.async_update_reload_and_abort(entry, data_updates=data)
                return self.async_create_entry(
                    title=DEFAULT_DEVICE_NAME, data=data
                )
        schema = {vol.Required("host", default=cfg.get("host", "")): cv.string}
        for key in ("web_port", "port", "unit", "interval"):
            low, high = {"unit": (0, 255), "interval": (5, 3600)}.get(key, (1, 65535))
            schema[vol.Required(key, default=cfg[key])] = vol.All(
                vol.Coerce(int), vol.Range(min=low, max=high)
            )
        return self.async_show_form(
            step_id=step, data_schema=vol.Schema(schema), errors=errors
        )

    async def async_step_user(self, user_input=None):
        return await self.form("user", user_input)

    async def async_step_reconfigure(self, user_input=None):
        return await self.form("reconfigure", user_input, self._get_reconfigure_entry())

class TimetableOptions(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            if user_input.get("enabled") and not user_input.get("schedule"):
                errors["schedule"] = "schedule_required"
            else:
                return self.async_create_entry(data={**{k: self.config_entry.options[k] for k in DAYS if k in self.config_entry.options}, **user_input})
        opts = user_input or self.config_entry.options
        fields = {
            vol.Required("enabled", default=opts.get("enabled", False)): bool,
            vol.Optional("schedule", description={"suggested_value": opts.get("schedule")}):
                EntitySelector(EntitySelectorConfig(domain="schedule")),
        }
        for key, default in (("active_gear", 2), ("idle_gear", 1)):
            fields[vol.Required(key, default=opts.get(key, default))] = vol.In([1, 2, 3, 4])
        legacy = self.config_entry.options.get("internal") and self.config_entry.options.get("enabled")
        return self.async_show_form(
            step_id="init", data_schema=vol.Schema(fields), errors=errors,
            description_placeholders={"legacy": self.hass.config.language == "pl" and
                "Dotychczasowy plan działa do zapisania tych opcji." or
                "The previous plan runs until these options are saved."} if legacy else {"legacy": ""},
        )
