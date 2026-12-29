"""Chips the party pup."""

from friends_c import paint

ANIMALS = ("partydog",)

_COLORS = {
    "G": "14dc9a",
    "H": "69ffd0",
    "S": "0bab84",
    "D": "131324",
    "Y": "ffed37",
    "O": "ffaf24",
    "A": "ed2440",
    "R": "c91c4a",
}

_CHIPS = """
.....kkkkkkkkk.....
...kkHGGGGGGGGkk...
..kHGGGGGGGGGGGGk..
..kGGGGGGGGGGGGGk..
.kHGGGGGGGGGGGGGGk.
.kGGGGGGGGGGGGGGGk.
.kGGGGGGGGGGGGGGGk.
.kGGGGGGGGGGGGGGGk.
.kGGGGGGGGGGGGGGGk.
..kGGGGGGGGGGGGGk..
..kSGGGGGGGGGGGSk..
...kSGGGGGGGGGSk...
....kGGGGGGGGGk....
"""
_EAR = """
.....kkk.
...kkHGGk
..kHGGGGG
.kHGGGk..
kGGGSk...
kGGSk....
.kSk.....
..k......
"""
_HAT = """
.....kkk.....
....kApAk....
....kAAAk....
.....kkk.....
.....kYk.....
....kOYOk....
....kYYYk....
...kYOYYYk...
...kYYOOYk...
..kYYYYYOOk..
..kOOYYYYYk..
.kYYYOOYYYYk.
.kYYYYYOOOYk.
kOOYYYYYYYYOk
.kkkkkkkkkkk.
"""
_BAG = """
k.k.k.k.k.k
kAArAAAAAAk
kRRRRRRRRRk
kArAAAAAAAk
.krAAYYAAk.
.kAAyYYOAk.
.kAAYYOAAk.
.kYYAAAYYk.
.kYYOAYYOk.
kAAOAAAOARk
kRRRRRRRRRk
kAAArAAAAAk
k.k.k.k.k.k
"""
_CRISP = ".kkkk.\nkyYYOk\nkYYOOk\n.kOOk.\n..kk.."
_PAW = ".kkkkk.\nkHGGGGk\nkGGGGGk\nkSGGGSk\n.kSSSk.\n..kkk.."


def _chips(state, phase, box, star, cx, beat, sway):
    def art(rows, x, y, size=2, flip=False):
        paint(box, _COLORS, rows, x, y, size, flip)

    working = state == "working"
    done = state == "done"
    asleep = state == "sleep"
    error = state == "error"
    asking = state == "ask"
    eating = state == "break"
    top = 33 - beat + (8 if asleep else 0)
    if error:
        cx += sway
    art("kGGGGGGGGGk\nkGGGGGGGGGk\nkGGGGGGGGGk\nkSSSSSSSSSk\n.kkkkkkkkk.", cx - 16, 65, 3)
    art(_CHIPS, cx - 28, top, 3)
    for side in (-1, 1):
        art(_EAR, cx - 42 if side < 0 else cx + 16, top - 1 + sway, 3, side > 0)
        ex, ey = cx + side * 11, top + 17
        if asleep or (state == "idle" and phase == 3):
            eyes = "D....D\n.DDDD."
        elif eating or (done and phase == 3):
            eyes = ".DDD.\nD...D"
        elif error:
            eyes = "D...D\n.D.D.\n..D..\n.D.D.\nD...D"
        else:
            eyes = ".DDD.\nDDDDD\nDDDDD\nDDDDD\n.DDD."
            if asking or done:
                ex += 2
                ey -= 1
            elif working:
                ex += 1
            if asking:
                box(ex - 3, ey - 7 - (beat if side > 0 else 0), 6, 2, "k")
        art(eyes, ex - len(eyes.splitlines()[0]), ey - 4)
        box(cx + side * 17 - 3, top + 24, 6, 3, "p")
    art(_HAT, cx - 13 + sway, top - 21)
    art(".DDD.\nDDDDD\n.DDD.\n..D..", cx - 5, top + 22)
    if error or asking:
        mouth = ".DDD.\nDrrrD\n.DDD."
    elif eating or (done and phase in (1, 2)):
        mouth = "DDDDDDD\n.DDDDD.\n.DpppD.\n..DDD.."
    else:
        mouth = "D..D..D\n.DDDDD."
    art(mouth, cx - len(mouth.splitlines()[0]), top + 28)
    if working:
        for i in range(2):
            art(_PAW, cx - 28 + 19 * i, 69 - (4 if (phase + i) % 2 else 0))
        return
    # Outstretched arms, then the bag and the snack on top of the paws.
    for side in (-1, 1):
        px = cx + side * 33
        py = 63 - beat
        if asleep:
            px, py = cx + side * 14, 70
        elif side < 0:
            art(_BAG, cx - 43, 55 - beat)
            px = cx - 22
        elif asking or eating:
            px = cx + 19 - (4 if eating else 2) * beat
            py += beat if eating else -beat
        elif done or error:
            py -= 3 * beat
        if not asleep and abs(px - cx) > 12:
            elbow = cx + side * 12
            box(min(elbow, px), py + 2, abs(elbow - px), 10, "k")
            box(min(elbow, px), py + 2, abs(elbow - px), 7, _COLORS["G"])
        art(_PAW, px - 7, py)
        if side > 0:
            snack_x = px - (10 if eating else 4) + sway
            snack_y = py - 7

    if done:
        # The crisp disappears on the last frame as Chips bites down.
        if phase < 3:
            dx, dy = ((34, 23), (27, 10), (6, 27))[phase]
            art(_CRISP, cx + dx - 6, top + dy)
    elif error:
        for i in range(2):
            step = (phase + i * 2) % 4
            art(_CRISP, cx - 40 + 6 * step, (49, 39, 46, 63)[step])
    elif not asleep:
        art(_CRISP, snack_x, snack_y)
    if eating:
        star(cx + 29, top + 16, "y", 2 + beat)


def draw(animal, state, phase, box, sprite, star, x, y, accent):
    beat = (0, 1, 2, 1)[phase]
    sway = (0, 1, 0, -1)[phase]
    _chips(state, phase, box, star, min(73, x + 35), beat, sway)
