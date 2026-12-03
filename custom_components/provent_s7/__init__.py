"""PRO-VENT S7 integration."""

from homeassistant.helpers import device_registry as dr

from .const import DEFAULT_DEVICE_NAME, DOMAIN
from .timetable import setup_timetable
from .coordinator import Coordinator

PLATFORMS = ["sensor", "binary_sensor", "number", "select", "button", "fan", "switch"]


async def async_migrate_entry(hass, entry):
    if entry.version != 1:
        return False
    if entry.minor_version == 1:
        data = dict(entry.data)
        if data.get("interval") == 30:
            data["interval"] = 5
        hass.config_entries.async_update_entry(entry, data=data, minor_version=2)
    if entry.minor_version == 2:
        title = entry.title
        if title == f"PRO-VENT S7 · {entry.data['host']}":
            title = f"PRO-VENT Mistral (S7) · {entry.data['host']}"
        hass.config_entries.async_update_entry(entry, title=title, minor_version=3)
    if entry.minor_version == 3:
        title = entry.title
        if title == f"PRO-VENT Mistral (S7) · {entry.data['host']}":
            title = "Mistral S7"
        hass.config_entries.async_update_entry(entry, title=title, minor_version=4)
    if entry.minor_version == 4:
        registry = dr.async_get(hass)
        device = registry.async_get_device(identifiers={(DOMAIN, entry.entry_id)})
        title = entry.title
        if title == "Mistral S7":
            title = DEFAULT_DEVICE_NAME
        elif device and device.serial_number and title == f"Mistral S7 ({device.serial_number})":
            title = f"{DEFAULT_DEVICE_NAME} ({device.serial_number})"
        if device and device.model == "RC7 Easy (S7)":
            registry.async_update_device(device.id, model=None)
        hass.config_entries.async_update_entry(entry, title=title, minor_version=5)
    return True


async def async_setup_entry(hass, entry):
    coordinator = Coordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    if coordinator.serial_number and entry.title in (DEFAULT_DEVICE_NAME, f"Mistral S7 ({coordinator.serial_number})"):
        hass.config_entries.async_update_entry(entry, title=f"{DEFAULT_DEVICE_NAME} ({coordinator.serial_number})")
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    setup_timetable(hass, entry)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
