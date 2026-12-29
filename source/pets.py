"""Tiny desk companions drawn at native 160 x 96 resolution. No external assets."""
from functools import lru_cache
from struct import pack

import unicodedata

import friends_classic
import friends_a
import friends_b
import friends_c
import friends_d
import friends_e

STATES = ("idle", "working", "ask", "done", "break", "sleep", "error")
DRAW = {animal: group.draw for group in (friends_classic, friends_a, friends_b,
                                        friends_c, friends_d, friends_e)
        for animal in group.ANIMALS}
ANIMALS = tuple(DRAW)
NAMES = {"mochi":"dog", "pip":"cat", "byte":"penguin", "bean":"frog",
         "boo":"ghost", "yuki":"fox", "boba":"hamster", "ember":"dragon",
         "miso":"shihtzu", "hehe":"panda", "chips":"partydog", "scarlet":"captain"}
PALETTE = {
    "k":"211b36", "b":"794247", "f":"f39a49", "h":"ffca68",
    "s":"c3633b", "w":"fff3d5", "c":"ffccae", "p":"ff8493",
    "r":"fa5167", "a":"80efc3", "v":"7072bb", "l":"b5c8ff",
    "d":"3c3863", "u":"5486ab", "y":"ffe77c",
}
# 5 by 7 hand-lettered status display.
LETTERS = {
    "A":[14,17,17,31,17,17,17], "B":[30,17,17,30,17,17,30],
    "C":[15,16,16,16,16,16,15], "D":[30,17,17,17,17,17,30],
    "E":[31,16,16,30,16,16,31], "G":[15,16,16,19,17,17,15],
    "H":[17,17,17,31,17,17,17], "I":[14,4,4,4,4,4,14],
    "K":[17,18,20,24,20,18,17], "L":[16,16,16,16,16,16,31],
    "N":[17,25,25,21,19,19,17], "O":[14,17,17,17,17,17,14],
    "P":[30,17,17,30,16,16,16], "R":[30,17,17,30,20,18,17],
    "S":[15,16,16,14,1,1,30], "T":[31,4,4,4,4,4,4],
    "U":[17,17,17,17,17,17,14], "W":[17,17,17,21,21,21,10],
    "Y":[17,17,10,4,4,4,4], " ":[0]*7, "!":[4,4,4,4,4,0,4],
    "?":[14,17,1,2,4,0,4],
}
LETTERS.update({
    "F":[31,16,16,30,16,16,16], "J":[7,2,2,2,18,18,12],
    "M":[17,27,21,21,17,17,17], "Q":[14,17,17,17,21,18,13],
    "V":[17,17,17,17,17,10,4], "X":[17,17,10,4,10,17,17],
    "Z":[31,1,2,4,8,16,31], "0":[14,17,19,21,25,17,14],
    "1":[4,12,4,4,4,4,14], "2":[14,17,1,2,4,8,31],
    "3":[30,1,1,14,1,1,30], "4":[2,6,10,18,31,2,2],
    "5":[31,16,16,30,1,1,30], "6":[14,16,16,30,17,17,14],
    "7":[31,1,2,4,8,8,8], "8":[14,17,17,14,17,17,14],
    "9":[14,17,17,15,1,1,14], ":":[0,4,4,0,4,4,0],
    "-":[0,0,0,31,0,0,0], ".":[0,0,0,0,0,6,6], "/":[1,2,2,4,8,8,16],
    "+":[0,4,4,31,4,4,0], "%":[24,25,2,4,8,19,3], "#":[10,31,10,10,31,10,0],
    ",":[0,0,0,0,6,4,8], "_":[0,0,0,0,0,0,31], "'":[4,4,8,0,0,0,0],
})


def caption(value, limit):
    if not isinstance(value, str):
        raise ValueError("Caption must be text")
    plain = unicodedata.normalize("NFD", value.upper().replace("Đ","D"))
    result = "".join(c if c in LETTERS else "?" for c in plain if not unicodedata.combining(c)).strip()
    if len(result) > limit:
        raise ValueError(f"Use at most {limit} characters")
    return result


@lru_cache(None)
def color(c):
    n = int(PALETTE.get(c, c), 16)
    return pack("<H", ((n >> 8) & 0xf800) | ((n >> 5) & 0x7e0) | ((n >> 3) & 31))


def frame(animal, state, phase, title="", message=""):
    pixels = bytearray(30720)

    def box(x, y, w, h, c):
        x1, x2 = max(0, x), min(160, x+w)
        if x2 <= x1:
            return
        row = color(c)*(x2-x1)
        for j in range(max(y, 0), min(96, y+h)):
            pixels[320*j+2*x1:320*j+2*x2] = row

    def sprite(rows, x, y, scale=1):
        for j, row in enumerate(rows.strip().splitlines()):
            for i, c in enumerate(row):
                if c != ".":
                    box(x+scale*i, y+scale*j, scale, scale, c)

    def star(x, y, c, n):
        box(x-n, y, 2*n+1, 1, c)
        box(x, y-n, 1, 2*n+1, c)

    status, accent = {
        "working":("WORKING","l"), "ask":("HELP?","y"), "done":("DONE!","a"),
        "sleep":("ASLEEP","l"), "error":("ERROR!","r"),
        "idle":("READY","p"), "break":("STRETCH","a"),
    }[state]
    bounce = (0, 1, 2, 1)[phase]
    # Sky, crescent, distant apartments and a little potted succulent.
    for i, c in enumerate(("1b1b44","272856","35356b","48457e","6a5892","ad749a","ed909c")):
        box(0, i*10, 160, 10, c)
    for j in range(35):
        star((j*59+12)%160, (j*j*5+27*j+7)%48, "l", 1 if j%9 == phase else 0)
    sprite("..wwww..\n.wwww...\nwww.....\nwww.....\nwww....w\n.wwwwww.\n..wwww..", 12, 10, 2)
    for j in range(16):
        y = 39+(13*j)%20
        box(j*10, y, 10, 70-y, "373363")
        for z in range(4):
            box(j*10+2+(z%2)*5, y+3+6*(z//2), 2, 3, "h" if (z+j)%5 == 0 else "v")
    box(0, 70, 160, 26, "k")
    box(0, 72, 160, 10, "92586a")
    box(0, 72, 160, 2, "dd867b")
    box(0, 80, 160, 2, "653958")
    sprite("....k.....\n...kak..kk\nkk.kak.kak\nkakkakakuk\n.kuaauuuk.\n..kuuauk..\n.kkkkkkkk.\n.kwwwwwck.\n..kwwwck..\n..kcwcck..\n...kkkk...",4,54,2)
    # Paws, soft white bib and bandanna.
    x = 37 + ((0, 2, 3, 1)[phase] if state=="ask" else 0)
    y = 15-bounce*(4 if state=="done" else 1)
    if state=="working":
        y += 3
    box(45, 75, 64, 4, "b")
    DRAW[animal](animal,state,phase,box,sprite,star,x,y,accent)
    if state=="working":
        sprite(".kkkkkkkkkkkkkkk\n.klllllllvvvvvvk\n.klllllllvvvvvvk\n.kllllwwwvvvvvvk\n.kllllwwwvvvvvvk\n.klllllllvvvvvvk\n.kdddddddddddddk\nkkkkkkkkkkkkkkkk",83,55,3)
        for j in range(3):
            box(120+j*9,35,6,6,"l" if j==phase else "v")
    else:
        icons = {
            "ask":"..yyyyy..\n.yyyyyyy.\nyyy...yyy\n......yyy\n....yyyy.\n...yyy...\n...yyy...\n.........\n...yyy...\n...yyy...",
            "done":"........a\n.......aa\n......aaa\n.....aaa.\na...aaa..\naa.aaa...\n.aaaa....\n..aa.....",
            "idle":".rrr.rrr.\nrrrrrrrrr\nrrrrrrrrr\n.rrrrrrr.\n..rrrrr..\n...rrr...\n....r....",
            "break":"..a.a.a..\n.a.a.a...\n.........\nwwwwwwww.\nwwwwwwwww\nwwwwww..w\nwwwwwwwww\n.ccccc...\n.........\nwwwwwwww.",
        }
        icons["sleep"]="....lllll\n.......l.\n......l..\n.....l...\n....lllll\n.........\n.llll....\n...l.....\n..l......\n.llll...."
        icons["error"]="rr.....rr\nrrr...rrr\n.rrr.rrr.\n..rrrrr..\n...rrr...\n..rrrrr..\n.rrr.rrr.\nrrr...rrr\nrr.....rr"
        by=11-bounce*2
        for dx,dy,w,h in ((0,4,37,32),(4,0,29,40)):
            box(116+dx,by+dy,w,h,"k")
        box(118,by+4,33,32,"d")
        box(120,by+2,29,36,"d")
        sprite(icons[state],121,by+(5 if state in ("ask","sleep") else 7),3)
        sprite("kkkkkk\nkdddk.\nkddk..\nkkk...",118,by+35,2)
        star(33,32,accent,1+bounce)
        if state=="done":
            for j in range(10):
                star(6+(j*37)%151,4+(j*9+phase*5)%35,("p","a","y")[j%3],1+j%2)
    def line(text, top, ink, step):
        left = (160-(len(text)-1)*step-5)//2
        for j,ch in enumerate(text):
            for row,bits in enumerate(LETTERS[ch]):
                for col in range(5):
                    if bits & (16>>col):
                        box(left+step*j+col,top+row,1,1,ink)
        return left

    if title:
        # Keep the pet and both messages clear of one another.
        width = len(title)*6 + 8
        box((160-width)//2,0,width,10,"k")
        line(title,1,"w",6)
    text = message or status
    left = line(text,86,accent,8 if len(text)<=16 else 6)
    if left>=18:
        for j in range(3):
            for x0 in (left-18,160-left+3):
                box(x0+5*j,88,3,3,accent if phase==j else "d")
    return bytes(pixels)


def animation(animal, state, title="", message=""):
    if animal not in ANIMALS or state not in STATES:
        raise ValueError("Unknown pet or state")
    title, message = caption(title, 16), caption(message, 25)
    delay = {"working":95, "done":95, "error":125, "sleep":230}.get(state,160)
    return bytes([4]+[delay]*4).ljust(256,b"\xff")+b"".join(
        frame(animal, state, i, title, message) for i in range(4))
