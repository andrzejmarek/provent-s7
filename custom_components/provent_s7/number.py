from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.helpers.entity import EntityCategory
from .entity import Control, ProventEntity, add_profiles, profile_labels


class ProfileNumber(ProventEntity, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_unit_of_measurement = "%"
    _attr_native_min_value = 1
    _attr_native_max_value = 99
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coord, address):
        key, labels = profile_labels(address)
        super().__init__(coord, address, translation_key=key)
        self._attr_translation_placeholders = labels

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)

    @property
    def available(self):
        return (
            super().available
            and self.native_value is not None
            and self.coordinator.modes.get(str(self.key)) in ("holding", "confirmed")
        )

    async def async_set_native_value(self, value):
        if not 1 <= value <= 99 or int(value) != value:
            raise ValueError("Zakres nastawy: 1–99%")
        await self.coordinator.write_value(self.key, int(value))


class AiringDuration(Control, NumberEntity):
    _attr_native_unit_of_measurement = "min"
    _attr_native_min_value = 0
    _attr_native_max_value = 99
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)

    async def async_set_native_value(self, value):
        if value != int(value):
            raise ValueError("Podaj całkowitą liczbę minut")
        await self.coordinator.write_control(self.key, int(value))


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([AiringDuration(entry.runtime_data, 6, translation_key="airing_duration")])
    add_profiles(entry, async_add_entities, ProfileNumber, {"holding", "confirmed"})
