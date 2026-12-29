"""One-shot notification scheduling. All state changes use the existing device lock."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
from secrets import token_hex
import time
import protocol

CACHE = Path.home()/".cache"/"mk3075"
INTERVAL = 15
REPEAT = 300
MAX_SCREEN = 7833856


def save(name, data):
    CACHE.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = CACHE/(name+"."+token_hex(6))
    with tmp.open("xb") as f:
        f.write(data)
    os.replace(tmp, CACHE/name)


def save_home(raw):
    protocol.display(raw)
    save("return.bin", raw)


def home():
    try:
        with (CACHE/"return.bin").open("rb") as f:
            return protocol.operations("display", f.read(MAX_SCREEN+1))
    except FileNotFoundError:
        raise ValueError("Save a return screen in Studio before using --restore.") from None


def load():
    try:
        data = json.loads((CACHE/"events.json").read_text("utf8"))
        if not isinstance(data,dict):
            return {}
        return data
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def store(state):
    save("events.json",json.dumps(state).encode())


def kind(op):
    return "display" if op==0x72 else "lighting"


def digest(job):
    return sha256(bytes([job[0]])+job[1]).hexdigest()


def recent(state, key, seconds):
    age = time.time()-state.get(key, -seconds)
    return 0 <= age < seconds


def manual(jobs):
    """An explicit user action supersedes queued automation, including timed restores."""
    if not any(op in (0x13,0x23,0x72,0x28) for op,_ in jobs):
        return
    state = load()
    state.pop("ticket", None)
    for op,_ in jobs:
        state.pop(kind(op),None)
        if op in (0x28,0x72):
            state.pop("screen_ticket",None)
    state["last"] = time.time()
    store(state)


def deliver(jobs, wired, exclusive, duration=None):
    """Coalesce automatic events without keeping the USB device open during sleep."""
    ticket = token_hex(16)
    with exclusive():
        # Validate the optional return animation before any hardware change.
        saved = home() if duration else None
        state = load()
        todo = [j for j in jobs if state.get(kind(j[0])) != digest(j)
                or not recent(state,kind(j[0])+"_at",REPEAT)]
        state["ticket"] = ticket
        if any(op==0x72 for op,_ in todo):
            state.pop("screen_ticket",None)
        store(state)
        if not todo:
            return "Skipped duplicate notification"
        wait = state["last"]+INTERVAL-time.time() if recent(state,"last",INTERVAL) else 0
    if wait>0:
        time.sleep(wait)
    with exclusive(), ExitStack() as stack:
        state=load()
        if state.get("ticket")!=ticket:
            return "Superseded by a newer event"
        paths=wired.discover()
        device=wired.Wired(stack, paths, any(op==0x72 for op,_ in todo))
        for job in todo:
            state.pop(kind(job[0]),None)
        state["last"]=time.time()
        store(state)
        protocol.apply(device,todo)
        for job in todo:
            name=kind(job[0])
            state[name]=digest(job)
            state[name+"_at"]=time.time()
        state["last"]=time.time()
        if saved and any(op==0x72 for op,_ in todo):
            state["screen_ticket"]=ticket
        store(state)
    if not saved or state.get("screen_ticket")!=ticket:
        return "Applied"
    if state.get("display")==digest(saved[0]):
        return "Applied the return screen"
    time.sleep(duration)
    with exclusive(), ExitStack() as stack:
        state=load()
        if state.get("screen_ticket")!=ticket or wired.discover()!=paths:
            return "Applied, skipped outdated return"
        device=wired.Wired(stack,paths,True)
        state.pop("screen_ticket",None)
        state.pop("display",None)
        state["last"]=time.time()
        store(state)
        protocol.apply(device,saved)
        state.update(display=digest(saved[0]),display_at=time.time(),last=time.time())
        store(state)
        return "Applied and returned"
