"""Integration smoke test against HA Core and local HTTP/Modbus servers."""

import asyncio
import json
from pathlib import Path
import socket
import struct
import tempfile
import unittest

from aiohttp import web
from homeassistant import bootstrap
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "provent_s7"


class HomeAssistantSmokeTest(unittest.IsolatedAsyncioTestCase):
    async def test_hybrid_integration(self):
        gear = 1
        supported = {(3, addr): val for addr, val in enumerate([1, 1, 0, 15, 1, 2], 3)}
        supported.update({(4, 150 + i): int.from_bytes(b"TEST-01     "[i*2:i*2+2], "big") for i in range(6)})
        airing = 0
        delayed_gear_reads = []
        delayed_mode_reads = []
        writes = []
        calls = []
        reject_write = set()
        http_calls = []
        modbus_online = True

        async def panel(request):
            http_calls.append(dict(await request.post()))
            return web.json_response(
                {
                    "all": json.dumps(
                        {
                            "spd": f"{gear}mo15",
                            "sez": "za",
                            "bps": "0a",
                            "flt": 0,
                            "stn": "0---",
                            "tmp": "+50.0,+02.5,+50.0,+50.0;+03.0,+17.5,---,---;---,---,+63.0,+63.0",
                        }
                    )
                }
            )

        async def modbus(reader, writer):
            nonlocal gear, airing
            try:
                while True:
                    tid, _, _, unit, fc, addr, arg = struct.unpack(
                        ">HHHBBHH", await reader.readexactly(12)
                    )
                    calls.append((fc, addr, arg))
                    if not modbus_online:
                        return
                    if fc == 4 and addr == 160:
                        data = bytes([4, 14]) + b"MS7n211221-124"
                    elif fc == 1 and addr == 0:
                        data = bytes([1, 1, airing])
                    elif fc == 5 and addr == 0 and arg in (0, 0xff00):
                        airing = int(bool(arg))
                        writes.append((addr, arg))
                        data = struct.pack(">BHH", fc, addr, arg)
                    elif fc == 6 and (addr == 4 or (3, addr) in supported):
                        if addr in reject_write:
                            data = bytes([134, 1])
                        else:
                            writes.append((addr, arg))
                            if addr == 4:
                                gear = arg
                            else:
                                supported[3, addr] = arg
                            data = struct.pack(">BHH", fc, addr, arg)
                    elif fc == 3 and addr == 5 and delayed_mode_reads:
                        data = struct.pack(">BBH", fc, 2, delayed_mode_reads.pop())
                    elif fc == 3 and addr == 4 and arg == 2:
                        data = struct.pack(">BBHH", fc, 4, gear, supported[3, 5])
                    elif fc == 3 and addr == 4 and arg == 1:
                        data = struct.pack(">BBH", fc, 2, delayed_gear_reads.pop() if delayed_gear_reads else gear)
                    elif all((fc, addr + i) in supported for i in range(arg)):
                        data = struct.pack(
                            ">BB" + "H" * arg,
                            fc,
                            arg * 2,
                            *(supported[fc, addr + i] for i in range(arg)),
                        )
                    else:
                        data = bytes([fc | 128, 2])
                    writer.write(struct.pack(">HHHB", tid, 0, len(data) + 1, unit) + data)
                    await writer.drain()
            except asyncio.IncompleteReadError:
                pass
            finally:
                writer.close()
                await writer.wait_closed()

        app = web.Application()
        app.router.add_post("/api/getdata.php", panel)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "127.0.0.1", 0)
        await site.start()
        self.addAsyncCleanup(runner.cleanup)
        server = await asyncio.start_server(modbus, "127.0.0.1", 0)
        self.addAsyncCleanup(server.wait_closed)
        self.addCleanup(server.close)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        Path(directory.name, "custom_components").symlink_to(ROOT / "custom_components")
        hass = HomeAssistant(directory.name)
        from homeassistant import loader

        loader.async_setup(hass)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            http_port = sock.getsockname()[1]
        await bootstrap.async_from_config_dict(
            {
                "frontend": {},
                "websocket_api": {},
                "panel_custom": [],
                "http": {"server_host": "127.0.0.1", "server_port": http_port},
                "homeassistant": {
                    "latitude": 50,
                    "longitude": 19,
                    "elevation": 250,
                    "unit_system": "metric",
                    "time_zone": "Europe/Warsaw",
                    "country": "PL",
                    "currency": "PLN",
                    "language": "pl",
                },
            },
            hass,
        )
        await hass.async_start()
        self.addAsyncCleanup(hass.async_stop)
        flow = hass.config_entries.flow
        result = await flow.async_init(DOMAIN, context={"source": "user"})
        self.assertEqual(result["type"], FlowResultType.FORM)
        result = await flow.async_configure(
            result["flow_id"],
            {
                "host": "127.0.0.1",
                "web_port": site.port,
                "port": server.sockets[0].getsockname()[1],
                "unit": 1,
                "interval": 5,
            },
        )
        self.assertEqual(result["type"], FlowResultType.CREATE_ENTRY, result)
        await hass.async_block_till_done()
        entry = result["result"]
        coord = entry.runtime_data
        self.assertEqual(coord.data["T1(B)"], 2.5)
        self.assertNotIn("T3(A)", coord.data)
        self.assertEqual(
            set(coord.modes.values()), {"unsupported"}, (coord.modbus_error, calls)
        )
        self.assertEqual(writes, [])
        self.assertTrue(all(x == {"variable[]": "all"} for x in http_calls))
        async with coord.lock:
            coord.next_controls = 0
            await asyncio.wait_for(coord.async_refresh(), 1)
            self.assertFalse(coord.poll_task.done())
        await coord.poll_task
        before = len(calls)
        await coord.async_refresh()
        self.assertEqual(len(calls), before)

        supported.update({(3, 33): 44, (4, 34): 46, (4, 2015): 0})
        await coord.rediscover()
        await hass.async_block_till_done()
        registry = er.async_get(hass)

        def entity(domain, key):
            return registry.async_get_entity_id(
                domain, DOMAIN, f"{entry.entry_id}_{key}"
            )

        raw_gear = entity("sensor", "HR4")
        self.assertEqual(registry.async_get(raw_gear).disabled_by, er.RegistryEntryDisabler.INTEGRATION)
        self.assertIsNone(hass.states.get(raw_gear))
        self.assertEqual(entry.title, "Rekuperator PRO-VENT (TEST-01)")
        self.assertEqual(hass.states.get(entity("sensor", "supply_output")).state, "0")
        self.assertIsNone(entity("sensor", "extract_output"))
        self.assertEqual(registry.async_get(entity("select", 5)).translation_key, "control_mode")
        self.assertEqual(hass.states.get(entity("sensor", 34)).state, "46")
        delayed_gear_reads.append(1)
        for domain, key, action, params in [
            ("fan", "fan", "set_percentage", {"percentage": 50}),
            ("number", 6, "set_value", {"value": 20}),
            ("select", 3, "select_option", {"option": "Lato"}),
            ("select", 8, "select_option", {"option": "Według temperatury"}),
            ("switch", "airing", "turn_on", {}),
        ]:
            await hass.services.async_call(domain, action, {"entity_id": entity(domain, key), **params}, blocking=True)
        self.assertEqual((gear, supported[3, 6], supported[3, 3], airing), (2, 20, 0, 1))
        self.assertEqual(hass.states.get(entity("fan", "fan")).attributes["percentage"], 50)
        self.assertEqual(writes.count((4, 2)), 1)
        self.assertTrue(delayed_gear_reads)
        await asyncio.gather(*(task for _, task in coord.pending.values()))
        self.assertFalse(delayed_gear_reads)
        reject_write.add(4)
        from homeassistant.exceptions import HomeAssistantError
        with self.assertRaises(HomeAssistantError):
            await coord.write_value(4, 3)
        self.assertEqual(coord.data["gear"], 2)
        reject_write.remove(4)
        self.assertEqual(coord.data["season"], "Zima")
        self.assertEqual(coord.data["airing_preset"], 15)
        delayed_mode_reads.append(0)
        await coord.write_control(5, 1)
        self.assertEqual(coord.data[5], 1)
        self.assertEqual(writes.count((5, 1)), 1)
        reject_write.add(5)
        from homeassistant.exceptions import HomeAssistantError
        with self.assertRaises(HomeAssistantError):
            await coord.write_control(5, 0)
        self.assertEqual(hass.states.get(entity("select", 5)).state, "Automatyczne")
        slider = entity("number", 33)
        await hass.services.async_call(
            "number", "set_value", {"entity_id": slider, "value": 54}, blocking=True
        )
        await coord.pending[33][1]
        self.assertEqual(coord.modes["33"], "confirmed")
        await coord.write_value(33, 56)
        supported[3, 33] = 54
        self.assertEqual(coord.data[33], 56)
        await coord.async_refresh()
        self.assertEqual(coord.data[33], 56)
        await coord.pending[33][1]
        self.assertEqual(coord.data[33], 54)
        self.assertEqual(float(hass.states.get(slider).state), 54)
        await hass.services.async_call(
            "select",
            "select_option",
            {"entity_id": entity("select", "gear"), "option": "2"},
            blocking=True,
        )
        self.assertEqual(gear, 2)
        reject_write.add(33)
        from homeassistant.exceptions import HomeAssistantError

        with self.assertRaises(HomeAssistantError):
            await coord.write_value(33, 50)
        await coord.async_refresh()
        await hass.async_block_till_done()
        self.assertEqual(coord.modes["33"], "readonly")
        self.assertEqual(hass.states.get(slider).state, "unavailable")
        self.assertEqual(hass.states.get(entity("sensor", 33)).state, "54")
        modbus_online = False
        coord.next_profiles = 0
        await coord.async_refresh()
        await coord.poll_task
        self.assertTrue(coord.modbus_error)
        self.assertEqual(coord.data["T2(B)"], 17.5)
        self.assertEqual(hass.states.get(entity("sensor", 33)).state, "unavailable")
        modbus_online = True
        coord.next_profiles = 0
        await coord.async_refresh()
        await coord.poll_task
        self.assertEqual(hass.states.get(entity("sensor", 33)).state, "54")
        self.assertIn("IR160", coord.inventory)
        self.assertIn("C1000", coord.unsupported)
        self.assertEqual(coord.data["web_fields"]["sez"], "za")
        opts = await hass.config_entries.options.async_init(entry.entry_id)
        self.assertEqual(opts["type"], FlowResultType.FORM)
        hass.states.async_set("schedule.provent_test", "on")
        await hass.config_entries.options.async_configure(opts["flow_id"], {
            "enabled": True, "schedule": "schedule.provent_test", "active_gear": 3, "idle_gear": 1
        })
        await hass.async_block_till_done()
        self.assertEqual(gear, 2)  # Automatic mode or airing prevents a write.
        supported[3, 5] = airing = 0
        coord = entry.runtime_data
        coord.next_controls = 0
        await coord.async_refresh()
        await asyncio.sleep(.2)
        self.assertEqual(gear, 3)
        hass.states.async_set("schedule.provent_test", "off")
        await asyncio.sleep(.2)
        self.assertEqual(gear, 1)
        hass.states.async_set("schedule.provent_test", "on", {"gear": 2})
        await asyncio.sleep(.2)
        self.assertEqual(gear, 2)
        hass.states.async_set("schedule.provent_test", "on", {"gear": 4})
        await asyncio.sleep(.2)
        self.assertEqual(gear, 4)
        hass.states.async_set("schedule.provent_test", "on", {"gear": 99})
        await asyncio.sleep(.2)
        self.assertEqual(gear, 4)
        from unittest.mock import patch
        from datetime import datetime
        supported.update({(3, 0): 50, (3, 1): 22, (3, 2): 5})
        with patch("custom_components.provent_s7.coordinator.dt_util.now", return_value=datetime(2026, 12, 3, 14, 11)):
            before = len(writes)
            await hass.services.async_call("switch", "turn_on", {"entity_id": entity("switch", "auto_sync_clock")}, blocking=True)
            self.assertTrue(entry.data["auto_sync_clock"])
            self.assertEqual(writes[before:], [(2, 3), (1, 14), (0, 11)])
            await hass.services.async_call("button", "press", {"entity_id": entity("button", "sync_clock")}, blocking=True)
            self.assertEqual(len(writes), before + 3)
            supported[3, 0] = 9
            coord.next_inventory = 0
            await coord._poll_modbus()
            self.assertEqual(writes[before + 3:], [(0, 11)])
            await hass.services.async_call("switch", "turn_off", {"entity_id": entity("switch", "auto_sync_clock")}, blocking=True)
            self.assertFalse(entry.data["auto_sync_clock"])
        from homeassistant.components.modbus.connection import async_get_connection_info
        connections = async_get_connection_info(hass)
        self.assertEqual(len(connections), 1)
        self.assertEqual(connections[0].units, {entry.entry_id: [entry.data["unit"]]})
        self.assertTrue(await hass.config_entries.async_unload(entry.entry_id))
        self.assertFalse(async_get_connection_info(hass))
