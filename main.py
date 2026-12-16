#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion -- v2.

Editorial cartoon, drawn entirely with the Python standard library.
The gag: the centre cushion has exploded, the golden retriever sits
proudly in the crater of white fluff, one paw pressed to its chest
("who, me?"), the other pointing straight at the cat on the armrest.
A tell-tale trail of fluff tufts leads to the cat, who wears one tiny
tuft on its head and the deadpan glare of the framed.

Deterministic: fixed seed, no clock, no network. Renders at 2x and
box-downsamples to a 1024x1024 PNG at /output/entry.png.
"""

import math
import os
import random
import struct
import sys
import zlib

S = 2            # supersampling factor
W = H = 1024     # final size; drawing happens in this coordinate space

# ---------------------------------------------------------------- palette
INK = (74, 44, 28)          # warm brown outline
WALL = (243, 230, 207)
WALL_STRIPE = (236, 219, 190)
WALL_DOT = (226, 205, 170)
WAINSCOT = (222, 196, 158)
BASEBOARD = (196, 164, 122)
FLOOR = (176, 122, 74)
FLOOR_DARK = (150, 100, 58)
FLOOR_LINE = (128, 84, 48)
RUG = (158, 59, 59)
RUG_DARK = (132, 45, 48)
RUG_CREAM = (240, 220, 188)
SOFA = (110, 38, 64)        # burgundy plum
SOFA_DARK = (84, 27, 49)
SOFA_DEEP = (60, 18, 36)
SOFA_LIGHT = (136, 54, 82)
SOFA_UNDER = (168, 92, 116)  # underside of peeled fabric
CRATER = (40, 16, 26)
GOLD = (238, 172, 72)
GOLD_LIGHT = (250, 205, 122)
GOLD_DARK = (205, 130, 48)
GOLD_DEEP = (168, 100, 38)
CREAM = (251, 227, 184)
CREAM_DARK = (238, 205, 150)
FLUFF = (255, 255, 255)
FLUFF_SHADE = (205, 218, 236)
FLUFF_DEEP = (172, 190, 216)
NOSE = (56, 40, 32)
EYE = (43, 30, 22)
BLUSH = (244, 168, 140)
CAT = (107, 122, 143)
CAT_DARK = (79, 94, 114)
CAT_LIGHT = (150, 164, 182)
CAT_CREAM = (232, 236, 240)
PINK = (232, 150, 158)
MUSTARD = (227, 178, 60)
MUSTARD_DARK = (196, 148, 42)
TEAL = (46, 110, 110)
WOOD = (110, 72, 44)
LAMP_SHADE = (250, 214, 150)
LAMP_SHADE_DARK = (232, 186, 112)
LEAF = (74, 138, 84)
LEAF_DARK = (52, 108, 64)
POT = (178, 96, 64)


def mix(c1, c2, f):
    return tuple(int(a + (b - a) * f) for a, b in zip(c1, c2))


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, color):
        self.w, self.h = w * S, h * S
        row = bytes(color) * self.w
        self.rows = [bytearray(row) for _ in range(self.h)]

    def span(self, y, x0, x1, color):
        # Drawing coordinates are in final-image space; each span covers
        # S device rows so the supersampled buffer is fully painted.
        y0 = int(round(y * S))
        x0 = max(0, int(round(x0 * S)))
        x1 = min(self.w, int(round(x1 * S)))
        if x1 <= x0:
            return
        seg = bytes(color) * (x1 - x0)
        for yy in range(y0, y0 + S):
            if 0 <= yy < self.h:
                self.rows[yy][x0 * 3:x1 * 3] = seg

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1)):
            self.span(y, x0, x1, color)

    def vgrad(self, x0, y0, x1, y1, c_top, c_bottom):
        steps = max(1, int(y1 - y0))
        for i in range(steps):
            self.span(y0 + i, x0, x1, mix(c_top, c_bottom, i / steps))

    def _ellipse(self, cx, cy, rx, ry, color):
        if rx <= 0 or ry <= 0:
            return
        for yi in range(int(cy - ry), int(cy + ry) + 1):
            t = (yi + 0.5 - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yi, cx - dx, cx + dx, color)

    def ellipse(self, cx, cy, rx, ry, color, outline=None, ow=3):
        if outline is not None:
            self._ellipse(cx, cy, rx + ow, ry + ow, outline)
        self._ellipse(cx, cy, rx, ry, color)

    def circle(self, cx, cy, r, color, outline=None, ow=3):
        self.ellipse(cx, cy, r, r, color, outline, ow)

    def polygon(self, pts, color, outline=None, ow=3):
        ys = [p[1] for p in pts]
        y0, y1 = int(min(ys)), int(max(ys))
        n = len(pts)
        for yi in range(y0, y1 + 1):
            y = yi + 0.5
            xs = []
            for i in range(n):
                x_a, y_a = pts[i]
                x_b, y_b = pts[(i + 1) % n]
                if (y_a <= y < y_b) or (y_b <= y < y_a):
                    xs.append(x_a + (y - y_a) * (x_b - x_a) / (y_b - y_a))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(yi, xs[i], xs[i + 1], color)
        if outline is not None:
            for i in range(n):
                x_a, y_a = pts[i]
                x_b, y_b = pts[(i + 1) % n]
                self.thick_line(x_a, y_a, x_b, y_b, outline, ow)

    def rot_ellipse(self, cx, cy, rx, ry, deg, color, outline=None, ow=3):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(48):
            t = 2 * math.pi * i / 48
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
        if outline is not None:
            big = []
            for i in range(48):
                t = 2 * math.pi * i / 48
                ex, ey = (rx + ow) * math.cos(t), (ry + ow) * math.sin(t)
                big.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
            self.polygon(big, outline)
        self.polygon(pts, color)

    def thick_line(self, x0, y0, x1, y1, color, width):
        r = width / 2.0
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist / max(1.0, r * 0.55)))
        for i in range(steps + 1):
            t = i / steps
            self._ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, r, color)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, color, width):
        steps = max(4, int(abs(end_deg - start_deg) / 4))
        prev = None
        for i in range(steps + 1):
            t = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
            if prev is not None:
                self.thick_line(prev[0], prev[1], p[0], p[1], color, width)
            prev = p

    def bezier(self, p0, p1, p2, p3, color, r0, r1=None, steps=36):
        if r1 is None:
            r1 = r0
        for i in range(steps + 1):
            t = i / steps
            mt = 1 - t
            x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
                 + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
            y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
                 + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
            r = r0 + (r1 - r0) * t
            self._ellipse(x, y, r, r, color)

    def rrect(self, x0, y0, x1, y1, r, color, outline=None, ow=3):
        if outline is not None:
            self.rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, outline)
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self._ellipse(cx, cy, r, r, color)

    def rot_rrect(self, cx, cy, w, h, r, deg, color, outline=None, ow=3):
        a = math.radians(deg)
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for ccx, ccy, start in ((w/2 - r, -h/2 + r, -90), (w/2 - r, h/2 - r, 0),
                                (-w/2 + r, h/2 - r, 90), (-w/2 + r, -h/2 + r, 180)):
            for i in range(7):
                t = math.radians(start + i * 15)
                dx, dy = ccx + r * math.cos(t), ccy + r * math.sin(t)
                pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
        if outline is not None:
            self.rot_rrect(cx, cy, w + 2 * ow, h + 2 * ow, r + ow, deg, outline)
        self.polygon(pts, color)


cv = Canvas(W, H, WALL)
rng = random.Random(20261217)


# ---------------------------------------------------------------- helpers
def puff(x, y, s, shadow=True):
    """One cloud of cushion stuffing: cool shadow under white lobes."""
    lobes = [(-0.55, 0.12, 0.52), (0.0, -0.28, 0.66), (0.55, 0.10, 0.52),
             (-0.28, 0.30, 0.48), (0.30, 0.30, 0.48), (0.0, 0.08, 0.58)]
    if shadow:
        for dx, dy, r in lobes:
            cv._ellipse(x + dx * s, y + dy * s + s * 0.16, r * s, r * s * 0.82,
                        FLUFF_SHADE)
    for dx, dy, r in lobes:
        cv._ellipse(x + dx * s, y + dy * s, r * s, r * s * 0.84, FLUFF)
    cv.arc(x - s * 0.3, y + s * 0.05, s * 0.34, s * 0.24, 20, 150,
           FLUFF_SHADE, max(2.0, s * 0.07))
    cv.arc(x + s * 0.34, y - s * 0.12, s * 0.28, s * 0.2, 30, 160,
           FLUFF_SHADE, max(2.0, s * 0.07))


def wisp(x, y, s, angle=0):
    """Small airborne tuft with a falling trail."""
    cv.arc(x - s * 1.6, y - s * 2.2, s * 1.7, s * 2.0, 300, 355,
           FLUFF_DEEP, 2.5)
    puff(x, y, s)


def stitches(x0, y0, x1, y1, n=8, color=(240, 220, 188), width=5):
    for i in range(n):
        t0 = i / n
        t1 = t0 + 0.55 / n
        cv.thick_line(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0,
                      x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1, color, width)


def jagged(cx, cy, rx, ry, spikes, seed, color, outline=None, ow=3):
    r = random.Random(seed)
    pts = []
    for i in range(spikes * 2):
        t = math.pi * i / spikes
        f = 1.0 if i % 2 == 0 else r.uniform(0.55, 0.78)
        pts.append((cx + rx * f * math.cos(t), cy + ry * f * math.sin(t)))
    cv.polygon(pts, color, outline, ow)
    return pts


def fur(cx, cy, rx, ry, n, colors, seed, length=30, width=7, down=0.9):
    r = random.Random(seed)
    for _ in range(n):
        t = r.uniform(0, 2 * math.pi)
        d = math.sqrt(r.uniform(0.05, 0.92))
        x = cx + rx * d * math.cos(t)
        y = cy + ry * d * math.sin(t)
        sway = r.uniform(-0.35, 0.35)
        ln = length * r.uniform(0.6, 1.25)
        cv.thick_line(x, y, x + sway * ln, y + down * ln, r.choice(colors),
                      width * r.uniform(0.7, 1.15))


def shadow(cx, cy, rx, ry, base):
    cv._ellipse(cx, cy, rx, ry, mix(base, (40, 24, 20), 0.28))
    cv._ellipse(cx, cy, rx * 0.78, ry * 0.78, mix(base, (40, 24, 20), 0.4))


# ---------------------------------------------------------------- the room
for x in range(0, W, 86):                      # wallpaper stripes
    cv.rect(x, 0, x + 40, 762, WALL_STRIPE)
for gx in range(43, W, 86):                   # wallpaper dots
    for gy in range(46, 740, 92):
        cv._ellipse(gx, gy, 4, 4, WALL_DOT)
cv.rect(0, 668, W, 762, WAINSCOT)             # wainscot
cv.rect(0, 660, W, 672, BASEBOARD)
for x in range(60, W, 150):
    cv.rrect(x, 688, x + 104, 744, 8, mix(WAINSCOT, BASEBOARD, 0.45))
cv.rect(0, 748, W, 764, BASEBOARD)

# crooked picture: a puppy portrait, tilted by the blast (left)
def picture(cx, cy, w, h, tilt):
    a = math.radians(tilt)
    ca, sa = math.cos(a), math.sin(a)

    def pt(dx, dy):
        return (cx + dx * ca - dy * sa, cy + dx * sa + dy * ca)

    cv.polygon([pt(-w/2, -h/2), pt(w/2, -h/2), pt(w/2, h/2), pt(-w/2, h/2)],
               WOOD, INK, 3)
    cv.polygon([pt(-w/2+13, -h/2+13), pt(w/2-13, -h/2+13),
                pt(w/2-13, h/2-13), pt(-w/2+13, h/2-13)], (168, 205, 214))
    hx, hy = pt(0, 8)                          # puppy head
    cv.rot_ellipse(hx - 34 * ca, hy - 34 * sa, 17, 34, tilt + 14, GOLD_DARK)
    cv.rot_ellipse(hx + 34 * ca, hy + 34 * sa, 17, 34, tilt - 14, GOLD_DARK)
    cv._ellipse(hx, hy, 40, 37, GOLD)
    mx, my = pt(0, 26)
    cv._ellipse(mx, my, 22, 15, CREAM)
    nx, ny = pt(0, 17)
    cv._ellipse(nx, ny, 9, 7, NOSE)
    for sgn in (-1, 1):
        ex, ey = pt(sgn * 17, -2)
        cv._ellipse(ex, ey, 5, 6, EYE)
    gx, gy = pt(0, h / 2 - 13)                 # grass strip
    cv.polygon([pt(-w/2+13, h/2-40), pt(w/2-13, h/2-40),
                pt(w/2-13, h/2-13), pt(-w/2+13, h/2-13)], (122, 172, 110))

picture(216, 190, 196, 240, -7)
cv.thick_line(216, 56, 188, 78, INK, 3)        # hanging wire, slipped
cv.thick_line(216, 56, 252, 74, INK, 3)
cv.circle(216, 56, 6, WOOD, INK, 2)

# wall clock knocked askew (right), hands frozen at the moment of the crime
cv.circle(862, 168, 62, WOOD, INK, 4)
cv.circle(862, 168, 50, (250, 246, 236))
for k in range(12):
    t = math.radians(k * 30 + 18)
    cv.thick_line(862 + 41 * math.cos(t), 168 + 41 * math.sin(t),
                  862 + 47 * math.cos(t), 168 + 47 * math.sin(t), INK, 4)
cv.thick_line(862, 168, 862 + 26 * math.cos(math.radians(-52)),
              168 + 26 * math.sin(math.radians(-52)), INK, 7)
cv.thick_line(862, 168, 862 + 38 * math.cos(math.radians(128)),
              168 + 38 * math.sin(math.radians(128)), INK, 5)
cv.circle(862, 168, 6, INK)
puff(838, 104, 20)                             # tuft landed on the clock

# floor: planks with grain
cv.vgrad(0, 762, W, H, FLOOR, FLOOR_DARK)
for y in range(762, H, 52):
    cv.rect(0, y, W, y + 4, FLOOR_LINE)
    off = (y // 52 % 2) * 170
    for x in range(off, W, 340):
        cv.rect(x, y, x + 4, y + 52, FLOOR_LINE)
r = random.Random(41)
for _ in range(70):
    x, y = r.uniform(10, 980), r.uniform(776, 1006)
    cv.thick_line(x, y, x + r.uniform(36, 90), y, mix(FLOOR, FLOOR_LINE, 0.5), 3)

# rug with patterned border
cv.rrect(84, 768, 940, 972, 46, RUG_DARK, INK, 3)
cv.rrect(104, 784, 920, 954, 36, RUG)
cv.rrect(140, 808, 884, 928, 26, mix(RUG, RUG_CREAM, 0.16))
for x in range(150, 900, 62):
    for y in (798, 940):
        cv.polygon([(x, y - 11), (x + 13, y), (x, y + 11), (x - 13, y)],
                   RUG_CREAM)
for y in range(812, 920, 54):
    for x in (122, 902):
        cv.polygon([(x, y - 11), (x + 13, y), (x, y + 11), (x - 13, y)],
                   RUG_CREAM)

# floor lamp behind the left arm, shade knocked sideways, tuft on top
cv.thick_line(66, 742, 66, 392, WOOD, 11)
cv.ellipse(66, 748, 44, 13, WOOD, INK, 3)
cv.polygon([(24, 406), (132, 376), (106, 280), (48, 294)], LAMP_SHADE, INK, 4)
cv.polygon([(24, 406), (132, 376), (124, 346), (34, 370)], LAMP_SHADE_DARK)
cv.thick_line(48, 294, 106, 280, INK, 4)
cv.bezier((118, 380), (132, 420), (124, 448), (130, 478), INK, 2.5, 2.5)
cv.circle(130, 486, 7, MUSTARD, INK, 2)
puff(84, 272, 24)

# houseplant behind the right arm, one leaf bent by the blast
cv.polygon([(896, 742), (966, 742), (954, 648), (908, 648)], POT, INK, 3)
cv.rrect(890, 632, 972, 660, 8, mix(POT, INK, 0.25), INK, 3)
for ang, ln, col in ((-58, 150, LEAF), (-30, 185, LEAF_DARK), (-4, 205, LEAF),
                     (24, 180, LEAF_DARK), (52, 140, LEAF)):
    a = math.radians(ang - 90)
    ex, ey = 931 + ln * math.cos(a), 640 + ln * math.sin(a)
    cv.rot_ellipse((931 + ex) / 2, (640 + ey) / 2, ln / 2, 21, ang, col, INK, 2)
cv.rot_ellipse(884, 520, 62, 17, 38, LEAF_DARK, INK, 2)   # bent leaf
puff(852, 492, 18)

# ---------------------------------------------------------------- the sofa
shadow(512, 758, 434, 34, RUG_DARK)
cv.rrect(128, 296, 896, 612, 54, SOFA, INK, 4)            # backrest
cv.rrect(148, 316, 876, 596, 44, SOFA_LIGHT)
for px in (268, 512, 756):                                # back panels
    cv.rrect(px - 112, 330, px + 112, 578, 38, SOFA)
    cv.rrect(px - 96, 346, px + 96, 562, 32, mix(SOFA, SOFA_LIGHT, 0.4))
    for bx in (-52, 0, 52):
        for by in (408, 492):
            cv.circle(px + bx, by, 6, SOFA_DEEP)
cv.rrect(150, 556, 874, 712, 30, SOFA_DARK, INK, 4)       # seat base
cv.rrect(150, 556, 874, 636, 30, SOFA)
for fx in (196, 828):                                     # wooden feet
    cv.polygon([(fx - 20, 706), (fx + 20, 706), (fx + 13, 748),
                (fx - 13, 748)], WOOD, INK, 3)

# surviving seat cushions either side of the crater
cv.rrect(196, 540, 356, 652, 34, SOFA_LIGHT, INK, 4)
cv.rrect(216, 556, 340, 618, 26, mix(SOFA_LIGHT, (255, 255, 255), 0.14))
stitches(214, 636, 340, 636, 7, mix(SOFA, RUG_CREAM, 0.55), 4)
cv.rrect(636, 540, 800, 652, 34, SOFA_LIGHT, INK, 4)
cv.rrect(654, 556, 784, 618, 26, mix(SOFA_LIGHT, (255, 255, 255), 0.14))
stitches(652, 636, 786, 636, 7, mix(SOFA, RUG_CREAM, 0.55), 4)
# small tear in the right cushion, stuffing poking out (evidence trail end)
jagged(742, 578, 34, 15, 7, 5, CRATER)
puff(742, 572, 26)
puff(700, 600, 17)
puff(772, 612, 15)

# THE CRATER: torn centre cushion, wide enough to read around the dog
cv.ellipse(496, 626, 238, 82, CRATER, INK, 4)
cv.ellipse(496, 614, 206, 64, mix(CRATER, SOFA_DEEP, 0.5))
# (the escaped spring is drawn after the stuffing mound, below)
# peeled fabric flaps curling away from the tear
cv.polygon([(282, 578), (378, 548), (408, 600), (362, 652), (292, 646),
            (264, 610)], SOFA_UNDER, INK, 4)
cv.polygon([(282, 578), (378, 548), (392, 580), (318, 614), (276, 606)],
            SOFA_LIGHT)
stitches(292, 590, 372, 564, 5, RUG_CREAM, 5)
cv.polygon([(712, 572), (618, 544), (588, 600), (632, 654), (704, 648),
            (730, 606)], SOFA_UNDER, INK, 4)
cv.polygon([(712, 572), (618, 544), (604, 578), (678, 612), (718, 600)],
            SOFA_LIGHT)
stitches(704, 586, 626, 560, 5, RUG_CREAM, 5)
cv.polygon([(396, 682), (466, 652), (544, 654), (606, 686), (556, 720),
            (442, 722)], SOFA_UNDER, INK, 4)              # front flap
stitches(426, 690, 578, 692, 7, RUG_CREAM, 5)
# loose thread with a button still attached, dangling from the tear
cv.bezier((588, 668), (612, 706), (596, 736), (610, 762), RUG_CREAM, 3, 3)
cv.circle(612, 772, 11, MUSTARD, INK, 3)
for dx, dy in ((-4, -4), (4, -4), (-4, 4), (4, 4)):
    cv.circle(612 + dx, 772 + dy, 2, INK)

# stuffing mound bursting out of the hole, behind the dog
for x, y, s in ((330, 556, 58), (414, 516, 66), (500, 502, 72),
                (586, 516, 64), (666, 558, 56), (372, 600, 58),
                (626, 602, 56), (496, 556, 76), (300, 616, 40),
                (698, 618, 40)):
    puff(x, y, s)
# a spring has escaped the cushion, poking up left of the mound
spring = []
for i in range(41):
    t = i / 40
    spring.append((288 - 24 * t + 12 * math.sin(t * math.pi * 7),
                   588 - 112 * t))
for i in range(len(spring) - 1):
    cv.thick_line(spring[i][0], spring[i][1], spring[i + 1][0],
                  spring[i + 1][1], (150, 158, 170), 6)
cv.circle(spring[-1][0], spring[-1][1], 9, (150, 158, 170), INK, 2)
# drifts on the seat and the tell-tale trail toward the cat's armrest
puff(262, 566, 34)
puff(316, 612, 26)
puff(676, 540, 22)
puff(716, 516, 18)
puff(756, 496, 16)
puff(796, 480, 15)

# armrests (over the seat edges), rolled tops
for ax in (96, 800):
    cv.rrect(ax, 470, ax + 128, 716, 44, SOFA, INK, 4)
    cv.rrect(ax + 16, 488, ax + 112, 700, 34, mix(SOFA, SOFA_LIGHT, 0.45))
    cv.ellipse(ax + 64, 478, 66, 40, SOFA_LIGHT, INK, 4)
    cv.ellipse(ax + 64, 470, 48, 28, mix(SOFA_LIGHT, (255, 255, 255), 0.16))
    cv.arc(ax + 64, 478, 30, 18, 15, 330, SOFA_DARK, 4)
puff(160, 442, 30)                             # drift on the left arm
puff(112, 520, 20)
puff(838, 446, 17)                             # trail reaches the cat

# fallen throw pillow on the floor, chewed corner, stuffing escaping
shadow(196, 900, 118, 26, RUG_DARK)
cv.rot_rrect(196, 856, 196, 118, 34, -14, MUSTARD, INK, 4)
cv.rot_rrect(196, 856, 164, 88, 26, -14, mix(MUSTARD, (255, 255, 255), 0.18))
cv.circle(196, 856, 10, MUSTARD_DARK, INK, 3)
jagged(286, 812, 30, 20, 6, 9, mix(MUSTARD, INK, 0.35))
puff(296, 804, 24)
puff(334, 844, 17)

# drifts across rug and floor -- the blast radius
for x, y, s in ((420, 806, 40), (596, 836, 46), (724, 792, 32),
                (300, 922, 44), (520, 930, 52), (756, 918, 42),
                (140, 962, 36), (884, 962, 38), (664, 706, 26),
                (330, 724, 28), (470, 756, 34)):
    puff(x, y, s)

# ---------------------------------------------------------------- the dog
# tail sweeping left across the ruined cushion, wagging, tuft in the tip
cv.bezier((392, 646), (298, 672), (212, 642), (164, 570), GOLD_DARK, 34, 19)
cv.bezier((392, 640), (300, 664), (220, 636), (174, 570), GOLD, 25, 13)
fur(268, 632, 84, 28, 16, [GOLD_LIGHT], 7, 24, 5)
cv.arc(150, 540, 40, 34, 215, 285, FLUFF_DEEP, 5)   # one wag arc
puff(160, 560, 22)

# haunches: big seated thighs either side of the crater
cv.rot_ellipse(356, 626, 96, 80, -18, GOLD, INK, 4)
cv.rot_ellipse(628, 626, 96, 80, 18, GOLD, INK, 4)
fur(356, 626, 78, 62, 18, [GOLD_LIGHT, mix(GOLD, GOLD_DARK, 0.5)], 11, 28, 6)
fur(628, 626, 78, 62, 18, [GOLD_LIGHT, mix(GOLD, GOLD_DARK, 0.5)], 12, 28, 6)
# hind paws planted forward in the fluff
for px, ang in ((322, -12), (662, 12)):
    cv.rot_ellipse(px, 706, 54, 29, ang, GOLD_LIGHT, INK, 4)
    for toe in (-24, 0, 24):
        cv.thick_line(px + toe, 692, px + toe, 714, GOLD_DEEP, 5)
puff(322, 726, 26)
puff(662, 726, 26)

# torso: upright, chest out, utterly unbothered -- rounded, not a tent
cv.ellipse(492, 558, 138, 122, GOLD, INK, 4)
cv.polygon([(402, 452), (582, 452), (612, 600), (372, 600)], GOLD)
cv.ellipse(492, 540, 122, 104, GOLD)
fur(420, 566, 34, 78, 14, [GOLD_LIGHT, mix(GOLD, GOLD_DARK, 0.5)], 13, 30, 6)
fur(566, 566, 34, 78, 14, [GOLD_LIGHT, mix(GOLD, GOLD_DARK, 0.5)], 23, 30, 6)
# cream chest bib, narrower than the torso, with feathering
cv.polygon([(448, 458), (536, 458), (552, 616), (492, 652), (432, 616)],
           CREAM)
for yy in range(500, 624, 26):
    half = 34 - abs(yy - 556) * 0.13
    cv.thick_line(492 - half, yy, 492, yy + 18, mix(CREAM, CREAM_DARK, 0.65), 5)
    cv.thick_line(492 + half, yy, 492, yy + 18, mix(CREAM, CREAM_DARK, 0.65), 5)
puff(540, 606, 18)                             # tuft stuck to the bib

# left front leg: paw pressed flat to the chest -- "who, me?"
cv.thick_line(402, 498, 446, 552, INK, 58)
cv.thick_line(402, 498, 446, 552, GOLD, 48)
fur(422, 526, 24, 30, 8, [GOLD_LIGHT], 14, 20, 5)
cv.rot_ellipse(460, 566, 38, 29, 28, GOLD_LIGHT, INK, 4)
for toe in (-16, 2, 18):
    cv.thick_line(460 + toe, 550, 468 + toe, 576, GOLD_DEEP, 5)

# right front leg: extended, pointing straight at the cat
cv.thick_line(574, 500, 690, 446, INK, 58)
cv.thick_line(574, 500, 690, 446, GOLD, 48)
fur(632, 474, 50, 18, 10, [GOLD_LIGHT], 15, 20, 5)
cv.rot_ellipse(708, 440, 40, 28, -22, GOLD_LIGHT, INK, 4)   # pointing paw
cv.thick_line(726, 428, 764, 414, INK, 21)                  # the accusing toe
cv.thick_line(726, 428, 764, 414, GOLD_LIGHT, 14)
for toe in (-14, 4):
    cv.thick_line(698 + toe, 422, 704 + toe, 446, GOLD_DEEP, 5)
cv.thick_line(744, 392, 768, 400, FLUFF_DEEP, 5)            # one jab line

# ears: long golden curtains framing the face, stuffing in the left one
cv.rot_ellipse(384, 386, 46, 104, 13, GOLD_DARK, INK, 4)
cv.rot_ellipse(600, 386, 46, 104, -13, GOLD_DARK, INK, 4)
fur(384, 392, 32, 86, 16, [GOLD, mix(GOLD_DARK, GOLD_DEEP, 0.5)], 16, 34, 6)
fur(600, 392, 32, 86, 16, [GOLD, mix(GOLD_DARK, GOLD_DEEP, 0.5)], 17, 34, 6)
puff(366, 452, 19)

# head: broad, level, staring down the lens while side-eyeing the cat
cv.ellipse(492, 348, 122, 108, GOLD, INK, 4)
jagged(382, 404, 34, 52, 6, 21, GOLD)          # cheek fluff
jagged(602, 404, 34, 52, 6, 22, GOLD)
fur(492, 300, 96, 52, 18, [GOLD_LIGHT, mix(GOLD, GOLD_DARK, 0.5)], 18, 24, 5)
cv.ellipse(492, 306, 78, 52, mix(GOLD, GOLD_LIGHT, 0.55))   # forehead light
cv.ellipse(408, 402, 30, 20, BLUSH)            # cheeks
cv.ellipse(576, 402, 30, 20, BLUSH)
# cream muzzle
cv.ellipse(492, 414, 68, 50, CREAM, INK, 3)
cv.ellipse(492, 398, 46, 30, mix(CREAM, (255, 255, 255), 0.35))

# THE FACE: wide innocent eyes, pupils slid toward the cat, brows up
for ex, brow_lift in ((444, 0), (540, -9)):
    cv.ellipse(ex, 344, 27, 32, (255, 255, 255), INK, 4)
    cv.ellipse(ex + 11, 340, 15, 19, EYE)      # pupil side-eyeing the cat
    cv.circle(ex + 16, 332, 6, (255, 255, 255))
    cv.circle(ex + 6, 350, 3, (255, 255, 255))
    cv.arc(ex, 338, 29, 34, 196, 344, INK, 6)  # upper lid
    cv.arc(ex, 300 + brow_lift, 30, 17, 205, 335, GOLD_DEEP, 9)  # raised brow
# nose, with a tuft of stuffing stuck to it
cv.ellipse(492, 390, 29, 21, NOSE, INK, 3)
cv.ellipse(481, 382, 10, 6, mix(NOSE, (255, 255, 255), 0.45))
puff(524, 378, 15)
# smug denial smirk, curling up toward the cat side
cv.thick_line(492, 410, 492, 424, INK, 5)
cv.arc(478, 420, 17, 13, 20, 150, INK, 6)
cv.arc(512, 416, 22, 16, 8, 128, INK, 6)
puff(540, 438, 11)                             # tuft caught at the mouth corner
puff(492, 462, 16)                             # chin stuffing beardlet

# THE CROWN: stuffing perched proudly on the head
puff(492, 222, 46)
puff(438, 246, 28)
puff(548, 244, 27)

# collar with a tag -- a respectable citizen, clearly
cv.arc(492, 448, 84, 44, 18, 162, TEAL, 17)
cv.arc(492, 448, 84, 44, 18, 162, mix(TEAL, (255, 255, 255), 0.25), 5)
cv.circle(492, 496, 15, MUSTARD, INK, 3)
cv.polygon([(492, 487), (496, 494), (503, 494), (498, 499), (500, 506),
            (492, 501), (484, 506), (486, 499), (481, 494), (488, 494)], INK)

# ---------------------------------------------------------------- the cat
# Framed, and furious about it: deadpan on the right armrest, one tiny
# tuft planted on its head, tail lashing.
shadow(864, 478, 62, 15, SOFA_DARK)
cv.bezier((906, 452), (952, 430), (946, 372), (918, 344), CAT_DARK, 15, 10)
cv.bezier((906, 452), (952, 430), (946, 372), (918, 344), CAT, 10, 6)
for t in (0.35, 0.55, 0.75):                   # tail stripes
    mt = 1 - t
    x = mt**3*906 + 3*mt*mt*t*952 + 3*mt*t*t*946 + t**3*918
    y = mt**3*452 + 3*mt*mt*t*430 + 3*mt*t*t*372 + t**3*344
    cv.thick_line(x - 8, y, x + 8, y - 6, CAT_DARK, 6)
cv.ellipse(864, 416, 54, 64, CAT, INK, 4)      # body
cv.ellipse(864, 436, 34, 44, CAT_CREAM)        # chest
for sx in (-30, 30):                           # flank stripes
    for sy in (396, 424, 452):
        cv.arc(864 + sx, sy, 16, 10, 300, 60, CAT_DARK, 6)
cv.thick_line(844, 452, 844, 482, INK, 24)     # front legs, paws together
cv.thick_line(844, 452, 844, 482, CAT, 17)
cv.thick_line(884, 452, 884, 482, INK, 24)
cv.thick_line(884, 452, 884, 482, CAT, 17)
cv.ellipse(844, 486, 17, 10, CAT_CREAM, INK, 3)
cv.ellipse(884, 486, 17, 10, CAT_CREAM, INK, 3)
# ears: one up, one flattened sideways in disgust
cv.polygon([(828, 308), (820, 258), (862, 286)], CAT, INK, 4)
cv.polygon([(834, 298), (830, 272), (852, 288)], PINK)
cv.polygon([(896, 300), (944, 282), (904, 326)], CAT, INK, 4)
cv.polygon([(898, 302), (926, 292), (902, 316)], PINK)
cv.circle(864, 330, 52, CAT, INK, 4)            # head
for sx in (-18, 0, 18):                        # forehead stripes
    cv.thick_line(864 + sx, 284, 864 + sx, 302, CAT_DARK, 6)
cv.ellipse(864, 356, 27, 19, CAT_CREAM)        # muzzle
# deadpan half-lidded eyes, glaring left at the dog
for ex in (842, 886):
    cv.ellipse(ex, 330, 13, 12, (255, 255, 255), INK, 3)
    cv.ellipse(ex - 6, 331, 6, 9, EYE)
    cv.rect(ex - 15, 314, ex + 15, 326, CAT)   # heavy lid
    cv.thick_line(ex - 15, 327, ex + 15, 327, INK, 5)
    cv.thick_line(ex - 16, 310, ex + 14, 318, INK, 6)   # angled brow
cv.polygon([(857, 348), (871, 348), (864, 357)], PINK, INK, 2)
cv.thick_line(850, 368, 878, 368, INK, 5)      # flat unimpressed mouth
for sgn in (-1, 1):                            # whiskers
    for dy in (-6, 2, 10):
        cv.thick_line(864 + sgn * 24, 354 + dy,
                      864 + sgn * 66, 348 + dy * 2, (240, 244, 248), 3)
puff(864, 268, 15)                             # the planted tuft

# ---------------------------------------------------------------- weather
# stuffing still falling through the air
for x, y, s in ((250, 300, 17), (330, 180, 14), (640, 190, 16),
                (712, 300, 13), (180, 470, 15), (760, 150, 12),
                (420, 120, 13), (580, 110, 11), (96, 240, 12),
                (676, 392, 12), (292, 420, 12)):
    wisp(x, y, s)
# foreground drifts overlapping the rug edge, nearest the viewer
puff(96, 1004, 52)
puff(928, 1006, 54)
puff(512, 1016, 44)


# ---------------------------------------------------------------- output
def downsample(rows, w, h, factor=S):
    out_w, out_h = w // factor, h // factor
    out = []
    area = factor * factor
    for oy in range(out_h):
        row = bytearray(out_w * 3)
        src = rows[oy * factor:oy * factor + factor]
        for ox in range(out_w):
            base = ox * factor * 3
            for c in range(3):
                total = 0
                for r in src:
                    for k in range(factor):
                        total += r[base + k * 3 + c]
                row[ox * 3 + c] = total // area
        out.append(row)
    return out, out_w, out_h


def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data
            + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(path, rows, w, h):
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + _chunk(b"IDAT", zlib.compress(raw, 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    rows, w, h = downsample(cv.rows, cv.w, cv.h)
    if os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
    size = write_png(path, rows, w, h)
    print(f"wrote {path}: {w}x{h}, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
