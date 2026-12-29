"""Launch the local MK3075 editor with Python 3.10+."""
from argparse import ArgumentParser
from contextlib import ExitStack, contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pkgutil import get_data
import secrets
import shutil
import subprocess
import sys
import threading
import webbrowser

import commands
import events
import wired as linux
import pets
import protocol
if os.name == "nt" or sys.platform == "darwin":
    import winwired as wired
else:
    import wired

TOKEN = secrets.token_urlsafe(24)
LOCK = threading.Lock()
PROGRESS = (0, 0)
ASSETS = {"/": ("index.html", "text/html; charset=utf-8"),
          "/style.css": ("style.css", "text/css"),
          "/editor.js": ("editor.js", "text/javascript"),
          "/lighting.js": ("lighting.js", "text/javascript"),
          "/settings.js": ("settings.js", "text/javascript"),
          "/README.md": ("README.md", "text/plain; charset=utf-8"),
          "/AUTOMATION.md": ("AUTOMATION.md", "text/plain; charset=utf-8"),
          "/layout.json": ("layout.json", "application/json"),
          "/saira.woff2": ("saira.woff2", "font/woff2")}


def progress(i, n):
    global PROGRESS
    PROGRESS = (i, n)


@contextmanager
def exclusive():
    """Serialize display uploads across CLI workers and the editor."""
    folder = events.CACHE
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (folder/"device.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, data, kind="application/json", code=200):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'; "
                         "img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get("Host") != self.server.host:
            return self.send_error(403)
        if self.path in ASSETS:
            name, mime = ASSETS[self.path]
            body = get_data("protocol", name)
            if self.path == "/":
                body = body.replace(b"@TOKEN@", TOKEN.encode())
            return self.respond(body, mime)
        if self.path == "/progress":
            return self.respond(PROGRESS)
        if self.path == "/fnmode":
            return self.respond(dict(platform=sys.platform, value=linux.function_mode()))
        if self.path.startswith("/pet/"):
            parts = self.path.split("/")
            if len(parts) == 4 and parts[2] in pets.ANIMALS and parts[3] in pets.STATES:
                return self.respond(pets.animation(*parts[2:]), "application/octet-stream")
            return self.send_error(404)
        if self.path == "/status":
            if not LOCK.acquire(False):
                return self.respond(dict(ready=False, text="Busy", hint="An operation is in progress."))
            try:
                return self.respond(wired.status())
            finally:
                LOCK.release()
        self.send_error(404)

    def do_POST(self):
        if (self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != "http://"+self.server.host
                or self.headers.get("X-Session") != TOKEN):
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", 0))
            protocol.check(0 < length <= (events.MAX_SCREEN if self.path in ("/display","/home") else 32768), "Invalid size")
            self.connection.settimeout(30)
            body = self.rfile.read(length)
            if self.path == "/preview":
                params = json.loads(body)
                protocol.check(type(params) is dict, "Expected a pet and a state")
                preview = pets.animation(params["pet"], params["state"],
                                         params.get("title",""), params.get("message",""))
                return self.respond(preview, "application/octet-stream")
            if self.path == "/home":
                events.save_home(body)
                return self.respond({"ok":True})
            if self.path == "/fnmode":
                if not LOCK.acquire(False):
                    raise ValueError("Keyboard is busy")
                try:
                    linux.set_function_mode(json.loads(body))
                    return self.respond({"ok": True})
                finally:
                    LOCK.release()
            jobs = None if self.path == "/sample" else protocol.operations(self.path[1:], body)
            if not LOCK.acquire(False):
                raise ValueError("Keyboard is busy")
            try:
                progress(0, 0)
                with exclusive(), ExitStack() as stack:
                    device = wired.Wired(stack, wired.discover(), self.path == "/display")
                    if jobs is None:
                        return self.respond(protocol.sample(device))
                    events.manual(jobs)
                    protocol.apply(device, jobs, progress)
            finally:
                LOCK.release()
        except (TypeError, KeyError, ValueError, OSError) as e:
            print("Operation stopped.", str(e), flush=True)
            return self.respond({"error": str(e)}, code=400)
        self.respond({"ok": True})


def run():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--grant", action="store_true", help="Grant this user access until USB disconnect")
    parser.add_argument("--check", action="store_true", help="Check descriptors and access, then exit")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--lighting", action="store_true", help="Open the lighting preview")
    commands.add_options(parser)
    args = parser.parse_args()
    if args.grant and (args.dry_run or args.hook or args.hook_example):
        parser.error("Run --grant separately from hooks or dry runs.")
    if args.check and (args.pet or args.state or args.rgb or args.hook or args.hook_example or args.break_in
                       or args.event or args.text or args.title or args.timestamp or args.restore or args.duration):
        parser.error("Run --check separately from other commands.")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        parser.error("Start as your normal desktop user. Use --grant for device access.")
    if args.grant:
        try:
            missing = wired.access(wired.discover())
            if missing:
                if not shutil.which("setfacl"):
                    parser.error("Install ACL support first with sudo apt install acl")
                cmd = wired.grant_command(missing)
                print("Until you unplug the keyboard, your user will have access to the USB device and display.")
                print(" ".join(cmd), flush=True)
                subprocess.run(cmd, check=True)
        except (OSError, ValueError, subprocess.CalledProcessError) as e:
            parser.error(str(e))
    if commands.handle(args, wired, exclusive):
        return
    state = wired.status()
    print(state["text"], state["hint"], flush=True)
    if args.check:
        return
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        server.host = "127.0.0.1:"+str(server.server_port)
        url = "http://"+server.host+"/" + ("#lighting" if args.lighting else "")
        print(url, "  Press Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Waiting for any active write to finish.")
            with LOCK:
                pass


if __name__ == "__main__":
    run()
