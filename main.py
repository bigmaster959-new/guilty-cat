#!/usr/bin/env python3
"""Caught Red-Handed: The Guilty Cat - pure stdlib PNG scene."""
import os, struct, zlib, math

W = H = 1024
px = bytearray(W * H * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))

INK = C("3A2418"); CREAM = C("FFF3D6"); WALL = C("F6DFB2")
ORANGE = C("F59A3C"); ORANGE_D = C("D96F1E"); ORANGE_L = C("FFC06B")
BELLY = C("FFE9C4"); PINK = C("F28BA8"); WHITE = C("FFFFFF")
COFFEE = C("5A2E14"); COFFEE_L = C("8A4B21"); TEAL = C("1F8A8C")
TEAL_D = C("146B6D"); GOLD = C("FFC928"); RED = C("D63A2F")
BLUE = C("5EC8E6"); WOOD = C("B7794C"); WOOD_D = C("96603A")

def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(col)

def rect(x0, y0, x1, y1, col):
    x0, x1 = max(0, x0), min(W, x1)
    row = bytes(col) * max(0, x1 - x0)
    for y in range(max(0, y0), min(H, y1)):
        i = (y * W + x0) * 3
        px[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, col):
    for y in range(int(cy-ry), int(cy+ry)+1):
        if not 0 <= y < H: continue
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = int(rx * math.sqrt(1-t*t))
        rect(int(cx-dx), y, int(cx+dx)+1, y+1, col)

def ring(cx, cy, rx, ry, thick, col, a0=0, a1=360):
    steps = max(60, int(rx*3))
    for i in range(steps+1):
        a = math.radians(a0 + (a1-a0)*i/steps)
        ellipse(cx+rx*math.cos(a), cy+ry*math.sin(a), thick, thick, col)

def poly(pts, col):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys))+1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            rect(int(nodes[i]), y, int(nodes[i+1])+1, y+1, col)

def line(x1, y1, x2, y2, thick, col):
    steps = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(steps+1):
        t = i/steps
        ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, thick, thick, col)

def outline_ellipse(cx, cy, rx, ry, thick, col):
    ring(cx, cy, rx, ry, thick, col)

FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'D':["11100","10010","10001","10001","10001","10010","11100"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01110","10001","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","10101","01010"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00010","00100","01000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '.':["00000","00000","00000","00000","00000","01100","01100"],
 '!':["00100","00100","00100","00100","00100","00000","00100"],
 ' ':["00000"]*7,
}
def text(s, cx, y, scale, col):
    w = len(s)*6*scale - scale
    x = int(cx - w/2)
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            for c in range(5):
                if g[r][c] == '1':
                    rect(x+c*scale, y+r*scale, x+(c+1)*scale, y+(r+1)*scale, col)
        x += 6*scale
    return w

def paw_print(cx, cy, s, col):
    ellipse(cx, cy, 16*s, 12*s, col)
    for dx, dy in [(-18,-12),(-6,-18),(7,-18),(18,-11)]:
        ellipse(cx+dx*s, cy+dy*s, 6*s, 8*s, col)

def evidence(cx, cy, num):
    poly([(cx, cy-42),(cx+38, cy+30),(cx-38, cy+30)], INK)
    poly([(cx, cy-34),(cx+31, cy+24),(cx-31, cy+24)], GOLD)
    text(num, cx, cy-16, 4, INK)

def sweat(cx, cy, s):
    poly([(cx, cy-28*s),(cx+16*s, cy+12*s),(cx-16*s, cy+12*s)], BLUE)
    ellipse(cx, cy+12*s, 16*s, 15*s, BLUE)
    ellipse(cx-5*s, cy+6*s, 4*s, 7*s, WHITE)

# ---- room ----
rect(0, 0, W, 690, WALL)
for x in range(0, W, 128):
    rect(x, 0, x+3, 690, C("EBCB96"))
rect(0, 660, W, 694, C("D9A45F"))
rect(0, 694, W, H, WOOD)
for y in range(730, H, 72):
    rect(0, y, W, y+5, WOOD_D)
for x in range(60, W, 210):
    rect(x, 694, x+4, H, WOOD_D)
# rug
ellipse(470, 900, 430, 105, C("C94F43"))
ellipse(470, 900, 390, 88, C("E0685A"))
ellipse(470, 900, 330, 68, C("C94F43"))
# crooked picture (also knocked!)
poly([(58,92),(252,62),(272,232),(78,262)], INK)
poly([(74,104),(240,78),(256,218),(90,244)], C("BFE6F2"))
ellipse(150, 150, 42, 24, C("F2B84B"))          # fish body
poly([(188,150),(224,124),(224,176)], C("F2B84B"))
ellipse(132, 144, 6, 6, INK)
line(96, 196, 230, 178, 4, BLUE)
# wall clock, hands at the moment of the crime
ellipse(120, 360, 62, 62, INK); ellipse(120, 360, 52, 52, WHITE)
for a in range(0, 360, 30):
    r = math.radians(a)
    ellipse(120+42*math.sin(r), 360-42*math.cos(r), 4, 4, INK)
line(120, 360, 120, 322, 5, INK); line(120, 360, 148, 374, 5, RED)
ellipse(120, 360, 7, 7, INK)

# ---- coffee spill (under cat/mug) ----
poly([(560,872),(700,828),(880,822),(982,862),(950,918),(760,942),(600,926),(538,900)], COFFEE)
poly([(620,868),(760,842),(900,848),(920,880),(800,908),(660,902)], COFFEE_L)
ellipse(760, 872, 90, 18, C("A96A38"))
for (x, y, r) in [(540,850,14),(520,895,10),(970,820,12),(995,880,9),(660,812,9),(900,940,11)]:
    ellipse(x, y, r, r*0.6, COFFEE)
# paw-print trail leading straight to the cat
paw_print(648, 884, 0.9, COFFEE)
paw_print(572, 916, 0.9, COFFEE)
paw_print(500, 888, 0.85, COFFEE)

# ---- cat tail (behind body, curled round, striped) ----
ring(640, 830, 120, 62, 30, ORANGE, -30, 200)
for a in (0, 45, 95, 150):
    r = math.radians(a)
    line(640+92*math.cos(r), 830+40*math.sin(r), 640+148*math.cos(r), 830+84*math.sin(r), 9, ORANGE_D)

# ---- cat body ----
ellipse(430, 735, 235, 225, INK)
ellipse(430, 730, 225, 215, ORANGE)
ellipse(430, 780, 128, 150, BELLY)
for i, y in enumerate((640, 700, 760)):
    line(238, y, 300, y+18, 10, ORANGE_D)
    line(622, y, 560, y+18, 10, ORANGE_D)
# seated hind paws
for cx in (268, 592):
    ellipse(cx, 918, 82, 42, INK); ellipse(cx, 914, 74, 36, ORANGE_L)
    for dx in (-36, 0, 36):
        line(cx+dx, 892, cx+dx, 922, 4, INK)
# front leg planted (with coffee on it!)
ellipse(368, 838, 44, 82, INK); ellipse(368, 834, 37, 76, ORANGE)
ellipse(362, 912, 52, 30, INK); ellipse(362, 908, 45, 25, ORANGE_L)
paw_print(362, 906, 0.55, COFFEE)
# raised frozen paw - caught mid-swipe
line(520, 730, 648, 590, 36, INK); line(520, 730, 648, 590, 27, ORANGE)
ellipse(662, 574, 52, 48, INK); ellipse(662, 570, 45, 41, ORANGE_L)
for dx, dy in [(-30,-26),(-10,-36),(12,-36),(30,-24)]:
    ellipse(662+dx, 570+dy, 11, 13, PINK)
ellipse(662, 578, 20, 16, PINK)
for (x, y) in [(716,520),(736,566),(724,614)]:
    line(x, y, x+26, y-8, 5, INK)   # motion ticks

# ---- ears, flattened sideways in guilt ----
poly([(252,300),(118,238),(196,408)], INK)
poly([(250,306),(150,262),(202,386)], ORANGE)
poly([(238,312),(176,284),(204,362)], PINK)
poly([(608,300),(742,238),(664,408)], INK)
poly([(610,306),(710,262),(658,386)], ORANGE)
poly([(622,312),(684,284),(656,362)], PINK)

# ---- head ----
ellipse(430, 400, 218, 192, INK)
ellipse(430, 396, 208, 182, ORANGE)
ellipse(430, 486, 120, 82, BELLY)      # muzzle
# forehead stripes
for dx in (-70, -24, 24, 70):
    line(430+dx, 228, 430+dx*0.8, 282, 9, ORANGE_D)
for s in (-1, 1):                        # cheek stripes
    line(430+s*196, 430, 430+s*148, 446, 8, ORANGE_D)
    line(430+s*192, 478, 430+s*146, 484, 8, ORANGE_D)

# crooked halo, selling the innocence
for i in range(90):
    a = math.radians(i*4)
    x = 430 + 118*math.cos(a)
    y = 168 + 30*math.sin(a) - 26*math.cos(a)   # tilted!
    ellipse(x, y, 11, 11, GOLD)
for i in range(90):
    a = math.radians(i*4)
    x = 430 + 118*math.cos(a)
    y = 168 + 30*math.sin(a) - 26*math.cos(a)
    ellipse(x, y-4, 5, 5, C("FFE27A"))

# guilty eyes: huge, pupils fleeing away from the mug
for cx in (348, 512):
    ellipse(cx, 392, 58, 72, INK)
    ellipse(cx, 392, 51, 65, WHITE)
    ellipse(cx-24, 372, 21, 27, INK)     # pupils up-left, away!
    ellipse(cx-31, 362, 7, 9, WHITE)
    ellipse(cx-14, 384, 4, 5, WHITE)
# raised, slanted worried brows
line(292, 306, 396, 282, 10, INK)
line(568, 306, 464, 282, 10, INK)
# nose + tiny wavy guilty mouth
poly([(408,462),(452,462),(430,486)], PINK)
line(430, 486, 430, 500, 4, INK)
pts = [(430+dx, 506+ (7 if (dx//14) % 2 else -3)) for dx in range(-42, 43, 7)]
for i in range(len(pts)-1):
    line(pts[i][0], pts[i][1], pts[i+1][0], pts[i+1][1], 5, INK)
ellipse(430, 528, 13, 9, C("8A3B2E"))    # tiny 'o' under the wobble
# whiskers, drooping
for s in (-1, 1):
    for dy, droop in [(-16, 6), (2, 22), (20, 40)]:
        line(430+s*96, 472+dy, 430+s*238, 462+dy+droop, 4, C("8A6A4A"))
# blush + sweat
ellipse(282, 478, 30, 16, C("F6A08C")); ellipse(578, 478, 30, 16, C("F6A08C"))
sweat(196, 330, 1.0); sweat(668, 316, 0.85); sweat(640, 420, 0.7)

# ---- knocked-over mug ----
# handle loop behind
ring(918, 712, 42, 52, 13, TEAL_D, -80, 190)
# body lying on its side, mouth toward the cat
poly([(742,688),(902,676),(916,812),(756,828)], INK)
poly([(750,698),(894,688),(906,802),(762,816)], TEAL)
poly([(770,700),(820,696),(828,812),(782,814)], TEAL_D)
# opening with coffee still in it
ellipse(748, 758, 34, 68, INK)
ellipse(748, 758, 27, 60, WHITE)
ellipse(746, 758, 20, 50, COFFEE)
ellipse(740, 730, 8, 18, COFFEE_L)
# coffee pouring out
poly([(728,792),(752,800),(700,862),(648,856)], COFFEE)
# paw logo on mug + crack
paw_print(858, 742, 0.8, WHITE)
line(884, 692, 866, 730, 4, INK); line(866, 730, 886, 762, 4, INK)
# glossy puddle in front of the mug, paw prints in it
ellipse(812, 892, 196, 52, COFFEE)
ellipse(790, 884, 140, 34, COFFEE_L)
ellipse(742, 876, 62, 13, C("A96A38"))
paw_print(700, 900, 0.8, C("3E1E0C"))
paw_print(612, 922, 0.8, COFFEE)
paw_print(238, 884, 0.85, COFFEE)
# steam wisps rising from the spill, clear of the mug
for cx in (636, 700):
    for i in range(26):
        t = i/25
        ellipse(cx + 13*math.sin(t*5.2), 812 - t*88, 5, 5, C("D8C9B4"))

# evidence markers, crime-scene style
evidence(958, 896, "1")
evidence(852, 902, "2")
evidence(150, 902, "3")

# ---- speech bubble ----
poly([(640,196),(560,300),(700,214)], INK)
poly([(646,192),(580,282),(692,206)], WHITE)
rect(612, 58, 996, 212, INK)
rect(620, 66, 988, 204, WHITE)
for (x, y) in [(620,66),(988,66),(620,204),(988,204)]:
    ellipse(x, y, 8, 8, WHITE)
text("I WAS NEVER", 804, 88, 5, INK)
text("HERE!", 804, 140, 6, RED)

# ---- caption bar ----
rect(0, 946, W, H, INK)
rect(0, 946, W, 954, GOLD)
text("IT WAS LIKE THAT WHEN I GOT HERE.", 512, 968, 4, CREAM)

# ---- write PNG (pure stdlib) ----
raw = b"".join(b"\x00" + bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
out = "/output/entry.png"
try:
    os.makedirs("/output", exist_ok=True)
except OSError:
    out = "output/entry.png"
    os.makedirs("output", exist_ok=True)
with open(out, "wb") as f:
    f.write(png)
print(out, len(png))
