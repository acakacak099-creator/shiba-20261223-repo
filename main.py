#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint entry.

Pure-Python rasterizer (zlib + struct, no PIL): a focused Shiba Inu
barista in apron and cap, tongue-tip concentration, pouring a thin
milk stream from a steel pitcher into a ceramic cup whose latte art
is a cream rosetta. Warm cafe backdrop, hanging lamps, menu board.
"""
import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024
SW, SH = W * S, H * S
buf = bytearray(SW * SH * 3)


def blend(x, y, rgb, a=1.0):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        if a >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = rgb
        else:
            buf[i] = int(buf[i] * (1 - a) + rgb[0] * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + rgb[1] * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + rgb[2] * a)


def span(y, x0, x1, rgb, a=1.0):
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0 or not (0 <= y < SH):
        return
    i = (y * SW + x0) * 3
    n = x1 - x0 + 1
    if a >= 1.0:
        buf[i:i + n * 3] = bytes(rgb) * n
    else:
        for x in range(x0, x1 + 1):
            blend(x, y, rgb, a)


def rect(x0, y0, x1, y1, rgb, a=1.0):
    for y in range(int(y0 * S), int(y1 * S)):
        span(y, int(x0 * S), int(x1 * S) - 1, rgb, a)


def ellipse(cx, cy, rx, ry, rgb, a=1.0, rot=0.0):
    if rot == 0.0:
        for y in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            v = (y / S - cy) / ry
            if abs(v) > 1.0:
                continue
            dx = rx * math.sqrt(1.0 - v * v)
            span(y, int((cx - dx) * S), int((cx + dx) * S), rgb, a)
        return
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry)
    for y in range(int((cy - R) * S), int((cy + R) * S) + 1):
        for x in range(int((cx - R) * S), int((cx + R) * S) + 1):
            dx, dy = x / S - cx, y / S - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                blend(x, y, rgb, a)


def poly(pts, rgb, a=1.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys) * S), int(max(ys) * S) + 1):
        py = y / S
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= py < y2) or (y2 <= py < y1):
                nodes.append(x1 + (py - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, int(nodes[i] * S), int(nodes[i + 1] * S), rgb, a)


def line(x1, y1, x2, y2, w, rgb, a=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, rgb, a)


def arc(cx, cy, rx, ry, a0, a1, w, rgb, alpha=1.0):
    steps = 90
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, rgb, alpha)
        prev = p


# palette
WALL_T, WALL_B = (122, 74, 52), (74, 42, 34)
CREAM = (250, 238, 214)
ORANGE = (214, 120, 52)
ORANGE_D = (178, 92, 38)
CREAM_FUR = (252, 240, 220)
INK = (43, 30, 26)
APRON = (46, 84, 76)
APRON_D = (34, 64, 58)
STEEL = (196, 204, 210)
STEEL_D = (140, 150, 158)
COFFEE = (110, 64, 34)
MILK = (252, 246, 230)
WOOD = (96, 58, 38)
WOOD_D = (70, 40, 26)

# ---- backdrop: warm gradient wall ----
for y in range(SH):
    t = y / SH
    rgb = bytes(int(WALL_T[i] * (1 - t) + WALL_B[i] * t) for i in range(3))
    buf[y * SW * 3:(y + 1) * SW * 3] = rgb * SW

# window glow left, menu board right
rect(56, 120, 330, 470, (240, 196, 140), 0.85)
rect(56, 120, 330, 470, (255, 226, 170), 0.35)
for gx in (124, 193, 262):
    rect(gx, 120, gx + 8, 470, WOOD_D)
rect(56, 288, 330, 296, WOOD_D)
rect(700, 96, 968, 360, (52, 44, 42))
rect(712, 108, 956, 348, (66, 56, 50))
for i, ln in enumerate((180, 130, 205, 105, 160)):
    rect(736, 140 + i * 40, 736 + ln, 148 + i * 40, (238, 224, 196), 0.8)
ellipse(900, 150, 26, 20, CREAM, 0.9)          # chalk cup doodle
arc(926, 150, 14, 12, -1.2, 1.2, 5, CREAM, 0.9)

# hanging lamps
for lx in (240, 512, 800):
    line(lx, 0, lx, 84, 5, INK)
    poly([(lx - 52, 128), (lx + 52, 128), (lx + 22, 82), (lx - 22, 82)], (58, 44, 40))
    ellipse(lx, 140, 30, 16, (255, 214, 140))
    ellipse(lx, 170, 120, 60, (255, 200, 120), 0.10)

# shelf with jars behind
rect(360, 300, 680, 316, WOOD_D)
for jx, jc in ((400, (150, 96, 60)), (470, (120, 140, 120)), (545, (170, 120, 80)), (620, (140, 90, 90))):
    rect(jx, 238, jx + 44, 300, jc)
    rect(jx - 3, 228, jx + 47, 240, WOOD_D)
    ellipse(jx + 22, 272, 14, 18, CREAM, 0.55)

# ---- counter ----
rect(0, 760, 1024, 1024, WOOD)
rect(0, 760, 1024, 792, (128, 82, 52))
for px in range(0, 1024, 128):
    rect(px, 792, px + 5, 1024, WOOD_D, 0.7)

# ---- Shiba body (behind counter) ----
ellipse(430, 800, 215, 240, ORANGE)                       # torso
ellipse(430, 830, 150, 200, CREAM_FUR)                     # chest bib
# apron
poly([(322, 640), (538, 640), (576, 1024), (284, 1024)], APRON)
poly([(322, 640), (538, 640), (548, 720), (312, 720)], APRON_D)
rect(392, 860, 468, 940, APRON_D)                          # pocket
line(392, 860, 468, 860, 6, CREAM, 0.8)
line(352, 640, 392, 540, 16, APRON)                        # straps
line(508, 640, 468, 540, 16, APRON)
ellipse(430, 700, 34, 34, CREAM)                           # badge
ellipse(430, 700, 20, 15, COFFEE)
arc(430, 692, 12, 8, math.pi, 2 * math.pi, 4, CREAM)

# curled tail peeking left of torso
arc(222, 700, 62, 62, -0.4, 4.6, 44, ORANGE)
arc(222, 700, 62, 62, -0.4, 4.6, 20, CREAM_FUR)

# ---- head ----
# ears
poly([(286, 340), (306, 128), (414, 262)], ORANGE)
poly([(574, 340), (554, 128), (446, 262)], ORANGE)
poly([(312, 312), (326, 176), (388, 268)], (240, 178, 150))
poly([(548, 312), (534, 176), (472, 268)], (240, 178, 150))
ellipse(430, 410, 178, 162, ORANGE)                        # skull
ellipse(430, 492, 128, 96, CREAM_FUR)                      # cheeks/muzzle mass
ellipse(332, 452, 52, 66, CREAM_FUR, 0.9)                  # cheek puffs
ellipse(528, 452, 52, 66, CREAM_FUR, 0.9)
ellipse(430, 300, 120, 66, ORANGE)                         # forehead cap of fur
# cream brow dots (shiba markings)
ellipse(356, 368, 26, 15, CREAM_FUR, rot=-0.25)
ellipse(504, 368, 26, 15, CREAM_FUR, rot=0.25)
# barista cap
arc(430, 292, 150, 96, math.pi, 2 * math.pi, 52, APRON)
rect(276, 272, 584, 300, APRON_D)
ellipse(430, 196, 30, 18, APRON_D)
# eyes: narrowed, locked on the cup (gaze down-right)
ellipse(362, 420, 30, 34, INK)
ellipse(498, 420, 30, 34, INK)
ellipse(372, 432, 11, 13, (255, 255, 255))
ellipse(508, 432, 11, 13, (255, 255, 255))
arc(362, 408, 38, 30, math.pi * 1.08, math.pi * 1.92, 13, ORANGE_D)   # heavy lids
arc(498, 408, 38, 30, math.pi * 1.08, math.pi * 1.92, 13, ORANGE_D)
line(322, 372, 398, 388, 11, INK)                          # focused brows
line(538, 372, 462, 388, 11, INK)
# nose + mouth + tongue-tip of concentration
ellipse(430, 500, 34, 24, INK)
ellipse(418, 492, 11, 7, (120, 110, 110))
arc(430, 512, 44, 34, 0.25, math.pi - 0.25, 7, INK)
ellipse(462, 548, 20, 26, (244, 140, 150), rot=0.3)        # tongue tip
line(462, 532, 466, 562, 4, (214, 104, 118))
# blush
ellipse(318, 492, 30, 16, (244, 150, 120), 0.55)
ellipse(542, 492, 30, 16, (244, 150, 120), 0.55)

# ---- pouring arm + pitcher (right side, over the cup) ----
line(540, 700, 668, 612, 74, ORANGE)                       # forearm
ellipse(676, 606, 46, 40, CREAM_FUR)                       # paw
# steel pitcher tilted, spout toward cup
poly([(612, 470), (724, 512), (700, 640), (622, 628)], STEEL)
poly([(612, 470), (724, 512), (716, 556), (618, 524)], STEEL_D)
poly([(700, 512), (762, 548), (724, 566)], STEEL)          # spout beak
arc(640, 556, 34, 52, math.pi * 0.5, math.pi * 1.5, 13, STEEL_D)  # handle
ellipse(668, 492, 52, 16, MILK, rot=0.36)                  # milk surface
for tx in (648, 676, 700):                                 # paw toes gripping
    ellipse(tx, 596, 13, 17, CREAM_FUR)
    line(tx, 606, tx, 618, 3, INK)

# resting paw on counter, left
line(330, 720, 268, 792, 70, ORANGE)
ellipse(262, 800, 52, 34, CREAM_FUR)
for tx in (232, 262, 292):
    line(tx, 812, tx, 828, 4, INK)

# ---- cup on counter with latte art ----
ellipse(806, 856, 150, 30, (0, 0, 0), 0.25)                # shadow
ellipse(806, 846, 146, 28, (238, 230, 216))                # saucer
ellipse(806, 842, 110, 20, (214, 204, 188))
poly([(706, 712), (906, 712), (884, 838), (728, 838)], (250, 246, 238))  # cup body
poly([(706, 712), (906, 712), (898, 768), (714, 768)], (232, 224, 208))
arc(912, 776, 40, 44, -1.25, 1.25, 17, (250, 246, 238))    # handle
ellipse(806, 712, 100, 30, COFFEE)                         # coffee surface
ellipse(806, 712, 100, 30, (146, 92, 52), 0.35)
# rosetta: cream leaves fanning + heart tip
for i in range(7):
    t = i / 6
    lx = 740 + t * 132
    ly = 714 - abs(t - 0.5) * 30
    ellipse(lx, ly, 21 - abs(t - 0.5) * 12, 10, MILK, rot=(t - 0.5) * 1.5)
line(734, 724, 880, 704, 6, MILK)
ellipse(806, 696, 24, 16, MILK)
poly([(784, 702), (828, 702), (806, 730)], MILK)           # heart point

# milk stream from spout to cup surface
line(756, 552, 800, 700, 7, MILK)
line(756, 552, 800, 700, 3, (255, 255, 255))
ellipse(800, 702, 12, 5, MILK)

# steam curls
for sx, ph in ((752, 0.0), (862, 2.6)):
    pts = [(sx + 13 * math.sin(ph + k * 0.55), 664 - k * 22) for k in range(5)]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 7, (255, 250, 240), 0.35)

# scattered beans + small plant on counter
for bx, by, br in ((120, 880, 0.4), (168, 916, 1.1), (96, 946, 2.0), (640, 902, 0.8), (600, 946, 1.7)):
    ellipse(bx, by, 17, 12, (92, 54, 30), rot=br)
    arc(bx, by, 13, 8, br, br + math.pi, 4, (60, 34, 18))
poly([(936, 880), (1000, 880), (988, 946), (948, 946)], (178, 96, 64))
for ang in (-0.9, -0.45, 0.0, 0.45, 0.9):
    ex, ey = 968 + 58 * math.sin(ang), 880 - 74 * math.cos(ang)
    line(968, 884, ex, ey, 7, (84, 128, 84))
    ellipse(ex, ey, 17, 10, (104, 156, 100), rot=ang)

# vignette
for y in range(0, SH, 2):
    for x in range(0, SW, 2):
        dx, dy = x / SW - 0.5, y / SH - 0.5
        d = math.sqrt(dx * dx + dy * dy)
        if d > 0.52:
            a = min(0.34, (d - 0.52) * 0.9)
            for yy in (y, y + 1):
                for xx in (x, x + 1):
                    blend(xx, yy, (20, 10, 8), a)

# ---- downsample + write PNG ----
raw = bytearray()
for y in range(H):
    raw.append(0)
    for x in range(W):
        acc = [0, 0, 0]
        for dy in range(S):
            base = ((y * S + dy) * SW + x * S) * 3
            for dx in range(S):
                i = base + dx * 3
                acc[0] += buf[i]
                acc[1] += buf[i + 1]
                acc[2] += buf[i + 2]
        raw += bytes((acc[0] // 4, acc[1] // 4, acc[2] // 4))


def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
       + chunk(b"IEND", b""))

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "entry.png")
with open(out, "wb") as f:
    f.write(png)
os.chmod(out, 0o644)
