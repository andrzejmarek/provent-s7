from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.entity import EntityCategory
from .entity import ProventEntity


class Discover(ProventEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.CONFIG

    async def async_press(self):
        await self.coordinator.rediscover()


class SyncClock(ProventEntity, ButtonEntity):
    _attr_entity_category = EntityCategory.CONFIG

    async def async_press(self):
        await self.coordinator.sync_clock()


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(
        [Discover(entry.runtime_data, "discover", translation_key="discover"),
         SyncClock(entry.runtime_data, "sync_clock", translation_key="sync_clock")]
    )
