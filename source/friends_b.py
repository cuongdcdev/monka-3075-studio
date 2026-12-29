"""Yuki, Boba and Ember. Each face is drawn from the left side up to the center."""

ANIMALS = ("fox", "hamster", "dragon")

# F is the coat, H the highlight, S the shadow, W the bib, and T its shadow.
_COATS = {
    "fox": dict(F="e2f5ff", H="ffffff", S="97b6ee", W="ffffff", T="b2d9ff"),
    "hamster": dict(F="ffb15e", H="ffdc8c", S="c96842", W="fff0c8", T="ffce98"),
    "dragon": dict(F="56ddba", H="aeffd2", S="2ca097", W="ffdd77", T="ffaf55"),
}

_HEAD = {
    "fox": """
..kk.........
..kdkk.......
.kddFFk......
.kSFHHFk.kkkk
.kSFppHFkFHHH
.kSFcppFFFFHF
.kFFcpFFFHFFF
..kFFFFFHFFFF
.kFFFFFFFFFFF
kkFFFFFFFWWFF
kHFFFWWWWWWHF
.kHWWWWWWWWWW
kHWWWWWWWWWWW
.kTWWWWWWWWWW
..kkTWWWWWWWW
....kkTTWWWWW
......kkkkkkk""",
    "hamster": """
.............
...kkk.......
..kHHFk..kkkk
.kHpppFkkHHHH
.kFcppFFHHFFF
.kFppFFFHFFFH
..kSFFFFFFFHW
..kFFFFFFFFWW
.kFFFFFFFFWWW
.kFFWFFFFWWWW
kFFWWWWWFFFFW
kFWWWWWWWWWWW
kWWWWWWWWWWWW
kTWWWWWWWWWWW
.kTWWWWWWWWWW
..kkTTTWWWWWW
....kkkkkkkkk""",
    "dragon": """
..kk........k
..kyk......ky
..kyhk..kkkhh
..kyhhkkHHHkk
..khfhFHHFFFF
kkkffFFFHFFHF
kHFkkFFFFFHFF
kFHHFFFSFFFFF
.kSSFSSFFFFFF
..kSSFFFFFFHH
.kFFFFFFFHHFF
.kFFFFFFHFFFF
.kFFFFFFFWWWW
..kFFFFWWWWWW
...kSSWWWWWWW
....kkTTTWWWW
......kkkkkkk""",
}

_BODY = """
..kkkkkkkkkkk
.kSFFWWWWWWWW
kSFFFWWWWWWWW
kSFFFWWWWWWWW
kSSFFWWWWWWWW
.kSSFTTTTTTTT
..kkkkkkkkkkk"""


def draw(animal, state, phase, box, sprite, star, x, y, accent):
    coat = _COATS[animal]
    bounce = (0, 1, 2, 1)[phase]
    cx = x + 37
    if state == "error":
        cx = min(77, cx + (-1, 1, -1, 1)[phase])
    sleepy = state == "sleep"
    happy = state in ("done", "break")

    def mirror(rows, top, size=3):
        for j, row in enumerate(rows.strip().splitlines()):
            for i, c in enumerate(row + row[-2::-1]):
                if c != ".":
                    left = cx - size//2 + (i-len(row)+1)*size
                    box(left, top+j*size, size, size, coat.get(c, c))

    # Tail behind the body. The fox's white tip sways, the flame flickers.
    if animal == "fox":
        sprite("..kkk....\n.kwwwk...\nkwwwwwk..\nklwwwwk..\n.klllwwk.\n.kullllk.\n..kuullkk\n...kkkkkk",
               28+phase, y+41-bounce*2, 2)
    elif animal == "dragon":
        sprite("kkk......\nkak......\nkuak.....\n.kuak..kk\n..kuaakak\n...kuuuuk\n....kkkkk",
               34, y+44, 2)
        sprite("....k..\n..kkrk.\n.krrrk.\nkrfhfrk\nkfhyhfk\n.khhhk.\n..kkk..",
               28+(1, 0, 1, 2)[phase], y+32-bounce, 2)
    mirror(_BODY, y+41, 3)
    mirror(_HEAD[animal], y)

    if animal == "fox":
        # Knotted cherry scarf with a brass star-shaped clasp.
        sprite("..kkk...\n.krrrk..\n.kprrrk.\n.kkrrrk.\n.krrrk..\nkrrrk...\nkrrkk...\n.kk.....",
               cx-26, y+44, 2)
        box(cx-20, y+48, 41, 7, "k")
        box(cx-18, y+49, 37, 4, "r")
        box(cx-16, y+49, 9, 2, "p")
        sprite("..k..\n.kyk.\nkywyk\n.kyk.\n..k..", cx-5, y+47, 2)
        star(cx+7, y+16, "u", 3)
        star(cx+7, y+16, "w", 1)
    elif animal == "hamster":
        # A two-leaf sprout nods with the hamster.
        sprite("kkk....kkk\nkaakk.kaak\n.kuakkuuuk\n..kuauk.k.\n...kkuk...\n....kk....",
               cx-11+phase, y-1+bounce, 2)
        for side in (-1, 1):
            for dy in (0, 4):
                box(cx + side*31-3, y+36+dy, 7, 2, "b")
        sprite("..kkk..\n.kwhhk.\n.kwhfk.\n.kwhfk.\n..khk..\n...k...", cx-7, y+49, 2)
    else:
        for dy in (53, 58):
            box(cx-11, y+dy, 23, 2, "f")
        for side in (-1, 1):
            box(cx+side*5-1, y+32, 3, 3, "d")
            box(cx+side*25-2, y+28, 3, 2, "u")
            box(cx+side*28-2, y+25, 3, 2, "u")

    # Expressions. A curious sideways glance, alternating typing, a sleepy
    # blink, a startled wince, and a closed-eye grin each have a distinct pose.
    for side in (-1, 1):
        ex = cx + side*(16 if animal != "hamster" else 14)
        ey = y + (23 if animal != "hamster" else 22)
        if state == "ask":
            ex += 2
            ey += side-bounce
        if state == "working":
            ex += 2
            ey += 2
        if sleepy or (state == "idle" and phase == 3):
            sprite("k...k\n.kkk.", ex-5, ey+4, 2)
        elif happy:
            sprite(".kkk.\nkk.kk\nk...k", ex-5, ey+1, 2)
        elif state == "error":
            rows = "kk...\n..kk.\n...kk\n..kk.\nkk..."
            if side > 0:
                rows = "\n".join(row[::-1] for row in rows.splitlines())
            sprite(rows, ex-5, ey, 2)
        else:
            sprite(".kkk.\nkwwkk\nkwwkk\nkkkkk\nkkkdk\n.kkk.", ex-5, ey, 2)
            if state == "ask":
                box(ex-4, ey-4, 7, 2, "d")
        box(cx+side*24-4, y+34, 9, 4, "p")
        box(cx+side*24-2, y+34, 2, 2, "c")

    if animal != "dragon":
        sprite("kkk\n.k.", cx-3, y+32, 2)
    if state in ("ask", "error"):
        sprite(".kk.\nkrrk\n.kk.", cx-4, y+37, 2)
    elif happy:
        sprite("kkkkk\nkrrrk\n.kpk.\n..k..", cx-5, y+37, 2)
    elif sleepy:
        box(cx-3, y+38, 7, 2, "k")
    else:
        if animal == "hamster":
            sprite("kwwk\n.kk.", cx-4, y+41, 2)
        sprite("k..k..k\n.kk.kk.", cx-7, y+37, 2)
    if animal == "dragon" and not sleepy:
        for dx in (-8, 5):
            sprite("ww\nw.", cx+dx, y+40, 2)
    if state == "error":
        sprite(".k.\nkuk\nkwk\n.k.", cx+21, y+12+2*phase, 2)
    if state == "break":
        # A steaming mug resting between the paws.
        box(cx-9, y+48, 19, 12, "k")
        box(cx-7, y+50, 15, 8, accent)
        box(cx-6, y+51, 2, 5, "w")
        box(cx-2, y+43-bounce, 2, 3, "w")
        box(cx+1, y+45-bounce, 2, 3, "w")

    for side in (-1, 1):
        px, py = cx+side*21, 65
        if state == "done":
            px, py = cx+side*29, y+37-2*bounce
        elif state == "break":
            px, py = cx+side*12, y+49
        elif state == "working":
            py -= 5 if phase % 2 == (side+1)//2 else 0
        elif state == "ask":
            px, py = cx+side*10, y+44
        elif animal == "hamster":
            px, py = cx+side*10, y+46
        elif sleepy:
            px, py = cx+side*15, y+43
        elif state == "error":
            px, py = cx+side*23, y+39+phase%2
        paw = ".kkkk.\nkwwwwk\nkwccwk\n.kcck.\n..kk.."
        if animal == "dragon":
            paw = ".kkkk.\nkaaaak\nkaaauk\n.kwwk.\n..kk.."
        sprite(paw, min(103, px-6), py, 2)
