#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

Editorial-cartoon scene drawn with the pure-stdlib toolkit: a golden
retriever sits bolt upright, dead centre, in the crater of a sofa
cushion that has clearly just exploded. White stuffing is everywhere --
piled on the seat, drifted across the rug, still floating in the air,
perched on the dog's head like a crown and stuck to its nose -- while
the dog stares straight at the viewer with a flat, innocent,
absolutely-not-me expression, one paw still pinning down a torn flap
of cushion fabric. No caption: the picture tells the story.

Concept chosen from 14 variants (side profile, upside-down in the
crater, stuffing beard close-up, blaming a cat, hiding behind the
cushion, top-down crater, cushion-cover cape, stuffing halo, needle
and thread repair, sunglasses, two-paw shrug, tiny dog in a wide
room, paw-print trail retreat): the frontal "throne" wins because the
crime scene, the evidence on the face and the denial all read in one
glance, and the stuffing crown is the twist no default cute-dog entry
will have.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_draw as sd

W = H = 2048
CX = 1024

# ---------------------------------------------------------------- palette
WALL_TOP = (240, 228, 201)
WALL_BOT = (219, 198, 166)
WALL_LINE = (201, 178, 144)
FLOOR_TOP = (166, 118, 79)
FLOOR_BOT = (128, 86, 55)
FLOOR_LINE = (104, 68, 42)
RUG = (176, 90, 64)
RUG_DARK = (146, 68, 48)
RUG_CREAM = (238, 205, 164)

SOFA = (48, 112, 118)
SOFA_LIGHT = (82, 146, 150)
SOFA_DARK = (32, 80, 88)
SOFA_DEEP = (22, 58, 66)
HOLE = (26, 34, 38)

GOLD_TOP = (246, 201, 120)
GOLD = (226, 166, 84)
GOLD_DARK = (184, 120, 54)
GOLD_DEEP = (150, 94, 42)
CREAM = (253, 234, 193)
CREAM_SHADE = (238, 210, 158)
INK = (58, 38, 26)
NOSE = (52, 36, 34)
TONGUE = (232, 130, 138)

STUFF = (254, 251, 242)
STUFF_SHADE = (219, 211, 194)
STUFF_DEEP = (192, 183, 166)

cv = sd.Canvas(W, H, WALL_TOP)
rng = sd.LCG(20261215)


# ---------------------------------------------------------------- helpers
def puff(x, y, s, shadow=True):
    """One cloud of cushion stuffing: shaded underside, white lobes."""
    lobes = [(-0.75, 0.18, 0.55, 0.42), (-0.30, -0.22, 0.62, 0.52),
             (0.22, -0.30, 0.66, 0.55), (0.72, 0.05, 0.55, 0.44),
             (0.0, 0.22, 0.72, 0.46)]
    if shadow:
        for dx, dy, rx, ry in lobes:
            cv.ellipse(int(x + dx * s), int(y + dy * s + 0.30 * s),
                       int(rx * s), int(ry * s), STUFF_DEEP)
    for dx, dy, rx, ry in lobes:
        cv.ellipse(int(x + dx * s), int(y + dy * s),
                   int(rx * s), int(ry * s), STUFF_SHADE)
    for dx, dy, rx, ry in lobes:
        cv.ellipse(int(x + dx * s), int(y + dy * s - 0.14 * s),
                   int(rx * s * 0.92), int(ry * s * 0.88), STUFF)
    # a few fibre strokes so it reads as stuffing, not snowballs
    for i in range(5):
        a = rng.uniform(0, 6.283)
        fx = x + int(0.55 * s * sd.math.cos(a))
        fy = y + int(0.30 * s * sd.math.sin(a))
        cv.thick_line(fx, fy, fx + rng.randint(-26, 26),
                      fy + rng.randint(-10, 14), STUFF_SHADE, 5)


def stitches(x0, y0, x1, y1, color=(236, 224, 196), n=9, width=7):
    """Dashed stitching along a seam."""
    for i in range(n):
        t0 = i / float(n)
        t1 = t0 + 0.55 / n
        cv.thick_line(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0,
                      x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1,
                      color, width)


def jagged(cx, cy, rx, ry, spikes, seed, color):
    """Irregular star polygon -- the torn mouth of the cushion."""
    r = sd.LCG(seed)
    pts = []
    for i in range(spikes * 2):
        a = 3.14159 * i / spikes
        f = 1.0 if i % 2 == 0 else r.uniform(0.55, 0.78)
        pts.append((cx + rx * f * sd.math.cos(a),
                    cy + ry * f * sd.math.sin(a)))
    cv.polygon(pts, color)
    return pts


def fur_strokes(cx, cy, rx, ry, n, colors, seed, length=34, width=8):
    """Short directional fur strokes inside an ellipse."""
    r = sd.LCG(seed)
    done = 0
    while done < n:
        x = cx + r.randint(-rx, rx)
        y = cy + r.randint(-ry, ry)
        if ((x - cx) / float(rx)) ** 2 + ((y - cy) / float(ry)) ** 2 > 0.92:
            continue
        ln = length * r.uniform(0.6, 1.3)
        sway = r.randint(-10, 10)
        cv.thick_line(x, y, x + sway, y + ln, r.choice(colors), width)
        done += 1


# ---------------------------------------------------------------- the room
wall_stops = [(0.0, WALL_TOP), (1.0, WALL_BOT)]
sd.vgrad(cv, 0, 0, W, 1330, wall_stops)
# subtle wallpaper stripes + dots
for x in range(64, W, 128):
    cv.rect(x, 0, x + 26, 1330, sd.mix(WALL_TOP, WALL_LINE, 0.35))
sd.speckle(cv, 0, 0, W, 1330, 7000,
           [sd.mix(WALL_TOP, WALL_LINE, 0.5), (248, 238, 214)], seed=11)
# warm light pool, upper left
sd.radial_glow(cv, 330, 250, 760, 560, (252, 240, 205),
               lambda y: sd.vgrad_color(wall_stops, y, 0, 1330),
               inner=0.15, outer=1.0)
# wainscot rail + baseboard
cv.rect(0, 1178, W, 1196, WALL_LINE)
cv.rect(0, 1296, W, 1330, (196, 172, 138))
cv.rect(0, 1296, W, 1306, (222, 200, 162))

# crooked picture frame (the blast tilted it) -- left of the dog
def picture(cx, cy, w, h, tilt, sky, hill):
    c, s = sd.math.cos(tilt), sd.math.sin(tilt)
    def pt(dx, dy):
        return (cx + dx * c - dy * s, cy + dx * s + dy * c)
    cv.polygon([pt(-w, -h), pt(w, -h), pt(w, h), pt(-w, h)], (112, 78, 48))
    cv.polygon([pt(-w + 22, -h + 22), pt(w - 22, -h + 22),
                pt(w - 22, h - 22), pt(-w + 22, h - 22)], (250, 244, 228))
    cv.polygon([pt(-w + 44, -h + 44), pt(w - 44, -h + 44),
                pt(w - 44, h - 44), pt(-w + 44, h - 44)], sky)
    cv.polygon([pt(-w + 44, h - 44), pt(-w + 150, -20), pt(30, 60),
                pt(w - 160, -50), pt(w - 44, h - 44)], hill)
    sx, sy = pt(w - 150, -h + 130)
    cv.ellipse(int(sx), int(sy), 42, 42, (250, 205, 96))

picture(330, 400, 215, 165, 0.10, (170, 205, 222), (120, 168, 110))
picture(1740, 350, 175, 220, -0.05, (238, 206, 170), (168, 120, 96))
# small round wall clock, also knocked askew
cv.ellipse(1024, 168, 96, 96, (112, 78, 48))
cv.ellipse(1024, 168, 80, 80, (252, 247, 234))
cv.thick_line(1024, 168, 1024, 108, INK, 10)
cv.thick_line(1024, 168, 1072, 196, INK, 10)
cv.ellipse(1024, 168, 11, 11, INK)

# floor: wood planks running away, grain lines
floor_stops = [(0.0, FLOOR_TOP), (1.0, FLOOR_BOT)]
sd.vgrad(cv, 0, 1330, W, H, floor_stops)
for i, y in enumerate(range(1330, H, 118)):
    cv.rect(0, y, W, y + 7, FLOOR_LINE)
    for x in range((i % 3) * 420, W, 860):
        cv.rect(x, y, x + 7, y + 118, FLOOR_LINE)
for _ in range(150):
    x = rng.randint(0, W - 300)
    y = rng.randint(1360, H - 30)
    ln = rng.randint(120, 340)
    cv.thick_line(x, y, x + ln, y + rng.randint(-6, 6),
                  sd.mix(FLOOR_TOP, FLOOR_LINE, 0.45), 5)
sd.speckle(cv, 0, 1330, W, H, 6000,
           [sd.mix(FLOOR_BOT, FLOOR_LINE, 0.6), (188, 140, 96)], seed=23)

# rug under the sofa, patterned border
sd.soft_shadow(cv, CX, 1830, 880, 210, 0, 26, (60, 36, 24), 0.30,
               lambda y: sd.vgrad_color(floor_stops, y, 1330, H))
cv.polygon([(250, 1620), (1798, 1620), (1980, 2048), (68, 2048)], RUG_DARK)
cv.polygon([(310, 1660), (1738, 1660), (1896, 2048), (152, 2048)], RUG)
cv.polygon([(430, 1730), (1618, 1730), (1728, 2048), (320, 2048)],
           sd.mix(RUG, RUG_CREAM, 0.16))
for x in range(360, 1720, 120):
    cv.polygon([(x, 1692), (x + 30, 1722), (x, 1752), (x - 30, 1722)],
               RUG_CREAM)
sd.speckle(cv, 200, 1640, 1860, 2040, 5000,
           [RUG_DARK, sd.mix(RUG, RUG_CREAM, 0.4)], seed=31)

# floor lamp behind the right arm, shade knocked sideways
cv.thick_line(1912, 1330, 1912, 700, (96, 70, 50), 16)
cv.ellipse(1912, 1342, 86, 22, (96, 70, 50))
cv.polygon([(1796, 700), (2010, 640), (1968, 452), (1852, 500)],
           (244, 205, 140))
cv.polygon([(1796, 700), (2010, 640), (1996, 596), (1822, 650)],
           (226, 178, 108))
sd.radial_glow(cv, 1900, 560, 330, 300, (252, 232, 180),
               lambda y: sd.vgrad_color(wall_stops, y, 0, 1330),
               inner=0.1, outer=1.0)
# houseplant behind the left arm, one leaf bent from the blast
cv.polygon([(66, 1330), (226, 1330), (200, 1150), (92, 1150)],
           (168, 96, 66))
cv.rect(58, 1128, 234, 1162, (146, 78, 54))
for (lx, ly, ang, ln) in [(146, 1080, -70, 300), (110, 1060, -105, 280),
                          (186, 1060, -38, 270), (146, 1020, -88, 340),
                          (70, 1120, -140, 210), (224, 1110, -12, 200)]:
    ex = lx + ln * sd.math.cos(sd.math.radians(ang))
    ey = ly + ln * sd.math.sin(sd.math.radians(ang))
    sd.bezier(cv, (146, 1140), (lx, ly), (ex, ey + 40), (ex, ey),
              (84, 138, 84), 26)
    cv.rotated_ellipse(int(ex), int(ey), 78, 34, ang + 24, (102, 162, 98))

# ---------------------------------------------------------------- the sofa
sd.soft_shadow(cv, CX, 1560, 900, 150, 0, 40, (44, 66, 66), 0.35,
               lambda y: sd.vgrad_color(floor_stops, y, 1330, H))
# backrest with three padded panels
cv.rounded_rect(268, 588, 1780, 1240, 110, SOFA_DARK)
cv.rounded_rect(292, 612, 1756, 1216, 96, SOFA)
for px in (560, 1024, 1488):
    cv.grad_ellipse(px, 920, 252, 300, SOFA_LIGHT, SOFA)
    cv.arc(px, 920, 252, 300, 95, 265, SOFA_DARK, 9)
for sx in (792, 1256):
    cv.rect(sx - 6, 660, sx + 6, 1180, SOFA_DARK)
    stitches(sx - 26, 680, sx - 26, 1160, n=16, width=6)
    stitches(sx + 26, 680, sx + 26, 1160, n=16, width=6)
# button tufts on the back panels
for px in (560, 1488):
    for py in (790, 920, 1050):
        cv.ellipse(px, py, 17, 17, SOFA_DEEP)
        cv.ellipse(px - 5, py - 6, 6, 6, SOFA_LIGHT)
sd.speckle(cv, 300, 620, 1750, 1210, 8000,
           [SOFA_DARK, sd.mix(SOFA, SOFA_LIGHT, 0.55)], seed=41)

# seat base + front rail
cv.rounded_rect(268, 1180, 1780, 1588, 70, SOFA_DARK)
cv.rounded_rect(292, 1200, 1756, 1564, 58, SOFA)
cv.rect(292, 1478, 1756, 1564, sd.mix(SOFA, SOFA_DARK, 0.45))
stitches(340, 1506, 1708, 1506, n=30, width=6)
# wooden feet
for fx in (360, 1688):
    cv.polygon([(fx - 34, 1578), (fx + 34, 1578), (fx + 22, 1668),
                (fx - 22, 1668)], (96, 64, 40))

# the two surviving seat cushions, bulging either side of the crater
for ccx in (540, 1508):
    cv.grad_ellipse(ccx, 1246, 258, 128, SOFA_LIGHT, SOFA)
    cv.arc(ccx, 1246, 258, 128, 8, 172, SOFA_DARK, 10)
    stitches(ccx - 210, 1188, ccx + 210, 1188, n=12, width=6)
sd.speckle(cv, 300, 1130, 780, 1370, 2200, [SOFA_DARK, SOFA_LIGHT], seed=43)
sd.speckle(cv, 1270, 1130, 1750, 1370, 2200, [SOFA_DARK, SOFA_LIGHT],
           seed=47)

# THE CRATER: torn centre cushion, dark mouth, peeled-back fabric flaps
jagged(CX, 1288, 470, 205, 13, 7, SOFA_DEEP)
jagged(CX, 1288, 420, 172, 12, 13, HOLE)
# stuffing bursting out of the hole, behind where the dog will sit
for (x, y, s) in [(660, 1210, 120), (800, 1160, 135), (1024, 1130, 150),
                  (1250, 1160, 135), (1390, 1210, 120), (720, 1300, 110),
                  (1330, 1300, 110)]:
    puff(x, y, s)
# peeled fabric flaps with stitching, curling away from the tear
flaps = [
    [(600, 1330), (452, 1420), (560, 1500), (700, 1410)],
    [(1448, 1330), (1596, 1420), (1488, 1500), (1348, 1410)],
    [(760, 1430), (700, 1560), (880, 1552), (920, 1440)],
    [(1288, 1430), (1348, 1560), (1168, 1552), (1128, 1440)],
]
for flap in flaps:
    cv.polygon(flap, SOFA_DARK)
    inner = [(CX + (x - CX) * 0.86, y - 16) for (x, y) in flap]
    cv.polygon(inner, sd.mix(SOFA, (240, 230, 205), 0.35))
    stitches(flap[0][0], flap[0][1], flap[1][0], flap[1][1], n=6, width=6)
# a loose thread with a button still attached, dangling from the tear
sd.bezier(cv, (640, 1360), (590, 1440), (640, 1500), (606, 1566),
          (236, 224, 196), 7)
cv.ellipse(606, 1584, 24, 24, SOFA_DEEP)
cv.ellipse(598, 1576, 7, 7, SOFA_LIGHT)

# armrests (drawn over the seat edges), rolled tops
for ax in (196, 1620):
    cv.rounded_rect(ax, 842, ax + 232, 1568, 84, SOFA_DARK)
    cv.rounded_rect(ax + 20, 862, ax + 212, 1548, 70, SOFA)
    cv.grad_ellipse(ax + 116, 900, 118, 74, SOFA_LIGHT, SOFA)
    cv.arc(ax + 116, 900, 118, 74, 180, 360, SOFA_DARK, 9)
    stitches(ax + 48, 980, ax + 48, 1480, n=15, width=6)
    stitches(ax + 184, 980, ax + 184, 1480, n=15, width=6)
sd.speckle(cv, 200, 850, 430, 1560, 2600, [SOFA_DARK, SOFA_LIGHT], seed=53)
sd.speckle(cv, 1620, 850, 1850, 1560, 2600, [SOFA_DARK, SOFA_LIGHT],
           seed=59)
# throw pillow knocked onto the floor, left; chewed corner
sd.soft_shadow(cv, 330, 1768, 230, 62, 0, 18, (70, 40, 28), 0.32,
               lambda y: RUG)
cv.polygon([(150, 1620), (470, 1570), (540, 1760), (220, 1830)],
           (214, 156, 74))
cv.polygon([(185, 1642), (452, 1598), (508, 1744), (242, 1804)],
           (232, 178, 96))
for (x, y) in [(300, 1680), (380, 1658), (340, 1740)]:
    cv.ellipse(x, y, 20, 20, (190, 124, 58))
puff(540, 1600, 62)
puff(150, 1836, 70)

# stuffing drifts on the seat, arms and floor -- the blast radius
for (x, y, s) in [(470, 1150, 84), (1580, 1150, 88), (312, 880, 66),
                  (1736, 872, 70), (560, 1408, 96), (1490, 1408, 96),
                  (420, 1520, 80), (1630, 1520, 80)]:
    puff(x, y, s)
for (x, y, s) in [(640, 1700, 110), (880, 1790, 130), (1180, 1760, 120),
                  (1420, 1680, 104), (760, 1920, 140), (1090, 1950, 150),
                  (1360, 1900, 126), (480, 1880, 104), (1600, 1840, 112),
                  (960, 1660, 84), (1290, 1608, 76)]:
    puff(x, y, s)
# single stray wisps trailing toward the viewer
for (x, y, s) in [(700, 2010, 56), (1240, 2030, 62), (420, 1990, 48),
                  (1660, 1980, 52)]:
    puff(x, y, s)

# ---------------------------------------------------------------- the dog
# tail first: sweeping out to the right across the ruined cushion,
# feathered, with stuffing caught in the tip -- it has been wagging
sd.bezier(cv, (1330, 1330), (1520, 1400), (1640, 1330), (1706, 1210),
          GOLD_DARK, 92)
sd.bezier(cv, (1330, 1322), (1520, 1388), (1636, 1320), (1698, 1206),
          GOLD, 64)
for i in range(26):
    t = i / 25.0
    x = 1360 + 330 * t
    y = 1346 - 120 * t * t + rng.randint(-16, 16)
    cv.thick_line(x, y, x + rng.randint(18, 52), y + rng.randint(24, 58),
                  rng.choice([GOLD, GOLD_TOP, CREAM]), 10)
puff(1712, 1196, 58)

# haunches: big seated thighs either side of the crater
for hx in (712, 1336):
    cv.grad_ellipse(hx, 1306, 216, 252, GOLD_TOP, GOLD_DARK)
    cv.arc(hx, 1306, 216, 252, 200, 340, GOLD_DEEP, 8)
fur_strokes(712, 1306, 190, 226, 90, [GOLD, GOLD_DARK, GOLD_TOP], 61)
fur_strokes(1336, 1306, 190, 226, 90, [GOLD, GOLD_DARK, GOLD_TOP], 67)

# torso: upright, chest out, utterly unbothered
cv.grad_ellipse(CX, 1052, 352, 436, GOLD_TOP, GOLD_DARK)
cv.grad_ellipse(CX, 1120, 238, 348, CREAM, CREAM_SHADE)
fur_strokes(CX, 1052, 330, 410, 170, [GOLD, GOLD_DARK, GOLD_TOP], 71)
fur_strokes(CX, 1120, 210, 320, 110, [CREAM, CREAM_SHADE, GOLD_TOP], 73,
            length=42)
# chest feathering: layered V strokes down the bib
for row in range(7):
    y = 880 + row * 72
    spread = 150 - row * 8
    cv.thick_line(CX - spread, y, CX, y + 58, CREAM_SHADE, 11)
    cv.thick_line(CX + spread, y, CX, y + 58, CREAM_SHADE, 11)

# front legs, straight as columns; left paw planted in stuffing,
# right paw pinning down a torn flap of cushion fabric (the tell)
for lx in (884, 1164):
    cv.rounded_rect(lx - 72, 1170, lx + 72, 1470, 64, GOLD_DARK)
    cv.rounded_rect(lx - 58, 1170, lx + 58, 1462, 52, GOLD)
    fur_strokes(lx, 1320, 48, 140, 36, [GOLD_DARK, GOLD_TOP], lx)
cv.polygon([(1060, 1420), (1276, 1400), (1300, 1520), (1088, 1540)],
           SOFA_DARK)
cv.polygon([(1082, 1432), (1258, 1416), (1276, 1504), (1104, 1520)],
           sd.mix(SOFA, (240, 230, 205), 0.35))
stitches(1082, 1432, 1258, 1416, n=6, width=6)
for lx in (884, 1164):
    cv.grad_ellipse(lx, 1486, 104, 62, GOLD_TOP, GOLD)
    for tx in (-52, 0, 52):
        cv.thick_line(lx + tx, 1448, lx + tx, 1508, GOLD_DEEP, 8)
puff(796, 1520, 74)
puff(952, 1544, 60)

# ears: long golden curtains framing the face, stuffing in the left one
cv.rotated_ellipse(676, 640, 138, 300, 16, GOLD_DEEP)
cv.rotated_ellipse(684, 632, 116, 278, 16, GOLD_DARK)
cv.rotated_ellipse(1372, 640, 138, 300, -16, GOLD_DEEP)
cv.rotated_ellipse(1364, 632, 116, 278, -16, GOLD_DARK)
for (ex, sgn) in [(684, 1), (1364, -1)]:
    for i in range(30):
        y = 420 + i * 16
        x = ex + sgn * (30 - i) + rng.randint(-14, 14)
        cv.thick_line(x, y, x + sgn * rng.randint(6, 26),
                      y + rng.randint(38, 66),
                      rng.choice([GOLD_DARK, GOLD, GOLD_DEEP]), 10)
puff(640, 856, 64)

# head: broad, level, staring down the lens
cv.grad_ellipse(CX, 572, 336, 304, GOLD_TOP, GOLD)
fur_strokes(CX, 500, 300, 220, 120, [GOLD, GOLD_TOP, GOLD_DARK], 79,
            length=30)
# cream cheeks and muzzle
cv.grad_ellipse(842, 712, 168, 150, CREAM, CREAM_SHADE)
cv.grad_ellipse(1206, 712, 168, 150, CREAM, CREAM_SHADE)
cv.grad_ellipse(CX, 724, 204, 152, (255, 242, 210), CREAM)
fur_strokes(CX, 740, 180, 120, 50, [CREAM, CREAM_SHADE], 83, length=26)

# THE FACE: wide innocent eyes, one brow raised, one lid heavy,
# mouth a flat straight line. It was like this when I got here.
for (ex, lid) in [(884, 0.30), (1164, 0.08)]:
    cv.ellipse(ex, 548, 62, 70, (255, 252, 246))
    cv.ellipse(ex, 556, 44, 52, (92, 56, 32))
    cv.ellipse(ex, 560, 26, 32, (30, 20, 16))
    cv.ellipse(ex - 16, 532, 13, 13, (255, 255, 255))
    cv.ellipse(ex + 18, 578, 7, 7, (255, 244, 220))
    # heavy upper lid sweeping down -- the unimpressed half
    cv.polygon([(ex - 66, 512), (ex + 66, 512),
                (ex + 60, 512 + int(74 * lid)),
                (ex - 60, 512 + int(96 * lid))], GOLD)
    cv.arc(ex, 548, 64, 72, 196, 344, INK, 11)
# raised brow (right) vs level brow (left): "who, me?"
cv.arc(884, 452, 78, 40, 205, 335, GOLD_DEEP, 17)
cv.arc(1164, 428, 78, 44, 205, 335, GOLD_DEEP, 17)
# nose, with a tuft of stuffing stuck to it
cv.grad_ellipse(CX, 676, 76, 56, (84, 60, 56), NOSE)
cv.ellipse(CX - 28, 656, 22, 13, (150, 122, 116))
cv.thick_line(CX, 726, CX, 764, INK, 10)
# flat denial mouth, tiny downturn at the corners, one stuffing
# strand hanging from the left corner like a guilty noodle
cv.thick_line(CX - 96, 778, CX + 96, 778, INK, 13)
cv.thick_line(CX - 96, 778, CX - 116, 792, INK, 11)
cv.thick_line(CX + 96, 778, CX + 116, 792, INK, 11)
sd.bezier(cv, (CX - 104, 786), (CX - 130, 836), (CX - 96, 876),
          (CX - 118, 922), STUFF, 17)
sd.bezier(cv, (CX - 104, 786), (CX - 130, 836), (CX - 96, 876),
          (CX - 118, 922), STUFF_SHADE, 7)
puff(CX + 92, 646, 46, shadow=False)
# chin stuffing beardlet
puff(CX - 40, 856, 58)
puff(CX + 120, 838, 48)

# THE CROWN: a triumphant mound of stuffing perched on the head,
# plus wisps still floating down around the ears
puff(CX - 120, 292, 104)
puff(CX + 118, 292, 104)
puff(CX, 238, 128)
puff(CX - 210, 352, 72)
puff(CX + 214, 352, 72)
for (x, y, s) in [(470, 420, 54), (1586, 400, 58), (560, 700, 46),
                  (1500, 716, 50), (392, 980, 62), (1664, 990, 60),
                  (700, 150, 44), (1360, 140, 46)]:
    puff(x, y, s)
# falling fibre trails in the air
for (x, y) in [(520, 560), (1540, 560), (440, 820), (1620, 830),
               (640, 240), (1420, 230)]:
    sd.bezier(cv, (x, y), (x - 30, y + 70), (x + 26, y + 130),
              (x - 8, y + 196), STUFF_SHADE, 8)

# collar with a tag -- a respectable citizen, clearly
cv.arc(CX, 858, 252, 120, 18, 162, (178, 62, 56), 44)
cv.arc(CX, 858, 252, 120, 18, 162, (204, 84, 74), 26)
cv.ellipse(CX, 986, 40, 46, (240, 196, 92))
cv.arc(CX, 986, 40, 46, 0, 360, (196, 148, 56), 8)
sd.sparkle(cv, CX - 14, 968, 12, (255, 246, 210))

# foreground drifts overlapping the rug edge, nearest the viewer
puff(300, 1930, 96)
puff(1780, 1920, 100)
puff(1024, 2052, 120)

# ---------------------------------------------------------------- revision
# First render review: the lamp shade was swallowed by its own glow,
# the wall clock peeked over the stuffing crown like a handle, the
# fallen throw pillow read as a wedge of cheese, the plant leaves
# looked like cactus paddles, and -- worst -- the torn seam itself
# was hidden behind the dog. This pass fixes all five and puts the
# ripped cushion front and centre, under the paws.
#
# 1. clock out, crown redrawn clean against the wall
sd.vgrad(cv, 900, 40, 1150, 190, wall_stops)
for x in range(960, 1150, 128):
    cv.rect(x, 40, x + 26, 190, sd.mix(WALL_TOP, WALL_LINE, 0.35))
sd.speckle(cv, 900, 40, 1150, 190, 500,
           [sd.mix(WALL_TOP, WALL_LINE, 0.5), (248, 238, 214)], seed=97)
puff(CX, 238, 128)
puff(CX - 120, 292, 104)
puff(CX + 118, 292, 104)
#
# 2. lamp + right picture redrawn over the glow so both read again
picture(1740, 350, 175, 220, -0.05, (238, 206, 170), (168, 120, 96))
cv.thick_line(1912, 1330, 1912, 690, (96, 70, 50), 16)
cv.ellipse(1912, 1342, 86, 22, (96, 70, 50))
cv.polygon([(1790, 706), (2022, 638), (1974, 440), (1846, 498)],
           (244, 205, 140))
cv.polygon([(1790, 706), (2022, 638), (2008, 590), (1816, 652)],
           (226, 178, 108))
cv.thick_line(1846, 498, 1974, 440, (196, 148, 84), 12)
puff(1586, 400, 58)
puff(1500, 716, 50)
#
# 3. plant repainted with slender leaves
sd.vgrad(cv, 0, 660, 196, 1162, wall_stops)
sd.speckle(cv, 0, 660, 196, 1162, 700,
           [sd.mix(WALL_TOP, WALL_LINE, 0.5), (248, 238, 214)], seed=101)
for (lx, ly, ang, ln) in [(146, 1080, -70, 300), (110, 1060, -105, 280),
                          (186, 1060, -38, 270), (146, 1020, -88, 340),
                          (70, 1120, -140, 210)]:
    ex = lx + ln * sd.math.cos(sd.math.radians(ang))
    ey = ly + ln * sd.math.sin(sd.math.radians(ang))
    sd.bezier(cv, (146, 1140), (lx, ly), (ex, ey + 40), (ex, ey),
              (84, 138, 84), 20)
    cv.rotated_ellipse(int(ex), int(ey), 62, 24, ang + 24, (102, 162, 98))
    cv.rotated_ellipse(int(ex), int(ey), 44, 15, ang + 24, (126, 184, 118))
cv.polygon([(66, 1330), (226, 1330), (200, 1150), (92, 1150)],
           (168, 96, 66))
cv.rect(58, 1128, 234, 1162, (146, 78, 54))
#
# 4. fallen pillow repainted dusty rose with cream stripes
cv.polygon([(150, 1620), (470, 1570), (540, 1760), (220, 1830)],
           (172, 84, 92))
cv.polygon([(185, 1642), (452, 1598), (508, 1744), (242, 1804)],
           (196, 106, 114))
for t in (0.25, 0.5, 0.75):
    cv.thick_line(185 + 323 * t, 1642 + 102 * t, 242 + 266 * t,
                  1804 - 60 * t, (240, 214, 190), 16)
puff(540, 1600, 62)
puff(150, 1836, 70)
#
# 5. THE TEAR, in the open: jagged rip across the seat front between
#    and beside the paws, fabric flaps peeled down, stuffing spilling
#    out of the gash, loose stitching hanging from the seam
jagged(CX, 1522, 430, 74, 11, 103, SOFA_DEEP)
jagged(CX, 1522, 388, 56, 10, 107, HOLE)
for (x, y, s) in [(700, 1506, 72), (880, 1536, 66), (1170, 1536, 66),
                  (1352, 1506, 72)]:
    puff(x, y, s)
for flap in ([(612, 1470), (500, 1560), (612, 1618), (724, 1530)],
             [(1436, 1470), (1548, 1560), (1436, 1618), (1324, 1530)]):
    cv.polygon(flap, SOFA_DARK)
    inner = [(CX + (x - CX) * 0.88, y - 14) for (x, y) in flap]
    cv.polygon(inner, sd.mix(SOFA, (240, 230, 205), 0.35))
    stitches(flap[0][0], flap[0][1], flap[1][0], flap[1][1], n=6, width=6)
stitches(640, 1452, 1408, 1452, n=22, width=7)
sd.bezier(cv, (1330, 1460), (1380, 1530), (1336, 1580), (1372, 1636),
          (236, 224, 196), 7)
# paws redrawn over the spill: left planted, right still pinning fabric
cv.polygon([(1060, 1420), (1276, 1400), (1300, 1520), (1088, 1540)],
           SOFA_DARK)
cv.polygon([(1082, 1432), (1258, 1416), (1276, 1504), (1104, 1520)],
           sd.mix(SOFA, (240, 230, 205), 0.35))
stitches(1082, 1432, 1258, 1416, n=6, width=6)
for lx in (884, 1164):
    cv.grad_ellipse(lx, 1486, 104, 62, GOLD_TOP, GOLD)
    for tx in (-52, 0, 52):
        cv.thick_line(lx + tx, 1448, lx + tx, 1508, GOLD_DEEP, 8)
puff(796, 1544, 58)
puff(1268, 1552, 54)
#
# 6. extra fibre strokes over the floor drifts so they read as
#    stuffing, not snow
for _ in range(220):
    x = rng.randint(180, 1880)
    y = rng.randint(1560, 2030)
    cv.thick_line(x, y, x + rng.randint(-34, 34), y + rng.randint(-8, 12),
                  rng.choice([STUFF_SHADE, STUFF_DEEP]), 5)

# ---------------------------------------------------------------- output
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
os.makedirs(out_dir, exist_ok=True)
sd.save(cv, os.path.join(out_dir, "entry.png"), 1024, 1024)
