"""One-shot keyboard actions and optional notification hooks."""
from argparse import ArgumentTypeError
from datetime import datetime
import json
import math
import os
from pathlib import Path
import shlex
import subprocess
import sys
from time import sleep

import protocol
import pets
import events


def _pet(value):
    return pets.NAMES.get(value.lower(), value.lower())


def _state(value):
    return {"happy":"done", "rest":"break", "failed":"error", "ready":"idle"}.get(value,value)


def _color(value):
    if value.lower() == "off":
        return "off"
    try:
        protocol.rgb(value)
    except ValueError:
        raise ArgumentTypeError("use '#rrggbb' or off") from None
    return value


def _minutes(value):
    minutes = float(value)
    if not math.isfinite(minutes) or minutes <= 0:
        raise ArgumentTypeError("use a positive number of minutes")
    return minutes


def add_options(parser):
    group = parser.add_argument_group("One-shot actions")
    group.add_argument("--pet", type=_pet, choices=pets.ANIMALS, help="Animal or pet name")
    group.add_argument("--title", help="Small top label (16 characters)")
    group.add_argument("--text", "--message", help="Bottom status line (25 characters)")
    group.add_argument("--timestamp", action="store_true", help="Include local HH:MM once in the title")
    group.add_argument("--restore", action="store_true", help="Re-upload the saved return screen after the event")
    group.add_argument("--duration", type=int, help="Seconds before --restore, 10 to 86400")
    group.add_argument("--rgb", type=_color, metavar="COLOR", help="Static '#rrggbb' or off")
    group.add_argument("--dry-run", action="store_true",
                       help="Validate the request without connecting, waiting or launching a worker")
    modes = group.add_mutually_exclusive_group()
    modes.add_argument("--state", type=_state, choices=pets.STATES,
                       help="Pet state (default idle, default pet dog)")
    modes.add_argument("--break-in", type=_minutes, metavar="MINUTES",
                       help="Wait in this terminal, then show one break reminder")
    modes.add_argument("--event", "--json", help="Notification JSON object, or - to read JSON from stdin")
    modes.add_argument("--hook", type=_state, choices=pets.STATES,
                       help="Start a background display update and return empty JSON")
    modes.add_argument("--hook-example", choices=("codex", "claude"),
                       help="Print a hooks JSON example for this installation")


def _invocation(args, flag, state):
    # Whether running from a directory or a zipapp, commands.py is at its root.
    argv = [str(Path(sys.executable).absolute()), "-B", str(Path(__file__).parent.absolute()),
            "--pet", args.pet or "dog", flag, state]
    if args.rgb:
        argv += ["--rgb", args.rgb]
    if flag=="--state":
        # Worker arguments are passed directly, never interpolated into a shell.
        for key in ("title","text","duration"):
            value=getattr(args,key)
            if value is not None:
                argv.append(f"--{key}={value}")
        if args.timestamp:
            argv.append("--timestamp")
        if args.restore:
            argv.append("--restore")
    return argv


def _example(args):
    hooks = {}
    for event, state in (("PermissionRequest", "ask"), ("Stop", "done")):
        argv = _invocation(args, "--hook", state)+["--title",args.hook_example.upper()]
        if os.name == "nt" and args.hook_example == "codex":
            command = subprocess.list2cmdline(argv)
        else:
            command = shlex.join(argv)
        hooks[event] = [{"hooks": [{"type": "command", "command": command}]}]
    return {"hooks": hooks}


def _notify(args):
    # Never inspect the agent's stdin or return a permission decision. Keep all
    # three streams detached so the hook runner never waits for USB transfers.
    if not args.dry_run:
        options = ({"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt"
                   else {"start_new_session": True})
        try:
            subprocess.Popen(_invocation(args, "--state", args.hook), stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **options)
        except OSError:
            pass  # A failed notification must not interrupt the agent.
    print("{}")


def parse_event(args):
    raw=sys.stdin.read(4097) if args.event=="-" else args.event
    if len(raw)>4096:
        raise ValueError("Event JSON must be at most 4096 characters")
    data=json.loads(raw)
    allowed={"pet","state","message","title","rgb","restore","duration","timestamp"}
    if type(data) is not dict or not data or not data.keys() <= allowed:
        raise ValueError("Invalid notification fields")
    for key,value in data.items():
        expected=bool if key in ("restore","timestamp") else int if key=="duration" else str
        if type(value) is not expected:
            raise ValueError("Invalid "+key)
        if key=="pet":
            value=_pet(value)
            protocol.check(value in pets.ANIMALS,"Unknown pet")
        if key=="state":
            value=_state(value)
            protocol.check(value in pets.STATES,"Unknown pet state")
        if key=="rgb" and value!="off":
            protocol.rgb(value)
        setattr(args,"text" if key=="message" else key,value)


def handle(args, wired, exclusive):
    if args.event is not None:
        try:
            parse_event(args)
        except ValueError as error:
            raise SystemExit(str(error)) from None
    if args.duration is not None and (not args.restore or not 10<=args.duration<=86400):
        raise SystemExit("--duration requires --restore and 10 to 86400 seconds")
    if args.hook_example:
        if args.title or args.text or args.timestamp or args.restore:
            raise SystemExit("For hook examples choose only a pet and optional RGB")
        print(json.dumps(_example(args), indent=2))
        return True
    if args.hook:
        _notify(args)
        return True
    screen = bool(args.pet or args.state or args.break_in or args.text or args.title or args.timestamp)
    if args.restore and not screen:
        raise SystemExit("--restore requires a screen event")
    if args.event is not None and not (screen or args.rgb):
        raise SystemExit("Missing notification action")
    if not (screen or args.rgb or args.dry_run):
        return False

    jobs, summary = [], []
    try:
        if args.rgb:
            effect = ({"mode": 0} if args.rgb == "off" else
                      dict(mode=1, color=args.rgb, random=0, brightness=5, speed=5))
            jobs.extend(protocol.operations("effect", json.dumps(effect)))
            summary.append(f"lighting {args.rgb}")
        if args.break_in and not args.dry_run:
            print(f"Break in {args.break_in:g} min. Press Ctrl+C to cancel.", flush=True)
            try:
                sleep(args.break_in * 60)
            except KeyboardInterrupt:
                print("Reminder canceled.")
                return True
        if screen:
            animal = args.pet or "dog"
            state = "break" if args.break_in else args.state or "idle"
            title=args.title or ""
            if args.timestamp:
                title=(title+" "+datetime.now().strftime("%H:%M")).strip()
            raw = pets.animation(animal, state, title, args.text or "")
            jobs.extend(protocol.operations("display", raw))
            summary.append(f"screen {animal} {state} ({raw[0]} frames)")
        label = ", ".join(summary) or "no action selected"
        if args.dry_run:
            if args.break_in:
                label += f" in {args.break_in:g} min"
            print(f"Dry run for {label}. No USB access.")
            return True
        duration=(args.duration or 30) if args.restore else None
        result=events.deliver(jobs,wired,exclusive,duration)
        print(f"{result} · {label}.")
        return True
    except (OSError, ValueError, OverflowError) as error:
        raise SystemExit(str(error)) from None
