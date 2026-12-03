from homeassistant.components.select import SelectEntity
from .entity import Control, ProventEntity


class Gear(ProventEntity, SelectEntity):
    _attr_options = ["Stop", "1", "2", "3", "4"]

    @property
    def current_option(self):
        gear = self.coordinator.data.get("gear")
        return self.options[gear] if gear is not None else None

    async def async_select_option(self, option):
        await self.coordinator.write_value(4, self.options.index(option))


class Setting(Control, SelectEntity):
    def __init__(self, coord, address, translation_key, options):
        super().__init__(coord, address, translation_key=translation_key)
        self._attr_options = options

    @property
    def current_option(self):
        value = self.coordinator.data.get(self.key)
        return self.options[value] if value is not None else None

    async def async_select_option(self, option):
        await self.coordinator.write_control(self.key, self.options.index(option))


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities([
        Gear(c, "gear", translation_key="gear"),
        Setting(c, 3, "season_selection", ["Lato", "Zima", "Automatyczny"]),
        Setting(c, 5, "control_mode", ["Ręczne", "Automatyczne"]),
        Setting(c, 7, "ventilation_type", ["Tylko wywiew", "Nawiew i wywiew"]),
        Setting(c, 8, "bypass_mode", ["Wyłączony", "Włączony", "Według temperatury"]),
    ])
