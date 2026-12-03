from homeassistant.components.switch import SwitchEntity
from homeassistant.helpers.entity import EntityCategory
from .entity import Control, ProventEntity


class Airing(Control, SwitchEntity):
    @property
    def is_on(self):
        return self.coordinator.data.get(self.key) == 1

    async def async_turn_on(self, **kwargs):
        await self.coordinator.write_control(self.key, 1)

    async def async_turn_off(self, **kwargs):
        await self.coordinator.write_control(self.key, 0)


class AutoSyncClock(ProventEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self):
        return self.coordinator.entry.data.get("auto_sync_clock", False)

    def set_enabled(self, enabled):
        entry = self.coordinator.entry
        self.hass.config_entries.async_update_entry(entry, data={**entry.data, "auto_sync_clock": enabled})
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs):
        await self.coordinator.sync_clock()
        self.set_enabled(True)

    async def async_turn_off(self, **kwargs):
        self.set_enabled(False)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Airing(entry.runtime_data, "airing", translation_key="airing"),
                        AutoSyncClock(entry.runtime_data, "auto_sync_clock", translation_key="auto_sync_clock")])
