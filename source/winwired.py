"""Windows and macOS HID backend. Install with python -m pip install hidapi==0.16.0."""
from contextlib import ExitStack
import ctypes
import sys

from wired import exact

try:
    import hid
except ImportError:
    hid = None


def _mac_parent(path):
    # HIDAPI's DevSrvsID is an IORegistry entry. Walk up to the USB device
    # itself so that two unrelated collections can never form a pair.
    if not path.startswith(b"DevSrvsID:"):
        raise ValueError("Unsupported HID path. Install hidapi==0.16.0.")
    io = ctypes.CDLL("/System/Library/Frameworks/IOKit.framework/IOKit")
    io.IORegistryEntryIDMatching.restype = ctypes.c_void_p
    match = io.IORegistryEntryIDMatching(ctypes.c_uint64(int(path[10:])))
    if not match:
        raise OSError("Cannot look up the keyboard in IORegistry.")
    # IOServiceGetMatchingService consumes the matching dictionary.
    node = io.IOServiceGetMatchingService(0, ctypes.c_void_p(match))
    while node:
        parent = ctypes.c_uint32()
        try:
            if (io.IOObjectConformsTo(node, b"IOUSBHostDevice")
                    or io.IOObjectConformsTo(node, b"IOUSBDevice")):
                identifier = ctypes.c_uint64()
                if io.IORegistryEntryGetRegistryEntryID(node, ctypes.byref(identifier)) == 0:
                    return identifier.value
                break
            if io.IORegistryEntryGetParentEntry(node, b"IOService", ctypes.byref(parent)):
                break
        finally:
            io.IOObjectRelease(node)
        node = parent.value
    raise OSError("Cannot identify the physical USB keyboard in IORegistry.")


def _mac_shared():
    # The Python binding does not expose this HIDAPI option. Set it in the
    # same extension after enumeration initializes HIDAPI and before open_path.
    try:
        api = ctypes.CDLL(hid.__file__)
        api.hid_darwin_set_open_exclusive.restype = None
        api.hid_darwin_set_open_exclusive(0)
        if api.hid_darwin_get_open_exclusive():
            raise OSError("Could not enable shared USB access.")
    except AttributeError as e:
        raise OSError("Shared HID access unavailable. Install hidapi==0.16.0.") from e


def _usb_parent(path):
    if sys.platform == "darwin":
        return _mac_parent(path)
    # Resolve HID collection -> USB interface -> physical USB composite device.
    # The two HID paths have different instance IDs even for the same keyboard.
    instance = "\\".join(path.decode("ascii").split("#")[:3])[4:]
    cm = ctypes.WinDLL("cfgmgr32")
    node = ctypes.c_uint32()
    if cm.CM_Locate_DevNodeW(ctypes.byref(node), instance, 0):
        raise OSError("Keyboard disconnected. Refresh the connection.")
    for _ in range(2):
        if cm.CM_Get_Parent(ctypes.byref(node), node.value, 0):
            raise OSError("Cannot identify the physical keyboard.")
    return node.value


def discover():
    if hid is None or not hasattr(hid, "device"):
        raise ValueError("Install the USB library with python -m pip install hidapi==0.16.0")
    devices = [d for d in hid.enumerate(0x05AC, 0x024F)
               if d["manufacturer_string"] == "SONiX" and d["product_string"] == "Gaming Keyboard"]

    def interface(number, page, usage):
        matches = [d["path"] for d in devices
                   if (d["interface_number"], d["usage_page"], d["usage"]) == (number, page, usage)]
        if len(matches) != 1:
            raise ValueError("Connect exactly one MK3075 Pro v2 by USB in wired mode.")
        return matches[0]

    config = interface(3, 0xFF13, 1)
    screen = interface(2, 0xFF68, 0x61)
    parent = _usb_parent(config)
    if parent != _usb_parent(screen):
        raise ValueError("Settings and display belong to different devices.")
    return config, screen, parent


def access(paths):
    # HID access is checked on open. No Linux ACL changes are needed.
    return []


class Wired:
    def __init__(self, stack, paths, screen=False):
        def acquire(path):
            device = hid.device()
            if sys.platform == "darwin":
                _mac_shared()
            device.open_path(path)
            stack.callback(device.close)
            return device

        self.cfg = acquire(paths[0])
        if screen:
            self.lcd = acquire(paths[1])
        if discover() != paths:
            raise OSError("Device changed. Refresh the connection.")

    def send(self, data):
        exact(len(data), 64)
        exact(self.cfg.send_feature_report(b"\0" + data), 65)

    def get(self):
        report = bytes(self.cfg.get_feature_report(0, 65))
        exact(len(report), 65)
        if report[0] != 0:
            raise OSError("Unexpected HID feature report ID.")
        return report[1:]

    def block(self, data):
        exact(len(data), 4096)
        exact(self.lcd.write(b"\0" + data), 4097)
        reply = self.lcd.read(64, 1000)
        if not reply:
            raise TimeoutError("Screen did not respond. Reconnect the keyboard before retrying.")
        exact(len(reply), 64)


def status():
    try:
        with ExitStack() as stack:
            Wired(stack, discover(), screen=True)
        return dict(ready=True, text="USB ready", hint="SONiX Gaming Keyboard · Settings 03 · Display 02")
    except (ValueError, OSError) as e:
        return dict(ready=False, text="Preview only", hint=str(e))
