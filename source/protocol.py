"""MK3075 Pro v2 wired protocol. Commands never include a report ID here."""
from datetime import datetime
import json
from pkgutil import get_data
import re
from time import sleep

LAYOUT = json.loads(get_data(__name__, "layout.json"))
SLOTS = {str(k["i"]) for k in LAYOUT}
MEDIA = {"play": 205, "stop": 183, "prev": 182, "next": 181,
         "louder": 233, "quieter": 234, "mute": 226}
MARK = b"\xaa\x55"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(x, lo, hi):
    check(type(x) is int and lo <= x <= hi, f"Expected {lo} to {hi}")
    return x


def rgb(s):
    check(re.fullmatch(r"#[0-9a-fA-F]{6}", s), "Invalid color")
    return bytes.fromhex(s[1:])


def effect(p):
    mode = number(p["mode"], 0, 19)
    b = bytearray(64)
    if mode:
        b[0] = mode
        b[1:4] = rgb(p["color"])
        b[8] = 1 if mode in (6, 8) else number(p["random"], 0, 1)
        b[9] = number(p["brightness"], 1, 5)
        b[10] = number(p["speed"], 1, 5)
        if mode == 10:
            b[11] = number(p["direction"], 2, 3)
        elif mode in (11, 16, 18):
            b[11] = number(p["direction"], 0, 1)
    b[14:16] = MARK
    return bytes(b)


def table(entries, lighting):
    check(type(entries) is dict and entries.keys() <= SLOTS, "Unknown physical key")
    # The Windows editor sends an extra zero report for layers only.
    b = bytearray(576 if lighting else 640)
    if lighting:
        check(entries.keys() == SLOTS, "Incomplete color table")
    for slot, value in entries.items():
        i = int(slot)
        if lighting:
            data = bytes([i]) + rgb(value)
        else:
            check(i != 96, "Fn is reserved")
            code = value["code"]
            mod = number(value["mod"], 0, 255)
            if code in MEDIA:
                data = bytes([3, MEDIA[code], 0, 0])
            elif code == "disable":
                data = bytes([5, 3, 0, 0])
            else:
                number(code, 4, 231)
                check(code <= 101 or code >= 224, "Unsupported key usage")
                if code >= 224:
                    mod |= 1 << (code - 224)
                    code = 0
                data = bytes([2, mod, code, 0])
        b[4*i:4*i+4] = data
    b[574:576] = MARK
    return bytes(b)


def display(raw):
    # One byte per delay in 2 ms units, followed by top-down RGB565 LE.
    check(raw and raw[0] and len(raw) == 256 + raw[0]*30720, "Invalid frame count or size")
    check(all(15 <= t <= 250 for t in raw[1:1+raw[0]]), "Use delays from 30 to 500 ms")
    check(all(t == 255 for t in raw[1+raw[0]:256]), "Invalid screen header")
    return raw + b"\xff" * (-len(raw) % 4096)


def clock(now):
    return bytes([0, 1, 90, now.year % 2000, now.month, now.day,
                  now.hour, now.minute, now.second]).ljust(62, b"\0") + MARK


def command(op, count=0, slot=0):
    return bytes([4, op, slot, 0, 0, 0, 0, 0, count & 255, count >> 8]).ljust(64, b"\0")


def operations(action, payload):
    """Validate everything before opening the device."""
    if action == "display":
        return [(0x72, display(payload))]
    p = json.loads(payload)
    if action == "effect":
        return [(0x13, effect(p))]
    if action == "paint":
        custom = bytes.fromhex("80 ff 00 00 00 00 00 00 01 05 05 00 00 00 aa 55")
        return [(0x23, table(p, True)), (0x13, custom.ljust(64, b"\0"))]
    if action in ("base", "fn"):
        return [(0x11 if action == "base" else 0x27, table(p, False))]
    if action == "clock":
        return [(0x28, clock(datetime.now()))]
    if action == "settings":
        # The driver's 0x17 report writes the complete settings group for profile 1.
        flags = [number(p[key], 0, 1) for key in ("game", "tab", "f4", "win", "toggle")]
        if not flags[0]:
            flags[1:4] = [0, 0, 0]
        data = bytes([0, *flags, number(p["sleep"], 0, 3), 0, number(p["response"], 1, 5)])
        return [(0x17, data.ljust(62, b"\0") + MARK)]
    raise ValueError("Unsupported operation")


def ack(device, data, delay):
    for attempt in range(2):
        sleep(delay)
        device.send(data)
        sleep(delay)
        reply = device.get()
        check(len(reply) == 64, "Short feature response")
        if reply[3] == 1:
            return
        if reply[3] != 255:
            break
    raise OSError(f"No acknowledgement for {data[:2].hex(' ')} (status {reply[3]:02x}). "
                  "Stopped. Reconnect the keyboard before trying again.")


def sample(device):
    ack(device, command(0xf5, 9), .01)
    data = bytearray()
    for _ in range(9):
        sleep(.005)
        data.extend(device.get())
    ack(device, command(2), .035)
    check(len(data) == 576, "Incomplete lighting sample")
    return {str(i): "#" + data[4*i+1:4*i+4].hex() for i in map(int, SLOTS)}


def apply(device, jobs, progress=lambda i, n: None):
    for op, body in jobs:
        delay = .010 if op == 0x28 else .035
        bulk = op == 0x72
        count = len(body)//4096 if bulk else min(9, len(body)//64)
        ack(device, command(0x18), delay)
        ack(device, command(op, count, int(op in (0x72, 0x17))), delay)
        if bulk:
            for i in range(count):
                device.block(body[i*4096:(i+1)*4096])
                progress(i+1, count)
        elif op in (0x28, 0x17):
            ack(device, body, delay)
        elif op == 0x13:
            sleep(delay)
            device.send(body)
        else:
            for i in range(0, len(body), 64):
                device.send(body[i:i+64])
                sleep(delay)
        ack(device, command(2), delay)
        if op not in (0x72, 0x28, 0x17):
            ack(device, command(0xf0), delay)
