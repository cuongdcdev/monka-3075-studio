"""Run from the project directory with python3 -m unittest discover -s tests.

All USB calls are simulated. No keyboard, root access or third-party modules required.
"""
import ctypes
from contextlib import ExitStack
from datetime import datetime
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, Mock, call, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import protocol
import wired


def report(hex_bytes):
    return bytes.fromhex(hex_bytes).ljust(64, b"\x00")


START = report("04 18")
COMMIT = report("04 02")
END = report("04 f0")
OK = report("00 00 00 01")
BUSY = report("00 00 00 ff")
FEATURE = bytes.fromhex("06 00 ff 09 01 a1 01 75 08 95 40 09 02 b1 02 c0")


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        sleeper = patch.object(protocol, "sleep")
        sleeper.start()
        self.addCleanup(sleeper.stop)
        self.device = Mock(spec=["send", "get", "block"])
        self.device.get.return_value = OK

    def run_action(self, action, obj):
        jobs = protocol.operations(action, json.dumps(obj).encode())
        protocol.apply(self.device, jobs)

    def test_layout(self):
        keys = {k["code"]: k["i"] for k in protocol.LAYOUT}
        self.assertEqual(len(keys), 81)
        self.assertEqual(len(set(keys.values())), 81)
        self.assertEqual([keys[code] for code in (41, 57, 175, 42, 78)], [1, 55, 96, 103, 121])

    def test_both_layers_use_physical_indexes_and_send_a_trailing_zero_report(self):
        entries = {"1": {"code": 228, "mod": 0}, "55": {"code": 41, "mod": 3},
                   "103": {"code": "mute", "mod": 0}, "121": {"code": "disable", "mod": 0}}
        expected = bytearray(640)
        expected[4:8] = bytes.fromhex("02 10 00 00")
        expected[220:224] = bytes.fromhex("02 03 29 00")
        expected[412:416] = bytes.fromhex("03 e2 00 00")
        expected[484:488] = bytes.fromhex("05 03 00 00")
        expected[574:576] = bytes.fromhex("aa 55")
        for layer, opcode in (("base", "11"), ("fn", "27")):
            with self.subTest(layer=layer):
                self.device.reset_mock()
                self.run_action(layer, entries)
                header = report(f"04 {opcode} 00 00 00 00 00 00 09")
                calls = [call.send(START), call.get(), call.send(header), call.get()]
                calls += [call.send(expected[i:i+64]) for i in range(0, 640, 64)]
                calls += [call.send(COMMIT), call.get(), call.send(END), call.get()]
                self.assertEqual(self.device.mock_calls, calls)

    def test_bad_input_stops_before_io(self):
        for action, obj in [
            ("other", {}), ("paint", {"1": "#123456"}),
            ("settings", dict(game=0, tab=0, f4=0, win=0, toggle=2, sleep=1, response=2)),
            ("base", {"96": {"code": 4, "mod": 0}}),
            ("fn", {"14": {"code": 4, "mod": 0}}),
            ("base", {"1": {"code": 175, "mod": 0}}),
            ("base", {"1": {"code": 4, "mod": 256}}),
            ("effect", {"mode": True}), ("effect", {"mode": 20}),
            ("effect", {"mode": 1, "color": "#12345g"}),
        ]:
            with self.subTest(action=action, data=obj):
                with self.assertRaises(ValueError):
                    self.run_action(action, obj)
        self.assertFalse(self.device.mock_calls)

    def test_fn_switch_and_other_profile_settings(self):
        for flag in (0, 1):
            self.device.reset_mock()
            self.run_action("settings", dict(game=flag, tab=1, f4=0, win=1, toggle=flag, sleep=3, response=2))
            body = bytes([0, flag, flag, 0, flag, flag, 3, 0, 2]).ljust(62, b"\0")+b"\xaa\x55"
            data = [START, report("04 17 01 00 00 00 00 00 01"), body, COMMIT]
            self.assertEqual(self.device.mock_calls,[op for d in data for op in (call.send(d),call.get())])

    def test_linux_priority_only_when_keyboard_matches(self):
        with patch.object(wired, "function_mode", return_value=None), patch.object(wired.subprocess, "run") as run:
            with self.assertRaises(ValueError):
                wired.set_function_mode(2)
            run.assert_not_called()
        with patch.object(wired, "function_mode", side_effect=[1, 2]), patch.object(wired.subprocess, "run") as run:
            run.return_value.returncode=0
            wired.set_function_mode(2)
            self.assertEqual(run.call_args.args[0], ["/usr/bin/pkexec", "/usr/bin/tee", str(wired.FNMODE)])
            self.assertEqual(run.call_args.kwargs["input"], "2\n")

    def test_lighting_and_activation(self):
        colors = dict.fromkeys(protocol.SLOTS, "#000000")
        colors.update({"1": "#aAbbcc", "121": "#010203"})
        self.run_action("paint", colors)
        writes = [c.args[0] for c in self.device.send.call_args_list]
        self.assertEqual(writes[:2], [START, report("04 23 00 00 00 00 00 00 09")])
        body = b"".join(writes[2:11])
        self.assertEqual(len(body), 576)
        self.assertEqual(body[4:8], bytes.fromhex("01 aa bb cc"))
        self.assertEqual(body[484:488], bytes.fromhex("79 01 02 03"))
        self.assertEqual(body[-2:], bytes.fromhex("aa 55"))
        self.assertEqual(writes[11:], [
            COMMIT, END, START, report("04 13 00 00 00 00 00 00 01"),
            report("80 ff 00 00 00 00 00 00 01 05 05 00 00 00 aa 55"), COMMIT, END])
        self.assertEqual(self.device.get.call_count, 8)

    def test_effect_bytes(self):
        p = dict(mode=10, color="#123456", random=0, brightness=5, speed=3, direction=2)
        self.assertEqual(protocol.effect(p), report("0a 12 34 56 00 00 00 00 00 05 03 02 00 00 aa 55"))
        self.assertEqual(protocol.effect(dict(p, mode=6))[8], 1)
        self.assertEqual(protocol.effect(dict(mode=0)), bytes(14) + b"\xaa\x55" + bytes(48))
        for bad in (dict(direction=1), dict(speed=6), dict(brightness=0)):
            with self.assertRaises(ValueError):
                protocol.effect(dict(p, **bad))

    def test_clock_is_acked_and_ends_at_commit(self):
        now = datetime(2026, 12, 29, 23, 59, 5)
        with patch.object(protocol, "datetime") as dt:
            dt.now.return_value = now
            self.run_action("clock", {})
        payload = bytes.fromhex("00 01 5a 1a 0c 1d 17 3b 05") + bytes(53) + b"\xaa\x55"
        self.assertEqual(self.device.mock_calls, [
            call.send(START), call.get(), call.send(report("04 28 00 00 00 00 00 00 01")),
            call.get(), call.send(payload), call.get(), call.send(COMMIT), call.get()])

    def test_display_blocks_and_progress(self):
        raw = b"\x01\x0f" + b"\xff"*254 + b"\x00\xf8"*15360
        progress = Mock()
        protocol.apply(self.device, protocol.operations("display", raw), progress)
        blocks = [c.args[0] for c in self.device.block.call_args_list]
        self.assertEqual([len(b) for b in blocks], [4096]*8)
        self.assertEqual(b"".join(blocks), raw.ljust(32768, b"\xff"))
        self.assertEqual(progress.call_args_list, [call(i, 8) for i in range(1, 9)])
        self.assertEqual(self.device.send.call_args_list, [
            call(START), call(report("04 72 01 00 00 00 00 00 08")), call(COMMIT)])
        self.assertEqual(protocol.command(0x72, 1913, 1), report("04 72 01 00 00 00 00 00 79 07"))
        for bad in (b"", raw[:-1], b"\x01\x0e"+raw[2:], b"\x01\xfb"+raw[2:], raw[:2]+b"\0"+raw[3:]):
            with self.assertRaises(ValueError):
                protocol.operations("display", bad)

    def test_retry_only_for_busy_and_abort_on_failure(self):
        self.device.get.side_effect = [BUSY, OK]
        protocol.ack(self.device, START, 0)
        self.assertEqual(self.device.mock_calls, [call.send(START), call.get()]*2)
        for replies, error in (([BUSY, BUSY], OSError), ([bytes(64)], OSError), ([OK[:4]], ValueError)):
            self.device.reset_mock()
            self.device.get.side_effect = replies
            with self.assertRaises(error):
                self.run_action("base", {})
            self.assertEqual(self.device.send.call_args_list, [call(START)]*len(replies))


class WiredTests(unittest.TestCase):
    def test_feature_descriptor(self):
        self.assertTrue(wired.feature64(FEATURE))
        for desc in (b"", wired.SCREEN, FEATURE.replace(b"\x95\x40", b"\x95\x41"),
                     FEATURE.replace(b"\xff", b"\x01"), b"\x85\x01"+FEATURE,
                     FEATURE+b"\xfe", FEATURE+b"\x96\x40"):
            self.assertFalse(wired.feature64(desc))

    def test_discovery_requires_matching_usb_identity_and_interfaces(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as temp:
            usb = Path(temp) / "1-2"
            lcd = usb/"interface.2"/"hid"
            cfg = usb/"interface.3"
            lcd.mkdir(parents=True)
            cfg.mkdir()
            (lcd/"report_descriptor").write_bytes(wired.SCREEN)
            for base, name, value in (
                (usb, "idVendor", "05ac"), (usb, "idProduct", "024f"), (usb, "busnum", "1"),
                (usb, "devnum", "7"), (lcd.parent, "bInterfaceNumber", "02"),
                (lcd, "uevent", "HID_NAME=SONiX Gaming Keyboard"), (cfg, "bInterfaceNumber", "03"),
                (cfg, "bInterfaceClass", "03"),
            ):
                (base/name).write_text(value+"\n")
            node = MagicMock()
            node.name = "hidraw6"
            node.__truediv__.return_value.resolve.return_value = lcd
            with patch.object(wired, "SYS") as root:
                root.glob.return_value = [node]
                self.assertEqual(wired.discover(), (Path("/dev/bus/usb/001/007"), Path("/dev/hidraw6"), None))
                (cfg/"hid"/"hidraw"/"hidraw7").mkdir(parents=True)
                (cfg/"hid"/"report_descriptor").write_bytes(FEATURE)
                self.assertEqual(wired.discover(), (Path("/dev/hidraw7"), Path("/dev/hidraw6"), FEATURE))
                root.glob.return_value = [node, node]
                with self.assertRaises(ValueError):
                    wired.discover()
                root.glob.return_value = [node]
                (lcd/"uevent").write_text("HID_NAME=Other Gaming Keyboard")
                with self.assertRaises(ValueError):
                    wired.discover()

    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.fs = self.stack.enter_context(patch.object(wired, "os"))
        self.fs.open.side_effect = [31, 32]
        self.io = self.stack.enter_context(patch.object(wired, "fcntl", create=True))

    def open_device(self, desc=FEATURE, screen=False):
        paths = (Path("/dev/config"), Path("/dev/display"), desc)
        self.stack.enter_context(patch.object(wired, "discover", return_value=paths))
        return wired.Wired(self.stack, paths, screen)

    def test_hidraw_uses_report_id_and_validates_length(self):
        dev = self.open_device()

        def ioctl(fd, request, buf):
            self.assertEqual(fd, 31)
            if request == 0xc0414806:
                self.assertEqual(buf, b"\x00"+START)
            else:
                self.assertEqual(request, 0xc0414807)
                buf[1:] = OK
            return 65

        self.io.ioctl.side_effect = ioctl
        dev.send(START)
        self.assertEqual(dev.get(), OK)
        self.io.ioctl.side_effect = None
        self.io.ioctl.return_value = 64
        with self.assertRaises(OSError):
            dev.get()
        with self.assertRaises(OSError):
            dev.send(START)
        with self.assertRaises(OSError):
            dev.send(START[:-1])

    def test_usbfs_control_requests_target_only_interface_three(self):
        requests = []

        def ioctl(fd, request, buf):
            self.assertEqual(fd, 31)
            if request == 0x8004550f:
                self.assertEqual(buf, struct.pack("I", 3))
                return 0
            self.assertEqual(request, 0xc0005500 | (len(buf) << 16))
            kind, op, value, index, size, timeout, ptr = struct.unpack("@BBHHHIP", buf)
            requests.append((kind, op, value, index, size))
            if kind == 0x21:
                self.assertEqual(ctypes.string_at(ptr, size), START)
                return size
            reply = FEATURE if kind == 0x81 else OK
            self.assertGreaterEqual(size, len(reply))
            ctypes.memmove(ptr, reply, len(reply))
            return len(reply)

        self.io.ioctl.side_effect = ioctl
        dev = self.open_device(None)
        dev.send(START)
        self.assertEqual(dev.get(), OK)
        self.assertEqual(requests, [(0x81, 6, 0x2200, 3, 1024),
                                    (0x21, 9, 0x300, 3, 64), (0xa1, 1, 0x300, 3, 64)])

    def test_screen_writes_and_timeout(self):
        dev = self.open_device(screen=True)
        self.fs.write.return_value = 4097
        self.fs.read.return_value = bytes(64)
        data = b"\xaa"*4096
        with patch.object(wired.select, "select") as ready:
            ready.return_value = ([32], [], [])
            dev.block(data)
            self.fs.write.assert_called_once_with(32, b"\0"+data)
            self.fs.read.assert_called_once_with(32, 64)
            ready.return_value = ([], [], [])
            with self.assertRaises(TimeoutError):
                dev.block(data)
            self.fs.write.return_value = 4096
            with self.assertRaises(OSError):
                dev.block(data)

    def test_reject_mismatched_feature_before_sending_and_release_lock(self):
        with self.assertRaises(ValueError):
            self.open_device(wired.SCREEN)
        self.io.ioctl.assert_not_called()
        self.stack.close()
        self.fs.close.assert_called_once_with(31)


if __name__ == "__main__":
    unittest.main()
