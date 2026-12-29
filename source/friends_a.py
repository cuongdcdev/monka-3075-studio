"""Byte, Bean and Boo, hand-pixelled for a 160 by 96 display."""

ANIMALS = ("penguin", "frog", "ghost")

# Half rows mirrored through the last pixel. A blank dot shows the sky.
_BYTE = """
........kkkkk
......kklllll
.....klvkkkkk
....klkkddddd
...klkddduudd
...kkddduuddd
..kkdddwwwddd
..kkddwwwwwdd
..kddwwwwwwwd
..kddwwwwwwww
..kddwwwwwwww
..kddwwwwwwww
..kddwwwwwwww
..kkddwwwwwww
...kdddccwwww
....kddddcccc
.....kkdddddd
.....kdkkwwww
.....kddwwwww
......kdwwwww
.......kkkkkk
"""
_BEAN = """
.............
.............
....kkkkk....
...kGGGGGkk..
..kGGHHGGGGkk
..kGHWWWWGGGG
..kGWWWWWWGGG
..kGWWWWWWGGG
..kGWWWWWWGGG
..kGGWWWWGGGG
.kGGGGGGGGGGG
.kGGGGGGGGGGG
.kGGGGGGGGGGG
..kGGGGGGGGGG
...kSGGGGGGGG
....kkSSGGGGG
.....kGGSSwww
.....kGSwwwww
.....kGSwwwww
......kSwwwww
.......kkkkkk
"""
_BOO = """
.............
........kkkkk
......kklllll
.....klwwwwww
....klwwwwwww
...klwwwwwwww
...klwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
..klwwwwwwwww
"""

def draw(animal, state, phase, box, sprite, star, x, y, accent):
    beat = (0, 1, 2, 1)[phase]
    byte, bean = animal == "penguin", animal == "frog"
    ghost = not (byte or bean)
    asleep = state == "sleep"
    working = state == "working"
    asking = state == "ask"
    happy = state in ("done", "break")
    error = state == "error"
    blink = state == "idle" and phase == 3
    if error:
        x += (-2, 1, -1, 1)[phase]
    if ghost:
        y -= min(y - 6, (1, 2, 1, 0)[phase])
    if asleep:
        y = 17 - beat
    cx = x + 37
    shades = {"G": "7fd773", "S": "399f76", "H": "bcfa85", "W": "fffbea"}
    rows = (_BYTE if byte else _BEAN if bean else _BOO).strip().splitlines()
    for j, half in enumerate(rows):
        for i, pixel in enumerate(half + half[-2::-1]):
            if pixel != ".":
                box(x + 3*i, y + 3*j, 3, 3, shades.get(pixel, pixel))

    if byte:
        # Headset with two tiny animated level meters.
        for side in (-1, 1):
            px = cx + 31*side - 6
            sprite(".kkkk.\nkvvvlk\nkvuuvk\nkvuuvk\nkvuuvk\nkvuuvk\nkvuuvk\nkvuuvk\n.kvvk.\n..kk..", px, y+23, 2)
            for j in range((1 + int(phase == 3)) if asleep else 2 + (phase*side) % 3):
                box(px+4, y+36-3*j, 4, 2, accent)
        box(cx-19, y+48, 39, 6, "k")
        box(cx-17, y+49, 35, 3, accent)
        sprite("kkk.\nkak.\nkaak\n.kk.", cx-7, y+51, 2)
    elif bean:
        # Lily pad and a four-petalled flower.
        box(cx-9, y+9, 18, 5, "k")
        box(cx-7, y+10, 14, 3, "399f76")
        sprite("..pp..\n..wp..\nppyypp\npryyrp\n..pr..", cx-6+(0, 1, 0, -1)[phase], y, 2)
        for side in (-1, 1):
            box(cx+side*4-1, y+29, 2, 3, "399f76")
    else:
        # Three draping scallops flow like a little sheet in the breeze.
        depths = (0, 1, 2, 2, 1, 0, -1)
        for i in range(21):
            height = depths[i%7] + (0, 1, 0, -1)[(phase+i//7)%4]
            depth = min(8, max(2, 4+height*2))
            px = x+6+i*3
            box(px, y+52, 3, depth, "l")
            box(px, y+52+depth, 3, 3, "k")
            if i in (0, 20):
                box(px, y+52, 3, depth, "k")
        sprite(".kkk.....kkk.\nkpppkkkkkpppk\nkprrkyyykrrpk\nkrrrkkkkkrrrk\n.kkk.....kkk.", cx-13, y+45, 2)
        # A tilted berry beret with a shiny gold button.
        sprite(".....kk......\n..kkkrrkkkk..\n.kppprrrrrrk.\nkprrrrrrrrrrk\nkrrrkkkkkkkk.\n.kkk.........", x+12, y, 2)
        star(x+28, y+6, "y", 2+beat//2)

    # A glance towards the laptop, tiny worried brows and closed sleepy lids.
    for side in (-1, 1):
        ex = cx + side*(16 if bean else 13)
        ey = y + (22 if bean else 29)
        if asking or working:
            ex += 2
            ey += 2 if working else -2
        if happy or blink or asleep:
            cy = ey + (1 if happy else 2)
            box(ex-4, cy-3 if happy else cy, 9, 3, "k")
            for dx in (-6, 4):
                box(ex+dx, cy if happy else cy-3, 3, 3, "k")
        elif error:
            sprite("kk..kk\n.kkkk.\n..kk..\n.kkkk.\nkk..kk", ex-6, ey-5, 2)
        else:
            box(ex-4, ey-4, 9, 9, "k")
            box(ex-3, ey-5, 7, 11, "k")
            box(ex-2, ey-3, 4, 4, "w")
            box(ex+1, ey+2, 2, 2, "u" if byte else "v")
            if asking and side == -1:
                box(ex-4, ey-9-beat, 8, 2, "k")
        bx = cx + side*(23 if bean else 19)
        by = y + (34 if bean else 36)
        box(bx-4, by, 9, 4, "p")
        box(bx-2, by, 2, 2, "c")

    if byte:
        beak = ".kkkkk.\nkhyyyhk\n.kfffk.\n..kkk.."
        if asking or state == "done" or error:
            beak = ".kkkkk.\nkhhhhhk\n.krrrk.\n.kfffk.\n..kkk.."
        sprite(beak, cx-7, y+32, 2)
    else:
        mouth = y+(35 if bean else 32)
        if asking or asleep or state == "break":
            sprite(".kkk.\nkrrrk\nkpppk\n.kkk.", cx-5, mouth, 2)
        elif error:
            sprite(".kk..kk.\nk..kk..k", cx-8, mouth+2, 2)
        elif happy:
            sprite("kkkkkkkkk\n.krrrrrk.\n.kpppppk.\n..kkkkk..", cx-9, mouth, 2)
        else:
            w = 9 if bean else 5
            box(cx-w, mouth+3, 2*w+1, 3, "k")
            for side in (-1, 1):
                box(cx+side*w-1, mouth, 3, 4, "k")
            if ghost:
                box(cx-3, mouth+4, 6, 3+beat, "r")

    for side in (-1, 1):
        px = cx + 20*side - 8
        py = min(67, y+51)
        if happy:
            px = max(28, min(99, cx+side*34-8))
            py = y + (39 - 3*beat if state == "done" else 45 - 5*beat)
        elif working:
            px += 8
            py -= 4 if phase%2 == (side+1)//2 else 0
        elif asking and side == 1:
            px -= 7
            py -= 10 + 2*beat
        elif error:
            py = y+36-beat
        elif asleep:
            px -= side*7
            py -= 3
        if bean:
            paw = ".kkkkkk.\nkGGGGGGk\nkGGGGGGk\nkGGGGGGk\nkGkGGkGk\n.k.kk.k."
            for j,row in enumerate(paw.splitlines()):
                for i,c in enumerate(row):
                    if c != ".":
                        box(px+2*i, py+2*j, 2, 2, shades.get(c, c))
        else:
            paw = "..kkkk..\n.kddddk.\nkddduudk\nkddddddk\n.kddddk.\n..kkkk.." if byte else "..kkkk..\n.kwwwwk.\nkwwwwwwk\nkwwwwwlk\n.kllllk.\n..kkkk.."
            sprite(paw, px, py, 2)
