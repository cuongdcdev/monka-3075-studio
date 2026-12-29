"""Linux only. Interface 3 uses control requests, 2 uses hidraw for the screen."""
import ctypes
from contextlib import ExitStack
import os
from pathlib import Path
import select
import struct
import sys
import subprocess
if sys.platform.startswith("linux"):
    import fcntl

SCREEN = bytes.fromhex("06 68 ff 09 61 a1 01 09 62 15 00 26 ff 00 95 40 "
                       "75 08 81 02 09 63 15 00 26 ff 00 96 00 10 75 08 91 02 c0")
SYS = Path("/sys/class/hidraw")
FNMODE = Path("/sys/module/hid_apple/parameters/fnmode")


def function_mode():
    if not sys.platform.startswith("linux") or not FNMODE.is_file():
        return None
    for node in SYS.glob("hidraw*"):
        hid = node/"device"
        try:
            info = read(hid/"uevent").splitlines()
            if ("HID_NAME=SONiX Gaming Keyboard" in info
                    and "HID_ID=0003:000005AC:0000024F" in info
                    and (hid/"driver").resolve().name == "apple"
                    and read(hid.resolve().parent/"bInterfaceNumber") in ("00", "01")):
                return int(read(FNMODE))
        except (OSError, ValueError):
            continue
    return None


def set_function_mode(value):
    if type(value) is not int or value not in (0, 1, 2, 3) or function_mode() is None:
        raise ValueError("This keyboard is not using the Linux Apple HID driver.")
    # Only elevate tee for this one fixed sysfs parameter, never the web app.
    try:
        result = subprocess.run(["/usr/bin/pkexec", "/usr/bin/tee", str(FNMODE)],
                                input=f"{value}\n", text=True, capture_output=True, timeout=90)
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        raise ValueError("KDE authentication unavailable. See the terminal command in Docs.") from e
    if result.returncode or function_mode() != value:
        raise ValueError("Could not confirm the change. Check authentication and retry.")


def read(path):
    return path.read_text().strip()


def discover():
    found = []
    for node in SYS.glob("hidraw*"):
        try:
            hid = (node/"device").resolve(strict=True)
            if (hid/"report_descriptor").read_bytes() != SCREEN:
                continue
            interface, usb = hid.parent, hid.parent.parent
            if (read(usb/"idVendor"), read(usb/"idProduct"), read(interface/"bInterfaceNumber")) != ("05ac", "024f", "02"):
                continue
            if "HID_NAME=SONiX Gaming Keyboard" not in read(hid/"uevent").splitlines():
                continue
            settings = interface.with_name(interface.name.rsplit(".", 1)[0]+".3")
            if read(settings/"bInterfaceClass") != "03" or read(settings/"bInterfaceNumber") != "03":
                continue
            bus, dev = int(read(usb/"busnum")), int(read(usb/"devnum"))
            controls = list(settings.glob("*/hidraw/hidraw*"))
            if len(controls) == 1:
                config = Path("/dev") / controls[0].name
                desc = (controls[0].parent.parent/"report_descriptor").read_bytes()
            elif not (settings/"driver").exists():
                config = Path(f"/dev/bus/usb/{bus:03d}/{dev:03d}")
                desc = None
            else:
                raise ValueError("Interface 3 is busy. Close other keyboard utilities and reconnect.")
            found.append((config, Path("/dev")/node.name, desc))
        except FileNotFoundError:
            continue
    if len(found) != 1:
        raise ValueError("Connect one MK3075 Pro v2 by USB in wired mode." if not found
                         else "Disconnect the second matching keyboard.")
    return found[0]


def feature64(desc):
    """Parse HID short items, accepting only unnumbered vendor feature reports."""
    pos = size = count = bits = page = 0
    while pos < len(desc):
        tag = desc[pos]
        n = (0, 1, 2, 4)[tag & 3]
        pos += 1
        if tag == 254 or pos+n > len(desc):
            return False
        val = int.from_bytes(desc[pos:pos+n], "little")
        pos += n
        tag &= 252
        if tag == 4:
            page = val
        if tag == 0x84:
            return False
        if tag == 0x74:
            size = val
        if tag == 0x94:
            count = val
        if tag == 0xb0:
            if page < 0xff00:
                return False
            bits += size*count
    return bits == 512


def access(paths):
    return [str(p) for p in paths[:2] if not os.access(p, os.R_OK | os.W_OK)]


def grant_command(missing):
    return ["sudo", "setfacl", "-m", f"u:{os.getuid()}:rw", *missing]


def exact(n, expected):
    if n != expected:
        raise OSError(f"Short USB transfer ({n} of {expected} bytes). Reconnect the keyboard.")


class Wired:
    def __init__(self, stack, paths, screen=False):
        cfg, lcd, desc = paths
        if access(paths):
            raise PermissionError("USB access needed. Run with --grant and retry.")
        def acquire(path):
            fd = os.open(path, os.O_RDWR | os.O_NOFOLLOW)
            stack.callback(os.close, fd)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return fd
        self.fd = acquire(cfg)
        if screen:
            self.lcd = acquire(lcd)
        if discover() != paths:
            raise OSError("Device changed. Refresh the connection.")
        self.raw = desc is not None
        if not self.raw:
            # USBDEVFS_CLAIMINTERFACE. Closing fd releases it. No detach or reset.
            fcntl.ioctl(self.fd, 0x8004550f, struct.pack("I", 3))
            desc = self.control(0x81, 6, 0x2200, bytes(1024), short=True)
        if not feature64(desc):
            raise ValueError("Interface 3 has no matching vendor feature. Descriptor " + desc[:96].hex(" "))

    def control(self, request_type, request, value, data, short=False):
        buf = ctypes.create_string_buffer(data, len(data))
        transfer = struct.pack("@BBHHHIP", request_type, request, value, 3,
                               len(data), 2000, ctypes.addressof(buf))
        # USBDEVFS_CONTROL = _IOWR('U', 0, struct usbdevfs_ctrltransfer)
        n = fcntl.ioctl(self.fd, 0xc0005500 | len(transfer) << 16, bytearray(transfer))
        if not short:
            exact(n, len(data))
        return buf.raw[:n]

    def send(self, data):
        exact(len(data), 64)
        if self.raw:
            exact(fcntl.ioctl(self.fd, 0xc0414806, bytearray(b"\0"+data)), 65)
        else:
            self.control(0x21, 9, 0x300, data)

    def get(self):
        if self.raw:
            buf = bytearray(65)
            exact(fcntl.ioctl(self.fd, 0xc0414807, buf), 65)
            return bytes(buf[1:])
        return self.control(0xa1, 1, 0x300, bytes(64))

    def block(self, data):
        exact(len(data), 4096)
        exact(os.write(self.lcd, b"\0"+data), 4097)
        if not select.select([self.lcd], [], [], 1.0)[0]:
            raise TimeoutError("Screen did not respond. Reconnect the keyboard before retrying.")
        exact(len(os.read(self.lcd, 64)), 64)


def status():
    try:
        paths = discover()
        missing = access(paths)
        if missing:
            return dict(ready=False, text="USB permission needed", hint=" ".join(grant_command(missing)))
        with ExitStack() as stack:
            Wired(stack, paths)
        return dict(ready=True, text="USB ready", hint=f"Settings {paths[0]}  ·  Display {paths[1]}")
    except (ValueError, OSError) as e:
        return dict(ready=False, text="Preview only", hint=str(e))
