"""Original pixel puppy and tabby for the desk companion display."""

ANIMALS = ("dog", "cat")

DOG = """
...kkk.............kkk...
..kfffkk.........kkfffk..
..kfhhffkkkkkkkkkffhhfk..
..kfhppfhhhhhwhhhhfpphfk.
.kfhpppfhhhhhwhhhhfppphk.
.kfhppffhfffwwwfffhffphk.
.kfffffffhhhwwwhhhfffffk.
.kffffffffffwwwffffffffk.
.kfffffffffwwwwwfffffffk.
kfffffffffwwwwwwwfffffffk
kfffffffwwwwwwwwwwwfffffk
kwwfffwwwwwwwwwwwwwfffwwk
kwwwwwwwwwwwwwwwwwwwwwwwk
.kwwwwwwwwwwwwwwwwwwwwwk.
..kccwwwwwwwwwwwwwwwcck..
....kkccccccccccccckk....
......kkkkkkkkkkkkk......
"""
CAT = """
..kk.................kk..
..kfkk.............kkfk..
..khhfkk.........kkfhhk..
..khppffkkkkkkkkkffpphk..
..khpppfhsshsshsshfpphk..
..kfpfffhsshsshsshfffpk..
.kfffffffssffffssffffffk.
.kfffffffffffffffffffffk.
.kssfffffffffffffffffssk.
kfffffffffffffffffffffffk
kssffffffwwwwwwwffffffssk
kffffffwwwwwwwwwwwffffffk
kffffwwwwwwwwwwwwwwwffffk
.kwwwwwwwwwwwwwwwwwwwwwk.
..kccwwwwwwwwwwwwwwwcck..
....kkccccccccccccckk....
......kkkkkkkkkkkkk......
"""


BIB = """
..kkkkkkkkkkkkkk..
.kffwwwwwwwwwwffk.
kfffwwwwwwwwwwfffk
kfffwwwwwwwwwwfffk
.ksswwwwwwwwwwssk.
..kkkkkkkkkkkkkk..
"""
PAW = """
.kkkk.
kwwwwk
kwwwwk
.kcck.
..kk..
"""
PAD = """
..kkkk..
.kwwwwk.
kwpwwpwk
kwwppwwk
kwppppwk
.kcwwck.
..kkkk..
"""
# Both tails are drawn behind the body. Moving only the upper rows
# keeps the base planted while the tip wags from side to side.
TAILS = {
    "dog": """
..kkk
.kwwwk
kwwwwwk
kwwwwck
kwwcwffk
kcffhffk
kffhhffk
kffhhfffk
.kffffffkk
.kfffffffkk
..ksfffffffkkk
...kssffffffsk
....kksssssskk
......kkkkkk
""",
    "cat": """
.kkkk
kffffk
kffhfk
kssssk
.kfffk
.kfffk
.ksssk
.kfffk
.kffffk
..kffsskk
..kffssffkkkk
...ksfffffffsk
....kksssssskk
......kkkkkk
""",
}


def draw(animal, state, phase, box, sprite, star, x, y, accent):
    phase %= 4
    bounce = (0, 1, 2, 1)[phase]
    sleeping = state == "sleep"
    startled = state == "error"
    typing = state == "working"
    cat = animal == "cat"
    # A small shiver on error. The sleeping head settles onto the paws.
    if startled:
        x += (0, -2, 0, 2)[phase]
    body_y = min(15, y)
    wag = (0, 3, 5, 2)[phase] if cat else (0, 5, 2, -1)[phase]
    if sleeping:
        wag = 3 + bounce // 2
    for i, row in enumerate(TAILS[animal].strip().splitlines()):
        dx = round(wag * (13-i) / 13)
        dy = (4 if sleeping else abs(dx) // 2) + ((13-i) // 2 if cat else 0)
        sprite(row, x-11+dx, body_y+32+2*i+dy, 2)

    sprite(BIB, x+10, body_y+46, 3)
    box(x+16, body_y+46, 44, 6, "k")
    box(x+18, body_y+47, 40, 4, accent)
    box(x+34, body_y+50, 8, 5, "k")
    box(x+35, body_y+50, 6, 4, "y")
    if sleeping:
        y = 24 - bounce
    sprite(CAT if cat else DOG, x, y, 3)

    # Faces. The gaze tracks the prompt or looks down at the keys.
    closed = sleeping or state == "break" or (state == "idle" and phase == 3)
    for side in (-1, 1):
        ex, ey = x+37+side*17, y+23
        if startled:
            for i in range(3):
                box(ex-side*i*3, ey+4-i*3, 5, 3, "k")
                box(ex-side*i*3, ey+4+i*3, 5, 3, "k")
        elif closed or state == "done":
            box(ex-5, ey+(4 if closed else 0), 10, 3, "k")
            for dx in (-6, 4):
                box(ex+dx, ey+(1 if closed else 3), 3, 3, "k")
        else:
            ex += 2 if state in ("ask", "working") else 0
            ey += 3 if typing else -2 if state == "ask" else 0
            box(ex-4, ey, 9, 10, "k")
            box(ex-3, ey+8, 7, 3, "k")
            box(ex-3, ey+1, 4, 4, "w")
            box(ex+1, ey+7, 2, 2, "b")
            if state == "ask":
                box(ex-4, ey-5-(bounce if side == 1 else 0), 8, 2, "b")
        box(x+33+side*25, y+34, 9, 4, "p")
        if cat:
            for dy in (30, 36):
                box(x+31+side*34, y+dy, 12, 2, "b")

    sprite("..kkk..\n...k...\n.k.k.k.\n..kkk..", x+27, y+30, 3)
    if state == "break":
        # A yawn expands and closes at the top of the stretch.
        size = 2*bounce
        box(x+34-size, y+37, 7+2*size, 4+size, "k")
        box(x+36-size, y+40+size, 3+2*size, 2, "p")
    elif state == "ask":
        box(x+34, y+38, 7, 6, "k")
        box(x+36, y+40, 3, 3, "p")
    elif startled:
        sprite("..l..\n..l..\n.lll.\nlwlll\nlwllu\n.uuu.", x+60, y+10+phase*2, 2)
        box(x+32, y+38, 11, 6, "k")
        box(x+34, y+41, 7, 2, "r")
    elif not cat and not sleeping:
        box(x+33, y+39, 9, 4+bounce, "k")
        box(x+35, y+39, 5, 3+bounce, "r")

    for side in (-1, 1):
        px, py = x+29+side*23, 66
        if state in ("done", "break"):
            lift = 3*bounce if state == "done" else 5*bounce
            sprite(PAD, x+29+side*34, y+36-lift, 2)
            continue
        if typing:
            # Both paws stay visible to the left of the laptop lid.
            px = x+(8 if side == -1 else 28)
            if phase % 2 == (side+1)//2:
                py -= 5
            else:
                star(px-3, py+7, accent, 2)
        elif sleeping:
            px = x+29+side*16
        elif startled:
            px = x+29+side*24
            py = y+37-bounce
        elif state == "ask" and side == 1:
            px -= 7
            py -= 5+bounce
        sprite(PAW, px, py, 3)
