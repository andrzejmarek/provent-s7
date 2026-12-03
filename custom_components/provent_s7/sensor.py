from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import MATCH_ALL, UnitOfTemperature
from homeassistant.helpers.entity import EntityCategory
from .registers import REGISTERS, decode_register
from .client import CHANNELS
from .entity import ProventEntity, add_profiles, profile_labels


class Reading(ProventEntity, SensorEntity):
    @property
    def native_value(self):
        return self.coordinator.data.get(self.key)

    @property
    def available(self):
        return super().available and self.native_value is not None


class Temperature(Reading):
    def __init__(self, coord, label):
        super().__init__(coord, label, translation_key="temperature_channel")
        self._attr_translation_placeholders = {"channel": label}

    @property
    def extra_state_attributes(self):
        roles = {"T1(B)": "czerpnia", "T2(A)": "wywiew"}
        if self.key in roles:
            return {"funkcja_wg_instrukcji_cloud_connect": roles[self.key],
                    "potwierdzono_w_tej_centrali": False}
        return {}
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_state_class = SensorStateClass.MEASUREMENT


class ProfileReading(Reading):
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coord, address):
        key, labels = profile_labels(address)
        super().__init__(coord, address, translation_key=key)
        self._attr_translation_placeholders = labels

    @property
    def available(self):
        return super().available and self.coordinator.modes.get(str(self.key)) in (
            "input",
            "readonly",
        )


class ProfileStatus(ProventEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        if self.coordinator.modbus_error:
            return "Błąd połączenia lub odczytu"
        return f"Obsługiwane nastawy: {sum(v in ('input', 'holding', 'readonly', 'confirmed') for v in self.coordinator.modes.values())}/16"

    @property
    def extra_state_attributes(self):
        return {
            "rejestry": self.coordinator.modes,
            "ostatni_blad": self.coordinator.modbus_error,
        }


class WebFields(ProventEntity, SensorEntity):
    _unrecorded_attributes = frozenset({MATCH_ALL})
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        return len(self.coordinator.data["web_fields"])

    @property
    def extra_state_attributes(self):
        return self.coordinator.data["web_fields"]


class RegisterInventory(ProventEntity, SensorEntity):
    _unrecorded_attributes = frozenset({MATCH_ALL})
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        return len(self.coordinator.inventory)

    @property
    def extra_state_attributes(self):
        c = self.coordinator
        return {"liczba_pozycji_mapy": len(REGISTERS),
                "odrzucone_adresy": sorted(c.unsupported),
                "blad_odczytu": c.inventory_error,
                "tablice_procentowe": c.modes,
                "odczyty": c.inventory}


class ActiveAlarms(ProventEntity, SensorEntity):
    @property
    def available(self):
        return super().available and all(key in self.coordinator.inventory for key in ("IR101", "IR102"))

    @property
    def native_value(self):
        if not self.available:
            return None
        values = self.coordinator.inventory
        return sum(values[key][0].bit_count() for key in ("IR101", "IR102"))

    @property
    def extra_state_attributes(self):
        values = self.coordinator.inventory
        return {"komunikaty": [row[3] for row in REGISTERS if row[0] == "BI"
                and 120 <= row[1] <= 142 and values.get(f"BI{row[1]}") == [1]]}


class RegisterReading(ProventEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coord, row):
        table, addr, _, name, _, _, _ = row
        key = f"{table}{addr}"
        super().__init__(coord, key, f"{key} · {name}", translation_key="emergency_stop" if key == "IR110" else None)
        self._attr_entity_registry_enabled_default = key == "IR110"
        self.row = row

    @property
    def native_value(self):
        words = self.coordinator.inventory.get(self.key)
        return decode_register(self.row, words) if words else None

    @property
    def available(self):
        return super().available and self.native_value is not None

    @property
    def extra_state_attributes(self):
        return {"odczyt_surowy": self.coordinator.inventory.get(self.key), "jednostka": self.row[-1]}


async def async_setup_entry(hass, entry, async_add_entities):
    c = entry.runtime_data
    days = Reading(c, "filter_days", translation_key="filter_days")
    days._attr_native_unit_of_measurement = "d"
    preset = Reading(c, "airing_preset", translation_key="airing_preset")
    remaining = Reading(c, "airing_remaining", translation_key="airing_remaining")
    for minutes in (preset, remaining):
        minutes._attr_native_unit_of_measurement = "min"
        minutes._attr_device_class = SensorDeviceClass.DURATION
    async_add_entities(
        [
            days,
            ActiveAlarms(c, "active_alarms", translation_key="active_alarms"),
            WebFields(c, "web_fields", translation_key="web_fields"),
            RegisterInventory(c, "register_inventory", translation_key="register_inventory"),
            preset,
            remaining,
            Reading(c, "season", translation_key="season"),
            Reading(c, "gear", translation_key="gear"),
            Reading(c, "mode", translation_key="mode"),
            ProfileStatus(c, "profiles", translation_key="profiles"),
            *[Temperature(c, label) for label in CHANNELS],
        ]
    )
    add_profiles(entry, async_add_entities, ProfileReading, {"input", "readonly"})

    added = set()

    def add_readable():
        entities = []
        for key in ("supply_output", "extract_output"):
            if key in c.airflow and key not in added:
                sensor = Reading(c, key, translation_key=key)
                sensor._attr_native_unit_of_measurement = "%"
                sensor._attr_state_class = SensorStateClass.MEASUREMENT
                entities.append(sensor)
                added.add(key)
        for row in REGISTERS:
            key = f"{row[0]}{row[1]}"
            if key in c.inventory and key not in added:
                entities.append(RegisterReading(c, row))
                added.add(key)
        if entities:
            async_add_entities(entities)

    add_readable()
    entry.async_on_unload(c.async_add_listener(add_readable))
