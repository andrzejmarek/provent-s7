"""Expose the four ventilation stages as one Home Assistant fan."""

from math import ceil
from homeassistant.components.fan import FanEntity, FanEntityFeature
from .entity import ProventEntity


class VentilationFan(ProventEntity, FanEntity):
    _attr_speed_count = 4
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED | FanEntityFeature.TURN_ON | FanEntityFeature.TURN_OFF
    )

    @property
    def available(self):
        return super().available and self.coordinator.data.get("gear") is not None

    @property
    def percentage(self):
        gear = self.coordinator.data.get("gear")
        return gear * 25 if gear is not None else None

    @property
    def is_on(self):
        return bool(self.percentage)

    async def async_set_percentage(self, percentage):
        if not 0 <= percentage <= 100:
            raise ValueError("Zakres prędkości: 0–100%")
        await self.coordinator.write_value(4, ceil(percentage / 25))

    async def async_turn_on(self, percentage=None, preset_mode=None, **kwargs):
        await self.async_set_percentage(percentage if percentage is not None else self.percentage or 25)

    async def async_turn_off(self, **kwargs):
        await self.async_set_percentage(0)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([VentilationFan(entry.runtime_data, "fan", None)])
