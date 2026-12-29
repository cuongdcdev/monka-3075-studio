"""CLI checks using real packets and a simulated keyboard."""
from argparse import ArgumentParser
from contextlib import nullcontext, redirect_stdout, redirect_stderr
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import commands
import events
import pets


class CommandsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        cache = patch.object(events,"CACHE",Path(folder.name))
        cache.start()
        self.addCleanup(cache.stop)
        self.parser = ArgumentParser()
        commands.add_options(self.parser)
        self.wired = Mock()
        self.exclusive = Mock(side_effect=nullcontext)
        self.output = StringIO()

    def invoke(self, *argv):
        args = self.parser.parse_args(argv)
        with redirect_stdout(self.output):
            return commands.handle(args, self.wired, self.exclusive)

    def test_no_options_falls_through(self):
        self.assertFalse(self.invoke())
        self.assertFalse(self.wired.mock_calls)

    def test_dry_run_validates_every_animation_without_io_or_waiting(self):
        with patch.object(commands, "sleep") as sleep:
            for animal in pets.ANIMALS:
                for state in pets.STATES:
                    self.assertTrue(self.invoke("--dry-run", "--pet", animal, "--state", state))
                    self.assertIn(f"{animal} {state}", self.output.getvalue())
            self.invoke("--dry-run", "--break-in", "30", "--rgb", "#8ecaff")
            sleep.assert_not_called()
        self.assertFalse(self.wired.mock_calls)
        self.exclusive.assert_not_called()

    def test_foreground_break_waits_before_claiming_and_sends_combined_jobs(self):
        with patch.object(commands, "sleep") as sleep, patch.object(commands.protocol, "apply") as apply:
            sleep.side_effect = lambda _: self.exclusive.assert_not_called()
            self.assertTrue(self.invoke("--break-in", ".5", "--rgb", "#8ecaff"))
            sleep.assert_called_once_with(30)
            self.assertEqual(self.exclusive.call_count,2)
            self.assertTrue(self.wired.Wired.call_args.args[-1])
            device, jobs = apply.call_args.args
            self.assertIs(device, self.wired.Wired.return_value)
            self.assertEqual([op for op, _ in jobs], [0x13, 0x72])
            self.assertEqual(jobs[0][1][:4], bytes.fromhex("01 8e ca ff"))
            self.assertIn("dog break", self.output.getvalue())

    def test_off_does_not_open_screen(self):
        with patch.object(commands.protocol, "apply") as apply:
            self.assertTrue(self.invoke("--rgb", "off"))
            self.assertFalse(self.wired.Wired.call_args.args[-1])
            self.assertEqual(apply.call_args.args[1][0][1][0], 0)

    def test_hook_never_returns_a_decision_or_passes_through_stdin(self):
        with patch.object(commands.subprocess, "Popen") as spawn:
            self.invoke("--hook", "ask", "--pet", "cat")
            self.assertEqual(self.output.getvalue(), "{}\n")
            argv = spawn.call_args.args[0]
            self.assertEqual(argv[-4:], ["--pet", "cat", "--state", "ask"])
            for stream in ("stdin", "stdout", "stderr"):
                self.assertEqual(spawn.call_args.kwargs[stream], subprocess.DEVNULL)
            self.invoke("--hook", "done", "--dry-run")
            self.assertEqual(spawn.call_count, 1)
            spawn.side_effect = OSError("worker unavailable")
            self.invoke("--hook", "working")
            self.assertEqual(self.output.getvalue(), "{}\n"*3)
        self.assertFalse(self.wired.mock_calls)

    def test_examples_are_json_for_the_installed_app(self):
        for host in ("codex", "claude"):
            self.output = StringIO()
            self.invoke("--hook-example", host)
            hooks = json.loads(self.output.getvalue())["hooks"]
            for event, state in (("PermissionRequest", "ask"), ("Stop", "done")):
                entry = hooks[event][0]["hooks"][0]
                self.assertEqual(entry["type"], "command")
                self.assertIn(str(Path(commands.__file__).parent), entry["command"])
                self.assertIn("--hook "+state, entry["command"])
        self.assertFalse(self.wired.mock_calls)

    def test_invalid_arguments(self):
        for argv in (("--rgb", "#abc"), ("--break-in", "nan"), ("--break-in", "0"),
                     ("--state", "done", "--hook", "ask")):
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                self.invoke(*argv)
        self.assertFalse(self.wired.mock_calls)

    def test_json_and_vietnamese_captions(self):
        obj={"pet":"Ember","state":"failed","title":"Build","message":"Đã lỗi 3 lần!"}
        with patch("sys.stdin",StringIO(json.dumps(obj))), patch("protocol.apply") as apply:
            self.invoke("--event","-")
            data=apply.call_args.args[1][0][1]
            self.assertTrue(data.startswith(pets.animation("dragon","error","BUILD","DA LOI 3 LAN!")))
        for bad in ({"pet":"other"},{"state":True},{"state":"done","restore":"no"},
                    {"pet":"cat","title":"A"*17},{"hook":"done"},{"message":"A"*26}):
            with self.assertRaises(SystemExit):
                self.invoke("--event",json.dumps(bad),"--dry-run")

    def test_repeat_and_changed_rgb(self):
        with patch("protocol.apply") as apply, patch("events.time.sleep") as wait:
            self.invoke("--pet","Mochi","--rgb","#123456")
            self.invoke("--pet","dog","--rgb","#123456")
            self.assertEqual(apply.call_count,1)
            wait.assert_not_called()
            self.invoke("--pet","dog","--rgb","#aa8833")
            self.assertEqual(apply.call_count,2)
            self.assertEqual([op for op,_ in apply.call_args.args[1]],[0x13])
            self.assertTrue(14 < wait.call_args.args[0] <= 15)

    def test_newer_notification_supersedes_delayed_one(self):
        with patch("protocol.apply") as apply, patch("events.time.sleep") as wait:
            self.invoke("--state","working")
            def supersede(_):
                wait.side_effect=None
                self.invoke("--state","done")
            wait.side_effect=supersede
            self.invoke("--state","ask")
            self.assertEqual(apply.call_count,2)
            self.assertIn("Superseded",self.output.getvalue())
            self.assertTrue(apply.call_args.args[1][0][1].startswith(pets.animation("dog","done")))

    def test_restore_is_opt_in_and_cancelled_by_manual_screen_write(self):
        with patch("protocol.apply") as apply, patch("events.time.sleep") as wait:
            with self.assertRaises(SystemExit):
                self.invoke("--state","ask","--restore")
            apply.assert_not_called()
            raw=pets.animation("cat","idle")
            events.save_home(raw)
            self.invoke("--state","ask","--restore","--duration","20")
            wait.assert_called_once_with(20)
            self.assertEqual(apply.call_count,2)
            self.assertTrue(apply.call_args.args[1][0][1].startswith(raw))
            wait.side_effect=lambda sec: events.manual([(0x72,raw)]) if sec==30 else None
            self.invoke("--state","error","--restore")
            self.assertEqual(apply.call_count,3)

    def test_failed_transfer_is_not_reported_as_duplicate(self):
        with patch("protocol.apply",side_effect=[OSError("unplugged"),None]) as apply, patch("events.time.sleep"):
            with self.assertRaises(SystemExit):
                self.invoke("--pet","Byte")
            self.invoke("--pet","Byte")
            self.assertEqual(apply.call_count,2)
