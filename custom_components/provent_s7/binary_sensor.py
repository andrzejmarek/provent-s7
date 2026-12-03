from homeassistant.components.binary_sensor import BinarySensorEntity
from .entity import ProventEntity


class Flag(ProventEntity, BinarySensorEntity):
    @property
    def is_on(self):
        return self.coordinator.data.get(self.key)

    @property
    def available(self):
        return super().available and self.is_on is not None


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    async_add_entities(
        [Flag(c, "bypass", translation_key="bypass"), Flag(c, "defrost", translation_key="defrost")]
    )
