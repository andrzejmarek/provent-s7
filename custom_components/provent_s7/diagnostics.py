"""Export capability and communication diagnostics without network identifiers."""

async def async_get_config_entry_diagnostics(hass, entry):
    coordinator = entry.runtime_data
    return {
        "firmware": entry.data.get("firmware"),
        "web_interval_seconds": entry.data["interval"],
        "web_poll_ok": coordinator.last_update_success,
        "web_fields": sorted(coordinator.web.get("web_fields", {})),
        "modbus_inventory_ok": coordinator.inventory_error is None,
        "modbus_readable": sorted(coordinator.inventory),
        "modbus_unsupported": sorted(coordinator.unsupported),
        "fan_profiles": dict(coordinator.modes),
        "fan_output_readable": sorted(coordinator.airflow),
        "fan_output_unsupported_addresses": sorted(coordinator.airflow_unsupported),
    }
