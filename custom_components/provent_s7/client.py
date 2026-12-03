"""Local WebManipulator reads and bounded Modbus TCP operations for RC7 Easy."""

import asyncio
import json
import re
import struct
from itertools import groupby

from yarl import URL

CHANNELS = tuple(f"T{group}({letter})" for group in range(1, 4) for letter in "ABCD")
PROFILES = range(33, 49)


class DeviceError(Exception):
    """Invalid or missing device response."""


class ModbusError(DeviceError):
    def __init__(self, code):
        self.code = code
        super().__init__(f"Modbus 0x{code:02X}")


def decode_web(payload):
    if isinstance(payload, dict) and "all" in payload:
        payload = payload["all"]
    if isinstance(payload, str):
        payload = json.loads(payload)
    if not isinstance(payload, dict):
        raise DeviceError("Niepoprawny format odpowiedzi WebManipulatora")
    speed = str(payload.get("spd", ""))
    if not re.match(r"^[0-4][ma]", speed):
        raise DeviceError("Brak rozpoznanego pola spd sterownika S7")
    state = {"gear": int(speed[0]), "mode": {"m": "manual", "a": "auto"}[speed[1]]}
    state["web_fields"] = dict(payload)
    season = str(payload.get("sez", ""))[:1]
    if season in ("l", "z"):
        state["season"] = {"l": "Lato", "z": "Zima"}[season]
    # The compact RC7 Easy spd format holds the preset at offsets 3–4
    # and optionally the remaining minutes at offsets 5–6.
    if len(speed) in (5, 7) and speed[3:5].isascii() and speed[3:5].isdigit():
        state["airing_preset"] = int(speed[3:5])
        if len(speed) == 7 and speed[5:].isascii() and speed[5:].isdigit():
            state["airing_remaining"] = int(speed[5:])
    for key, field in (("bypass", "bps"), ("defrost", "stn")):
        flag = str(payload.get(field, ""))[:1]
        if flag in ("0", "1"):
            state[key] = flag == "1"
    days = str(payload.get("flt", ""))
    if days.isdecimal():
        state["filter_days"] = int(days)
    temps = re.split("[,;]", str(payload.get("tmp", "")))
    if len(temps) == len(CHANNELS):
        for label, token in zip(CHANNELS, temps):
            if re.fullmatch(r"[+-]?\d+(?:\.\d+)?", token.strip()):
                value = float(token)
                if -63 <= value <= 63:
                    state[label] = value
    return state


class Client:
    def __init__(self, host, port, unit, web_port, session):
        self.host = host
        self.port = port
        self.unit = unit
        self.url = URL.build(
            scheme="http", host=host, port=web_port, path="/api/getdata.php"
        )
        self.session = session
        self.transaction = 0

    async def web_state(self):
        async with asyncio.timeout(5):
            async with self.session.post(
                self.url, data={"variable[]": "all"}, allow_redirects=False
            ) as response:
                response.raise_for_status()
                return decode_web(await response.json(content_type=None))

    async def request(self, function, address, argument=1):
        self.transaction = (self.transaction + 1) & 65535
        tid = self.transaction
        data = struct.pack(">BHH", function, address, argument)
        async with asyncio.timeout(3):
            reader, writer = await asyncio.open_connection(self.host, self.port)
            try:
                writer.write(struct.pack(">HHHB", tid, 0, 6, self.unit) + data)
                await writer.drain()
                tx, protocol, length, unit = struct.unpack(
                    ">HHHB", await reader.readexactly(7)
                )
                if (tx, protocol, unit) != (
                    tid,
                    0,
                    self.unit,
                ) or not 3 <= length <= 254:
                    raise DeviceError("Niepoprawny nagłówek Modbus")
                reply = await reader.readexactly(length - 1)
            finally:
                writer.close()
                await writer.wait_closed()
        if reply[0] == function | 128 and len(reply) == 2:
            raise ModbusError(reply[1])
        if function in (1, 2):
            size = (argument + 7) // 8
            if len(reply) == size + 2 and reply[:2] == bytes((function, size)):
                return [(reply[2 + i // 8] >> (i % 8)) & 1 for i in range(argument)]
        if function in (5, 6) and reply == data:
            return [argument]
        if (
            function in (3, 4)
            and reply[:2] == bytes((function, argument * 2))
            and len(reply) == 2 + argument * 2
        ):
            return list(struct.unpack(f">{argument}H", reply[2:]))
        raise DeviceError("Niepoprawna odpowiedź Modbus")

    async def discover(self):
        modes = {}
        for address in PROFILES:
            modes[str(address)] = "unsupported"
            for fc, mode in ((3, "holding"), (4, "input")):
                try:
                    (value,) = await self.request(fc, address)
                except ModbusError as exc:
                    if exc.code in (1, 2):
                        continue
                    raise
                if 1 <= value <= 99:
                    modes[str(address)] = mode
                    break
                modes[str(address)] = "invalid"
        return modes

    async def profile_values(self, modes):
        values = {}
        for mode, addresses in groupby(PROFILES, key=lambda a: modes.get(str(a))):
            block = list(addresses)
            if mode not in ("holding", "confirmed", "readonly", "input"):
                continue
            fc = 4 if mode == "input" else 3
            try:
                data = await self.request(fc, block[0], len(block))
            except ModbusError as exc:
                if exc.code != 2 or len(block) == 1:
                    raise
                data = [(await self.request(fc, addr))[0] for addr in block]
            values.update((addr, n) for addr, n in zip(block, data) if 1 <= n <= 99)
        return values
