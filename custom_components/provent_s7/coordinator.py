"""One shared poll and one serialized request queue per air handler."""

import asyncio
import logging
from datetime import timedelta
from time import monotonic

from aiohttp import ClientError
from modbus_connection import ModbusTcpParams
from homeassistant.components.modbus import async_get_unit
from homeassistant.util import dt as dt_util
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import Client, DeviceError, ModbusError
from .registers import read_registers
from .const import CONTROL_MAX, DOMAIN

_LOGGER = logging.getLogger(__name__)
ERRORS = (OSError, EOFError, ClientError, ValueError, DeviceError)


class Coordinator(DataUpdateCoordinator):
    def __init__(self, hass, entry):
        cfg = entry.data
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(seconds=cfg["interval"]),
        )
        self.entry = entry
        self.client = Client(
            cfg["host"],
            cfg["web_port"],
            async_get_clientsession(hass),
            async_get_unit(hass, entry, ModbusTcpParams(host=cfg["host"], port=cfg["port"]), cfg["unit"]),
        )
        self.lock = asyncio.Lock()
        self.modes = dict(cfg.get("profiles", {}))
        self.percent = {}
        self.airflow_unsupported = set()
        self.airflow = {}
        self.modbus_error = None
        self.next_profiles = 0
        self.controls = {}
        self.next_controls = 0
        self.next_inventory = 0
        self.inventory = {}
        self.unsupported = set()
        self.inventory_error = None
        self.check_version = True
        self.web_failures = 0
        self.web = {}
        self.poll_task = None
        self.pending = {}

    @property
    def serial_number(self):
        words = self.inventory.get("IR150", [])
        raw = b"".join(word.to_bytes(2, "big") for word in words).strip(b"\0 ")
        return raw.decode("ascii") if raw and raw.isascii() and all(32 <= ch < 127 for ch in raw) else None

    async def read_airflow(self):
        for addr, key in ((2015, "supply_output"), (2016, "extract_output")):
            if addr in self.airflow_unsupported:
                continue
            try:
                value, = await self.client.request(4, addr)
            except ERRORS as exc:
                self.airflow.pop(key, None)
                if isinstance(exc, ModbusError) and exc.code in (1, 2):
                    self.airflow_unsupported.add(addr)
                continue
            if value <= 100:
                self.airflow[key] = value
            else:
                self.airflow.pop(key, None)

    def save_modes(self, modes, firmware):
        data = {**self.entry.data, "profiles": modes, "firmware": firmware}
        if data != self.entry.data:
            self.hass.config_entries.async_update_entry(self.entry, data=data)
        self.modes = modes

    async def refresh_profiles(self):
        firmware = self.entry.data.get("firmware")
        if self.check_version:
            (gear,) = await self.client.request(3, 4)
            if gear not in range(5):
                raise DeviceError("Niepoprawny odczyt referencyjny HR4")
            try:
                words = await self.client.request(4, 160, 7)
                firmware = (
                    b"".join(w.to_bytes(2, "big") for w in words)
                    .decode("ascii", "replace")
                    .strip("\x00 ")
                )
            except ModbusError as exc:
                if exc.code not in (1, 2):
                    raise
        if not self.modes or firmware != self.entry.data.get("firmware"):
            self.save_modes(await self.client.discover(), firmware)
        self.check_version = False
        self.percent = await self.client.profile_values(self.modes)
        self.modbus_error = None

    async def read_controls(self):
        values = {}
        try:
            values.update(enumerate(await self.client.request(3, 3, 6), 3))
        except ModbusError as exc:
            if exc.code not in (1, 2):
                raise
            for addr in range(3, 9):
                try:
                    values[addr], = await self.client.request(3, addr)
                except ModbusError as single:
                    if single.code not in (1, 2):
                        raise
        try:
            values["airing"], = await self.client.request(1, 0)
        except ModbusError as exc:
            if exc.code not in (1, 2):
                raise
        return {key: value for key, value in values.items() if value <= CONTROL_MAX[key]}

    async def write_control(self, key, value):
        if key not in CONTROL_MAX or not isinstance(value, int) or not 0 <= value <= CONTROL_MAX[key]:
            raise HomeAssistantError("Niepoprawna wartość nastawy")
        async with self.lock:
            if key not in self.controls:
                raise HomeAssistantError("Brak bieżącego odczytu nastawy")
            await self._write_locked(key, value)

    def snapshot(self):
        data = {**self.web, **self.percent, **self.controls, **self.airflow}
        if self.controls.get("airing") == 0:
            data.setdefault("airing_remaining", 0)
        for key, (value, _) in self.pending.items():
            data["gear" if key == 4 else key] = value
        return data

    def publish(self):
        self.data = self.snapshot()
        self.async_update_listeners()

    async def _async_update_data(self):
        try:
            self.web = await self.client.web_state()
        except ERRORS as exc:
            self.web_failures = min(self.web_failures + 1, 4)
            interval = self.entry.data["interval"]
            delay = min(interval * 2**self.web_failures, max(interval, 300))
            raise UpdateFailed(f"WebManipulator: {exc}", retry_after=delay) from exc
        self.web_failures = 0
        if self.data is None:
            await self._poll_modbus()
        elif monotonic() >= min(self.next_profiles, self.next_controls, self.next_inventory):
            if self.poll_task is None or self.poll_task.done():
                self.poll_task = self.entry.async_create_background_task(
                    self.hass, self._poll_modbus(), "provent_modbus"
                )
        return self.snapshot()

    async def _poll_modbus(self):
        async with self.lock:
            if monotonic() >= self.next_profiles:
                try:
                    await self.refresh_profiles()
                except ERRORS as exc:
                    self.modbus_error = str(exc) or type(exc).__name__
                    self.percent = {}
                self.next_profiles = monotonic() + 300
            if monotonic() >= self.next_controls:
                try:
                    self.controls = await self.read_controls()
                except ERRORS as exc:
                    self.controls = {}
                    _LOGGER.debug("Odczyt ustawień S7: %s", exc)
                await self.read_airflow()
                self.next_controls = monotonic() + 60
            if monotonic() >= self.next_inventory:
                try:
                    self.inventory = await read_registers(self.client, self.unsupported)
                    self.inventory_error = None
                except ERRORS as exc:
                    self.inventory = {}
                    self.inventory_error = str(exc) or type(exc).__name__
                if self.entry.data.get("auto_sync_clock") and not self.inventory_error:
                    try:
                        await self._sync_clock_locked()
                    except ERRORS as exc:
                        _LOGGER.warning("Synchronizacja zegara PRO-VENT: %s", exc)
                self.next_inventory = monotonic() + (60 if self.inventory_error else 900)
        if self.data is not None:
            self.publish()

    async def _sync_clock_locked(self):
        current = await self.client.request(3, 0, 3)
        now = dt_util.now()
        desired = [now.minute, now.hour, now.weekday()]
        if current == desired:
            return
        for address in (2, 1, 0):
            if current[address] != desired[address]:
                await self.client.request(6, address, desired[address])
        for delay in (0.25, 1):
            await asyncio.sleep(delay)
            actual = await self.client.request(3, 0, 3)
            now = dt_util.now()
            if actual == [now.minute, now.hour, now.weekday()]:
                return
        raise DeviceError("Odczyt zegara centrali nie potwierdził synchronizacji")

    async def sync_clock(self):
        async with self.lock:
            try:
                await self._sync_clock_locked()
            except ERRORS as exc:
                raise HomeAssistantError(f"Synchronizacja zegara PRO-VENT: {exc}") from exc

    async def rediscover(self):
        async with self.lock:
            self.save_modes({}, self.entry.data.get("firmware"))
            self.unsupported.clear()
            self.airflow_unsupported.clear()
            self.next_controls = 0
            self.next_inventory = 0
            self.percent.clear()
            self.next_profiles = 0
            self.check_version = True
        await self.async_request_refresh()
        if self.poll_task:
            await self.poll_task
        if self.modbus_error or not self.modes:
            raise HomeAssistantError(self.modbus_error or "Nie ukończono wykrywania")

    async def _write_locked(self, key, value):
        coil = key == "airing"
        address = 0 if coil else key
        try:
            await self.client.request(5 if coil else 6, address, 0xff00 if coil and value else value)
        except ERRORS as exc:
            if key not in CONTROL_MAX:
                self.next_profiles = 0
                if isinstance(exc, ModbusError) and exc.code in (1, 2):
                    self.save_modes({**self.modes, str(key): "readonly"}, self.entry.data.get("firmware"))
                    self.publish()
            raise HomeAssistantError(f"Błąd zapisu {key}: {exc}") from exc
        if key in self.pending:
            self.pending[key][1].cancel()
        task = self.entry.async_create_background_task(
            self.hass, self._confirm(key, value), f"provent_confirm_{key}"
        )
        self.pending[key] = (value, task)
        self.publish()

    async def _confirm(self, key, value):
        actual = None
        for delay in (0.5, 1.5, 3, 5):
            await asyncio.sleep(delay)
            async with self.lock:
                try:
                    if key == "airing":
                        actual, = await self.client.request(1, 0)
                    else:
                        actual, = await self.client.request(3, key)
                except ERRORS:
                    actual = None
                if actual == value:
                    break
        if key == 4 and actual != value:
            try:
                actual = (await self.client.web_state())["gear"]
            except ERRORS:
                pass
        if self.pending.get(key, (None, None))[1] is not asyncio.current_task():
            return
        self.pending.pop(key)
        cache = self.controls if key in CONTROL_MAX else self.percent
        valid = actual is not None and (0 <= actual <= CONTROL_MAX[key] if key in CONTROL_MAX else 1 <= actual <= 99)
        if valid:
            cache[key] = actual
        else:
            cache.pop(key, None)
        if key == 4:
            if valid:
                self.web["gear"] = actual
            else:
                self.web.pop("gear", None)
        if actual != value:
            _LOGGER.warning("Centrala nie potwierdziła nastawy %s = %s. Odczyt: %s", key, value, actual)
            if key in CONTROL_MAX:
                self.next_controls = 0
            else:
                self.next_profiles = 0
        elif key not in CONTROL_MAX:
            self.save_modes({**self.modes, str(key): "confirmed"}, self.entry.data.get("firmware"))
        self.publish()

    async def write_value(self, addr, value):
        async with self.lock:
            if addr != 4 and self.modes.get(str(addr)) not in ("holding", "confirmed"):
                raise HomeAssistantError("Zapis tej nastawy jest niedostępny")
            await self._write_locked(addr, value)

    async def apply_scheduled_gear(self, gear, target):
        async with self.lock:
            try:
                current, mode = await self.client.request(3, 4, 2)
                airing, = await self.client.request(1, 0)
                if mode != 0 or airing or target() != gear:
                    return False
                if current != gear:
                    await self._write_locked(4, gear)
                return True
            except ERRORS as exc:
                raise HomeAssistantError(str(exc)) from exc
