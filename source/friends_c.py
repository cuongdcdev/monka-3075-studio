"""Miso and Hehe, drawn from the middle of the face outwards."""

ANIMALS = ("shihtzu", "panda")

_COLORS = {
    "F": "e59a57",
    "H": "ffca82",
    "S": "ae5d40",
    "W": "fffdf0",
    "T": "efc9a5",
    "L": "c3a6ff",
    "V": "8660c2",
    "B": "302b47",
    "D": "151326",
    "R": "9295ca",
    "C": "c7d2ef",
    "A": "fa3f53",
}


def paint(box, colors, rows, x, y, size=2, flip=False):
    """Draw sprite rows with a local palette layered over the scene colors."""
    for j, row in enumerate(rows.strip().splitlines()):
        for i, pixel in enumerate(row[::-1] if flip else row):
            if pixel != ".":
                box(x + i * size, y + j * size, size, size, colors.get(pixel, pixel))


# Half silhouettes, including the centre column.
_MISO = """
..........kkkkk
.......kkkwwWWW
.....kkFHwwWWWW
....kFHHwWWwWWW
...kHHFkwFwFwwW
..kHFFkFFFHHFwW
..kFFSkFFFFFFwW
..kFHSFFFFFFFwW
.kFFFSFFFFFFwwW
.kFHFSFFFFwwwWW
.kFHFSkFwwwWWWW
kFFFSkwWWWWWWWW
.kFSSkwWWWwWWWW
kFSFkwWTwWWwWWW
kSkSkTwwTwwTwww
.k.k.kTkTwkTwTT
......k.kk.kkkk
"""
_HEAP = (
    "kFFHFSFFFFwwwWW",
    "kFHFFSkFwwwWWWW",
    "kFFFFkwWWWWWWWW",
    "kSFFkwWwWWwWWWW",
    "kFSkwWwTwWWwWWW",
    "kSkwTwwTwTwTwww",
    ".kkkTwkTwkTwTTT",
    "....kk.kk.kkkkk",
)
_HEHE = """
...kkkk......
..kRRRBk.....
.kRBBBBBkkkkk
.kRBBBBkWWWWW
.kBBBDkWWWWWW
.kBBkWWWWWWWW
..kkWWWWWWWWW
..kWWWWWWWWWW
.kWWWWWWWWWWW
.kWWWWWWWWWWW
.kWWWWWWWWWWW
.kWWWWWWWWWWW
.kCWWWWWWWWWW
.kCWWWWWWWWWW
..kCWWWWWWWWW
..kCCWWWWWWWW
...kkCCWWWWWW
.....kkCCCCCC
.......kkkkkk
"""
_BOW = """
.kkk.......kkk.
kLLLkk...kkLLLk
kLWLLLkkkLLLWLk
kLLVVkLWLkVVLLk
kVLLLkLLLkLLLVk
.kVLkkVVVkkLVk.
..kk..kkk..kk..
"""
_TEA = """
kkkkkkkkkkkk
kwwwwwwwwwwk
kbbbbbbbbbbk
kawaaaaaaauk
.kawaaaaauk.
.kaaaaaaauk.
..kkkkkkkk..
"""
_PAW = "..kkkk..\n.kWWWWk.\nkWWWWWWk\nkwTwwTwk\n.kTTTTk.\n..kkkk.."
_GRIN = """
kk...........kk
.kkkkkkkkkkkkk.
.kDWWCWWWCWWDk.
..kDWWWWWWWDk..
...kkkkkkkkk...
""".strip()
_GRIP = "..kkkk..\n.kRRBBk.\nkBBBBBDk\nkBDBDBDk\n.kDDDDk.\n..kkkk.."


def draw(animal, state, phase, box, sprite, star, x, y, accent):
    beat = (0, 1, 2, 1)[phase]
    sway = (0, 1, 0, -1)[phase]
    miso = animal == "shihtzu"
    asleep = state == "sleep"
    working = state == "working"
    asking = state == "ask"
    done = state == "done"
    resting = state == "break"
    error = state == "error"
    blink = state == "idle" and phase == 3
    cx = 72 if miso else x + 36
    if error:
        cx += -abs(sway) if miso else 2 * sway

    def art(rows, left, top, flip=False):
        paint(box, _COLORS, rows, left, top, flip=flip)

    def mirror(rows, top, size=3):
        for j, row in enumerate(rows.strip().splitlines()):
            full = row + row[-2::-1]
            paint(box, _COLORS, full, cx - len(full) * size // 2, top + j * size, size)

    body = "...kkkkkkk\n..kFFwwwww\n.kFFwwWWWW\n.kFSwwwwww\n..kSTTTTTT\n...kkkkkkk"
    if not miso:
        body = "...kkkkkkk\n..kRRBBBBB\n.kBBBBBWWW\n.kBBDDDWWW\n..kDDDDCCC\n...kkkkkkk"
    mirror(body, 60 - (2 * beat if done else 0))

    if miso:
        # The tuft bobs ahead of the ribbon. The ears splay on the desk.
        top = 22 - beat + (2 if working else 0)
        if done:
            top -= beat
        if asleep:
            top = 32 - beat
        for j, row in enumerate(_MISO.strip().splitlines()):
            if asleep and j >= 9:
                row = _HEAP[j - 9]
            full = row + row[-2::-1]
            drift = sway * (max(0, j - 12) // 3)
            # Fold the crown down while the chin stays planted on the desk.
            fold = max(0, 6 - j) if asleep else 0
            paint(box, _COLORS, full, cx - 43 + drift, top + j * 3 + fold, 3)
        knot = top + 6 if asleep else top
        art(
            "..kkk.kk..\n.kWWWkWWk.\nkTwwWWWwTk\n.kTwwwwTk.\n..kkTTkk..",
            cx - 10 + 2 * sway,
            knot - 8,
        )
        art(_BOW, cx - 15 + sway, knot - 2 - sway)
        for side in (-1, 1):
            ex = cx + side * 14 + (1 if asking or working else 0)
            ey = top + 22 + (1 if working else -side if asking else 0)
            closed = asleep or blink or resting
            if closed:
                eyes = "k....k\n.kkkk."
            elif done:
                eyes = ".kkkk.\nkk..kk\nk....k"
            elif error:
                eyes = "kk..kk\n.kkkk.\n..kk..\n.kkkk.\nkk..kk"
            else:
                eyes = ".kkk.\nkWWkk\nkWWkk\nkkkkk\nkkkdk\n.kkk."
            art(eyes, ex - len(eyes.splitlines()[0]), ey - (2 if closed else 5))
            if asking:
                box(ex - 4, ey - 9 - beat, 8, 2, "b")
            box(cx + side * 19 - 4, top + 30, 8, 4, "p")
            box(cx + side * 19 - 2, top + 30, 2, 2, "c")
            art(
                "...TT.\n..Tw..\n.Tw...\nTw....",
                cx - 20 if side < 0 else cx + 8,
                top + 34,
                side > 0,
            )
        art(".kkkkk.\nkkddkkk\nkkkkkkk\n.kkkkk.\n...k...", cx - 7, top + 25)
        if asking or error:
            mouth = ".kkkk.\nkrpprk\n.kkkk."
        elif resting:
            mouth = ".kkk.\nkrrrk\nkrprk\n.kkk."
        elif asleep or working:
            mouth = "k..k..k\n.kk.kk."
        else:
            mouth = "k..k..k\n.kkkkk.\n.krprk.\n..krk..\n..kkk.."
        art(mouth, cx - len(mouth.splitlines()[0]), top + 34)
        if error:
            sprite("..l..\n.lll.\nlwlll\nlwllu\n.uuu.", cx + 24, top + 8 + 2 * beat, 2)
    else:
        top = y - 2
        if asleep:
            top = 22 - beat
        elif done:
            top = 14 - 2 * beat
        mirror(_HEHE, top)
        # The eye masks slope down towards the cheeks.
        for side in (-1, 1):
            ex, ey = cx + side * 14, top + 27
            art(
                "...kkkkk.\n.kkDDDDDk\nkBDDDDDDk\nkBDDDDDDk\nkBDDDDDk.\nkBDDDkk..\n.kkkk....",
                ex - 9,
                ey - 6,
                side > 0,
            )
            if done:
                eyes = ".WWWW.\nWW..WW"
            elif asleep or blink:
                eyes = "W....W\n.WWWW."
            elif error:
                eyes = ".WWW.\nWWDWW\nWWDWW\n.WWW."
            elif asking or working:
                eyes = ".WWWWW\n.WWDDW\n..WDD."
            else:
                eyes = "WWDDWW\n.WDDW."
            art(eyes, ex - 6, ey - (4 if error else 2) + (1 if working else 0))
            if state in ("idle", "break") and not blink:
                box(ex - 5, ey - 3, 10, 1, "w")
            if not asleep:
                brow = ey - 11 - (beat if asking else 1 if side > 0 else 0)
                art(".kkkk.\nkk....", ex - 6, brow, side > 0)
            for dx in (-5, 0, 5):
                for i in range(3):
                    box(ex + side * 6 + dx - i, ey + 8 + 2 * i, 2, 2, _COLORS["A"])
        if asleep:
            mouth = "k....k\n.kkkk."
        elif error or asking:
            mouth = ".kkkk.\nkDDDDk\nkDppDk\n.kkkk."
        else:
            mouth = _GRIN
        art(mouth, cx - len(mouth.splitlines()[0]), top + 37)
        # The desk bars stay anchored while the panda moves behind them.
        if state in ("idle", "error", "done"):
            for side in (-1, 1):
                for distance in (27,) if done else (27, 40):
                    left = 73 + side * distance
                    for j in range(24):
                        if done and abs(j - 11) < 2 * beat:
                            continue
                        shift = max(0, 10 - abs(j - 11)) * beat // 2 if done else 0
                        bx = left + side * shift
                        box(bx - 1, 10 + j * 3, 3, 3, "k")
                        box(bx - 1, 10 + j * 3, 1, 3, "v")
                if done and beat:
                    star(73 + side * 28, 39, "y", beat + 1)
        if resting:
            mug = top + 49 - 2 * beat
            sprite(_TEA, cx - 12, mug, 2)

    for side in (-1, 1):
        px, py = cx + side * 21, 67
        paw = _PAW if miso else _GRIP
        if working:
            px = cx - 12 + side * 11 + sway
            py -= 4 if phase % 2 == (side + 1) // 2 else 0
        elif asleep:
            px -= 6 * side
            py = 70 + side * sway
        elif asking:
            px -= side * 8
            py -= (4 + 2 * beat if side > 0 else 0) + sway
        elif not miso:
            if resting:
                px, py = cx + side * 15, mug + sway
            else:
                px = 73 + side * (27 + (4 * beat if done else 0))
                py = top + 37 + side * sway - (2 * beat if done else 0)
        elif done or resting or error:
            paw = ".kkkkkk.\nkWWWWWWk\nkWpWWpWk\nkWWppWWk\nkwppppwk\n.kTTTTk.\n..kkkk.."
            px = cx + side * 31
            py = top + 26
            if done:
                py = top + 31 - beat * 3
            elif resting:
                py = top + 42 - beat * 4
        art(paw, px - 8, py)
