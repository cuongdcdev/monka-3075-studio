"""Scarlet, captain in a plum and crimson uniform."""

from friends_c import paint

ANIMALS = ("captain",)

_COLORS = {
    "D": "161329",
    "V": "351d3d",
    "P": "512749",
    "L": "87426e",
    "M": "d568a2",
    "B": "98183d",
    "R": "d31947",
    "A": "ff4664",
    "T": "ed9596",
    "F": "ffd1bc",
    "W": "fffaf0",
    "C": "a685ab",
    "G": "423554",
    "S": "bc2145",
}

# Parting above the right eye, with a long lock curling back across the brow.
_CROWN = """
............kkkkkkkkkk............
.........kkkMLLLPPPPPLkkk.........
.......kkMLPPPVVPPPVVPPLLkk.......
......kMLPPVVPPPLPVPPPVVPLLk......
.....kLPPVPPLLLPVVPLLLPPVVPPk.....
....kLPPVPLPPPPVPPVPPPLLPVVPVk....
...kLPPVPLPPVVPPLPVVVPPLPPVVPVk...
...kPPVPLPPVPLPPVVPP.VVPPPPVVPk...
..kLPPVPPVVPLPPVVPV...VVPPLPPVPk..
..kLPVPLV.....VPVVPV....VPPPPVPk..
.kMPPVPP......VPVVPV.....VPPPPVVk.
.kLPPVP........V.VPV......VPPLPVk.
.kLPVPPV.........VV........VPPPVk.
kMPVVPPV........VV.........VPPVPVk
kLPVPPV.........V...........VPPPVk
kLPVPPV.....................VPPLMk
kLPVPPV.....................VPPLMk
"""
_LEFT = """
....kMPVPPVVVVVVV
....kLPVPPVVVVVVV
...kMPVPPPVVVVVVV
...kLPVPPPVVVVVVV
...kLPVPPPVVVVVVV
...kLPVPPPVVVVVVV
...kLPVPPPVVVVVVV
...kLPVPPPVVVVVVV
...kLPVPPPVVVVVVV
...kLPVPPPVVVVVVV
...kLPVPPPVVVVVVV
..kMPPVPPBVVVVVVV
..kLPVPBBBVVPVVVV
..kLPVBBRBVVPVVVV
..kMPVBRRBVVPVVVV
.kMPVBBRRBVPVVVVV
.kMBVBRRBVPPVVVVV
.kABVBRRBVPVVVVVV
.kAVBRRBVPVVVVVVV
.kRkBRRBVPVVVVVVV
.kkkBRBVVVVVVVVVV
...kRBk..........
...kRk...........
...kk............
"""
_RIGHT = """
VVVVVVVVVPPVPk
VVVVVVVVVPPVPLk
VVVVVVVVVPPVPLk
VVVVVVVVVPPVPLk
VVVVVVVVVPPVPLk
VVVVVVVVVPPVPLk
VVVVVVVVVPPVPPMk
VVVVVVVVVPPVPPMk
VVVVVVVVVVPPVPPMk
VVVVVVVVVVPPVPPMk
VVVVVVVVVVPPPVPBMk
VVVVVVVVPVVPPVBBBMk
VVVVVVVVPVVPPBVBBAkk
VVVVVVVVPPVPBBBVBBRk
VVVVVVVVVPVVBRBBkkkk
VVVVVVVVVPPVBRRBkk
VVVVVVVVVVPVVBRRBMk
VVVVVVVVVVPBVVBRRRMk
VVVVVVVVVVVBBVVVBBRk
VVVVVVVVVVVBRBVkkkk
VVVVVVVVVVVBRRAk
...........kBRRAk
............kkRAk
..............kRk
"""
_COAT = """
.........kkkkkkkkk.........
.......kkBWWkWkWWBkk.......
....khyhDWWkkDkkWWDhyhk....
..khyyhDDDWkDDDkWDDDhyyhk..
.kARRDyDDDWwkDkwWDDDyDRRAk.
kARBDDByDDDWWDWWDDDyDDDBRAk
kRBDDDDByDDDWdWDDDyBDDDDBRk
kBDDDDDDByDDWDWDDyBDDDDDDBk
.kkkkkkkkkkkkkkkkkkkkkkkkk.
"""
_FLOWER = """
....yy...
...yWh...
yy.hyh.yy
hyhhAhhyh
..hAWAh..
..yhAhh..
.ywh.hyh.
.yh...yy.
"""
_LENS = """
kk..................
.kkkkkkkkk..........
..k.......kkkkkkkkkk
..k...............k.
...k..............k.
...k.............k..
....kk.........kk...
......kkkkkkkkk.....
"""
_REST = """
...kkkkk.
..kCGGGGk
.kCGDDCGk
kCGkGGkDk
kGkGGkGDk
.kDkkDkk.
..k..k...
"""
_PUSH = """
........kkkk
......kkCCGk
.....kCGGkk.
....kCGDk...
..kkCGDk..kk
.kCCGGk..kCk
.kGGkGGkkGGk
kCGDkCGGGGk.
kGCGDkkGGk..
kDGkDDGGk...
kDDGGGGk....
kDGGkkk.....
kDGk........
"""
_PEACE = """
.kk....kk.
kCGk..kCk.
.kGk.kCGk.
.kGkkGGk..
..kGGGk...
.kkCGGkk..
kCGkkCGGk.
kGGGGkkGk.
.kDGGGGk..
..kDDkk...
...kk.....
"""


def draw(animal, state, phase, box, sprite, star, x, y, accent):
    def art(rows, left, top, flip=False):
        paint(box, _COLORS, rows, left, top, flip=flip)

    beat = (0, 1, 2, 1)[phase]
    wind = (0, 1, 0, -1)[phase]
    asleep = state == "sleep"
    push = state in ("ask", "working")
    done = state == "done"
    error = state == "error"
    closed = state in ("sleep", "break") or (state == "idle" and phase == 3)
    cx = 71 + (wind if error else min(1, x - 37))
    top = 12 - beat + (3 if asleep else 1 if state == "working" else 0)

    # Flow from the temples outwards. Only the tips follow the breeze.
    for j, line in enumerate(_RIGHT.strip().splitlines()):
        offset = wind * min(2, j // 6)
        art(line, cx + 2 + offset, top + 20 + 2 * j)
    art(_LEFT, cx - 40, top + 20)
    box(cx - 14, top + 20, 25, 44, _COLORS["V"])
    box(cx - 6, top + 43, 12, 13, _COLORS["T"])
    box(cx - 4, top + 51, 9, 5, _COLORS["F"])
    art(_COAT, cx - 27, 65)

    # Jawline, cheek shadow and chin.
    widths = (16, 19, 20, 21, 21, 21, 21, 21, 21, 21, 21, 20, 19, 17, 15, 12, 9, 6)
    for j, half in enumerate(widths):
        row = top + 14 + 2 * j
        box(cx - half, row, 2 * half, 2, _COLORS["T"])
        box(cx - half + 2, row, 2 * half - 3, 2, _COLORS["F"])
    art(_CROWN, cx - 34, top)
    art(_FLOWER, cx + 16, top + 8)

    for side in (-1, 1):
        ex, ey = cx + 10 * side, top + 22
        brow = ey - 4 - (beat if side > 0 and state == "ask" else 0)
        for i in range(3):
            box(ex + side * (4 - 4 * i) - 2, brow + i, 5, 1, _COLORS["D"])
        wink = done and side < 0
        if closed:
            eyes = "k.....k\n.kkkkk."
        elif wink:
            eyes = "..kkkk.\nkk....k"
        elif error:
            eyes = ".kkkkk.\nkWWWWWk\nkWRDRWk\nkWRDRWk\nkWRAAWk\n.kkkkk."
        else:
            eyes = "....DDD\n.DDDDDD\n.DSDDRW\n.WRDDRW\n.WRAAR.\n..SSS.."
            box(ex + side * 7 - 2, ey - 1, 4, 2, _COLORS["D"])
        art(eyes, ex - 7, ey + (4 if closed or wink else 0), side < 0)
        if not (closed or error or wink):
            box(ex - 2, ey + 4, 2, 2, _COLORS["W"])
        box(cx + side * 13 - 3, top + 36, 6, 2, "p")
        if not (push and side < 0):
            art(".y.\n.h.\n.h.\n.y.\nyhy\nywy\n.h.\n.y.", cx + side * 24 - 3 + wind, top + 32)

    box(cx + 11, top + 41, 2, 2, "k")
    mouth = ".....SS\nSSSSSR.\n..rRp.."
    if state == "ask" or error:
        mouth = ".SSS.\nSRprS\n.SSS."
    elif closed and state != "idle":
        mouth = "S...S\n.SSS."
    art(mouth, cx - len(mouth.splitlines()[0]), top + (42 if asleep else 41))

    # The thin lower rims sit just below the lashes. The index finger lifts both lenses.
    gy = top + (34 if asleep else 33)
    if push:
        gy -= beat
    for side in (-1, 1):
        left = cx - 22 if side < 0 else cx + 2
        paint(box, _COLORS, _LENS, left, gy - 1, 1, side > 0)
    box(cx - 3, gy + 2, 6, 1, "k")
    for side in (-1, 1):
        px, py = cx + 25 * side, 69
        if push and side < 0:
            art(_PUSH, cx - 42, gy - 2)
            star(cx - 18 + wind, gy, "w", 2 + beat)
        elif done and side > 0:
            art("..kkkk.\n.kCGGDk\n.kGGDDk\nkGGDDk.\nkDDDDk.\n.kkkk..", cx + 24, 58 - beat)
            art(_PEACE, cx + 23, 41 - beat * 2)
        else:
            if error:
                px, py = cx + side * 26, 49 - beat
            elif state == "break":
                px, py = cx + side * 18, 59 - beat * 2
            elif asleep:
                px, py = cx + side * 10, 69
            art(_REST, px - 9, py, side > 0)
