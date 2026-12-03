from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from yarl import URL


class ProventEntity(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, key, name=None, *, translation_key=None):
        super().__init__(coordinator)
        self.key = key
        entry = coordinator.entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        if translation_key:
            self._attr_translation_key = translation_key
        else:
            self._attr_name = name
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            configuration_url=str(URL.build(scheme="http", host=entry.data["host"], port=entry.data["web_port"])),
            manufacturer="PRO-VENT",
            serial_number=coordinator.serial_number,
            sw_version=entry.data.get("firmware"),
        )


def profile_labels(address):
    return ("supply_profile" if address % 2 else "extract_profile"), {
        "table": "1" if address < 41 else "2",
        "gear": str((address - 33) % 8 // 2 + 1),
    }


def add_profiles(entry, add, factory, modes):
    coordinator = entry.runtime_data
    added = set()

    def update():
        for key, mode in coordinator.modes.items():
            address = int(key)
            if mode in modes and address not in added:
                added.add(address)
                add([factory(coordinator, address)])

    update()
    entry.async_on_unload(coordinator.async_add_listener(update))


class Control(ProventEntity):
    @property
    def available(self):
        return super().available and self.key in self.coordinator.data
