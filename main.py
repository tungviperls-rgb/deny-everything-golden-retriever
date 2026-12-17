#!/usr/bin/env python3
"""
Deny Everything: The Golden Retriever Sofa Cushion Contest (v4).

Editorial cartoon, 1024x1024, no text. Pure standard library,
deterministic (fixed seed, no clock, no network). Writes entry.png
into $MAKEFUN_OUTPUT_DIR (fallback /output, then ./output), 0644.

History: v1 stuffing-crown throne, v2 blame-the-cat, v3 shrug with
stuffing beard and tilted halo. v4 needs a NEW gag mechanism.

INTERNAL COMPETITION - 14 genuinely different concepts, scored on
thumbnail readability / denial clarity / novelty vs v1-v3 (each /10):

 1. Stuffing crown on a throne of wreckage.        6/5/0 REJECTED v1.
 2. Paw pointing at a framed cat.                  7/8/0 REJECTED v2.
 3. Two-paw shrug, stuffing beard, tilted halo.    9/9/0 REJECTED v3.
 4. Sunglasses, cool unbothered pose.              6/4/6 REJECTED:
    shades hide the eyes and the denial lives in the eyes.
 5. Fake faint / playing dead on the wreckage.     7/5/7 REJECTED:
    closed eyes read as sleep, not as caught.
 6. Hiding behind one tiny cushion.                8/6/5 REJECTED:
    covers the face, which carries the charm.
 7. Sitting ON the stuffing pile, squashing it flat, stuffing
    squirting out both sides.                      8/7/8 strong, but
    the squashed pile reads as a beanbag at thumbnail size.
 8. Both paws pointing at the viewer: "YOU did it".
                                                   7/9/8 strong, but
    foreshortened pointing paws risk reading as the v3 shrug.
 9. Detective with an oversized magnifying glass inspecting a
    pawprint.                                      7/7/9 charming,
    but the lens + pawprint need a second look to decode.
10. Sweeping stuffing under the rug, big bulge.    7/8/8 good, but
    broom reads as a stick and the bulge is low in frame.
11. Sewing the cushion shut, needle and thread.   6/8/8 needle and
    thread vanish at thumbnail size.
12. Witness-stand courtroom denial.               6/7/7 furniture
    props crowd out the sofa, which is half the brief.
13. Wearing the torn cushion cover as a cape.     7/4/6 REJECTED:
    reads proud, not denying.
14. HASTY TAPE REPAIR: both exploded cushions sealed with huge
    beige tape X-strips, stuffing bulging out around every strip,
    dog centre-frame pressing one strip down with a paw, tape roll
    in the other paw, a stray strip stuck across its own forehead,
    guilty side-eye at the viewer.                10/10/10 WINNER:
    the tape X is the biggest, simplest shape in the picture and
    says "cover-up" in one second; the face stays huge and clear;
    the mechanism (frantic repair) is new vs crown/cat/shrug; the
    forehead strip is the single extra twist - the repairer is
    wearing the evidence.

Winner layout: frontal, subject huge and centred, plum wall with
crooked picture and lit lamp, emerald sofa torn open both sides,
white stuffing erupting and bulging around giant tape X-strips,
golden dog caught mid-repair, pawprints in the stuffing dust on a
patterned rug, springs, feathers everywhere. No text.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024

# Palette
PLUM_DARK = (52, 34, 62)
PLUM = (74, 48, 86)
PLUM_LIGHT = (98, 66, 110)
FLOOR = (96, 62, 40)
FLOOR_DARK = (76, 48, 30)
RUG = (150, 44, 54)
RUG_DARK = (116, 32, 42)
RUG_CREAM = (236, 204, 158)
SOFA = (24, 116, 96)
SOFA_DARK = (14, 84, 70)
SOFA_LIGHT = (38, 146, 118)
HOLE = (8, 40, 34)
TAPE = (238, 214, 160)
TAPE_DARK = (206, 178, 118)
TAPE_LIGHT = (252, 238, 198)
GOLD = (234, 166, 66)
GOLD_LIGHT = (246, 190, 96)
GOLD_DARK = (198, 126, 40)
GOLD_DEEP = (162, 94, 26)
CREAM = (253, 232, 190)
WHITE = (253, 251, 245)
STUFF_SHADE = (224, 220, 206)
INK = (36, 24, 18)
NOSE = (30, 22, 22)
PINK = (234, 142, 140)
PAD = (198, 112, 106)
METAL = (150, 156, 166)
LAMP = (252, 196, 92)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def span(self, x0, x1, y, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, int(x0))
        x1 = min(self.w - 1, int(x1))
        if x1 < x0:
            return
        i = (y * self.w + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(cx - dx, cx + dx, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        for y in range(y0, y1 + 1):
            if y < y0 + r:
                dy = (y0 + r) - y
                dx = r - math.sqrt(max(0, r * r - dy * dy))
            elif y > y1 - r:
                dy = y - (y1 - r)
                dx = r - math.sqrt(max(0, r * r - dy * dy))
            else:
                dx = 0
            self.span(x0 + dx, x1 - dx, y, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(nodes[i], nodes[i + 1], y, color)

    def thick_line(self, x1, y1, x2, y2, width, color):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        r = width / 2
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = 90
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            x = cx + rx * math.cos(a)
            y = cy + ry * math.sin(a)
            if prev:
                self.thick_line(prev[0], prev[1], x, y, width, color)
            prev = (x, y)

    def cloud(self, cx, cy, rx, ry, rng, color=WHITE, shade=STUFF_SHADE):
        """Puffy stuffing cloud: shaded base, white lobes on top."""
        self.ellipse(cx, cy + ry * 0.24, rx, ry * 0.85, shade)
        for i in range(10):
            a = 2 * math.pi * i / 10 + rng.uniform(-0.15, 0.15)
            lx = cx + math.cos(a) * rx * 0.58
            ly = cy + math.sin(a) * ry * 0.5
            self.circle(lx, ly, rng.uniform(0.34, 0.5) * max(rx, ry), color)
        self.ellipse(cx, cy, rx * 0.72, ry * 0.66, color)

    def feather(self, cx, cy, length, angle, color=WHITE):
        ca, sa = math.cos(angle), math.sin(angle)
        steps = int(length)
        for i in range(steps + 1):
            t = i / steps - 0.5
            wdt = (1 - (2 * t) ** 2) * length * 0.16 + 1
            self.circle(cx + ca * t * length, cy + sa * t * length, wdt, color)
        self.thick_line(cx - ca * length * 0.5, cy - sa * length * 0.5,
                        cx + ca * length * 0.55, cy + sa * length * 0.55,
                        2.5, STUFF_SHADE)

    def tape_strip(self, cx, cy, length, width, angle):
        """One hasty strip of packing tape: shadow, body, sheen, torn ends."""
        ca, sa = math.cos(angle), math.sin(angle)
        px, py = -sa, ca  # perpendicular

        def pt(along, across):
            return (cx + ca * along + px * across,
                    cy + sa * along + py * across)

        hl, hw = length / 2, width / 2
        # drop shadow
        self.polygon([pt(-hl + 7, -hw + 9), pt(hl + 7, -hw + 9),
                      pt(hl + 7, hw + 9), pt(-hl + 7, hw + 9)], HOLE)
        # body with zigzag torn ends
        pts = [pt(-hl, -hw), pt(hl - 12, -hw), pt(hl + 8, -hw * 0.45),
               pt(hl - 10, 0), pt(hl + 8, hw * 0.45), pt(hl - 12, hw),
               pt(-hl + 12, hw), pt(-hl - 8, hw * 0.45), pt(-hl + 10, 0),
               pt(-hl - 8, -hw * 0.45)]
        self.polygon(pts, TAPE)
        # edge shading + centre sheen
        self.polygon([pt(-hl + 6, hw - 9), pt(hl - 6, hw - 9),
                      pt(hl - 6, hw), pt(-hl + 6, hw)], TAPE_DARK)
        self.polygon([pt(-hl + 14, -hw * 0.42), pt(hl - 14, -hw * 0.42),
                      pt(hl - 14, -hw * 0.05), pt(-hl + 14, -hw * 0.05)],
                     TAPE_LIGHT)
        # a couple of wrinkles across the strip
        for frac in (-0.28, 0.05, 0.34):
            a = pt(hl * 2 * frac, -hw + 4)
            b = pt(hl * 2 * frac + 10, hw - 4)
            self.thick_line(a[0], a[1], b[0], b[1], 3.5, TAPE_DARK)

    def pawprint(self, cx, cy, scale, angle, color):
        ca, sa = math.cos(angle), math.sin(angle)
        self.ellipse(cx, cy, 17 * scale, 13 * scale, color)
        for dx, dy in ((-20, -14), (-7, -20), (7, -20), (20, -14)):
            x = cx + (dx * ca - dy * sa) * scale
            y = cy + (dx * sa + dy * ca) * scale
            self.ellipse(x, y, 6.5 * scale, 8.5 * scale, color)


def draw():
    rng = random.Random(20261218)
    c = Canvas(W, H, PLUM)

    # --- Room: plum wall, spotlight, skirting, plank floor ---
    for y in range(H):
        if y < 806:
            t = y / 806
            col = tuple(int(PLUM_LIGHT[i] + (PLUM_DARK[i] - PLUM_LIGHT[i]) * t)
                        for i in range(3))
        else:
            col = FLOOR if (y // 44) % 2 == 0 else FLOOR_DARK
        c.span(0, W - 1, y, col)
    for r in range(440, 70, -16):  # warm spotlight behind the dog
        t = (440 - r) / 370
        glow = (132, 96, 110)
        col = tuple(int(PLUM[i] + (glow[i] - PLUM[i]) * t * 0.38)
                    for i in range(3))
        c.ellipse(512, 460, r, r * 0.92, col)
    # wallpaper dots
    for gy in range(36, 800, 64):
        for gx in range(36 + (gy // 64 % 2) * 32, 1024, 64):
            c.circle(gx, gy, 4, (112, 80, 124))
    c.rrect(0, 786, 1023, 812, 4, (40, 26, 48))  # skirting board
    for x in range(60, 1024, 128):               # floor plank seams
        c.thick_line(x, 812, x - 46, 1023, 4, FLOOR_DARK)

    # crooked picture frame, top-left (a bone portrait, knocked askew)
    c.polygon([(86, 84), (268, 60), (286, 218), (104, 242)], (120, 84, 44))
    c.polygon([(104, 100), (254, 80), (268, 202), (118, 222)], (238, 226, 196))
    bx, by = 186, 152  # bone
    c.thick_line(bx - 42, by + 16, bx + 42, by - 16, 26, (210, 188, 150))
    for dx, dy in ((-50, 6), (-38, 28), (38, -28), (50, -6)):
        c.circle(bx + dx, by + dy, 17, (210, 188, 150))

    # lit floor lamp, top-right
    for r in range(150, 30, -18):
        t = (150 - r) / 120
        col = tuple(int(PLUM[i] + (LAMP[i] - PLUM[i]) * t * 0.30)
                    for i in range(3))
        c.circle(908, 150, r, col)
    c.thick_line(908, 196, 908, 470, 10, (58, 40, 34))
    c.polygon([(852, 196), (964, 196), (936, 104), (880, 104)], LAMP)
    c.polygon([(852, 196), (964, 196), (956, 172), (860, 172)],
              (232, 164, 70))
    c.ellipse(908, 478, 52, 12, (58, 40, 34))

    # patterned rug under the sofa
    c.ellipse(512, 946, 470, 96, RUG_DARK)
    c.ellipse(512, 940, 452, 88, RUG)
    c.ellipse(512, 940, 392, 70, RUG_DARK)
    c.ellipse(512, 940, 368, 62, RUG)
    for i in range(26):
        a = 2 * math.pi * i / 26
        c.circle(512 + math.cos(a) * 420, 940 + math.sin(a) * 78, 7, RUG_CREAM)

    # --- Sofa: emerald, torn open on both sides ---
    c.ellipse(512, 852, 470, 42, (30, 18, 24))        # sofa shadow
    c.rrect(66, 332, 958, 802, 70, SOFA_DARK)         # back frame
    c.rrect(90, 354, 934, 782, 58, SOFA)              # back cushions
    c.rrect(90, 354, 502, 642, 48, SOFA_LIGHT)
    c.rrect(522, 354, 934, 642, 48, SOFA_LIGHT)
    # cushion buttons + piping seams
    for bx in (180, 330, 694, 844):
        for by in (430, 560):
            c.circle(bx, by, 9, SOFA_DARK)
            c.circle(bx - 2, by - 2, 4, SOFA_LIGHT)
    c.thick_line(512, 366, 512, 636, 7, SOFA_DARK)
    # torn holes
    for cx in (240, 784):
        c.ellipse(cx, 502, 132, 122, HOLE)
        c.ellipse(cx, 502, 108, 98, (16, 62, 52))
        for i in range(11):  # jagged fabric flaps
            a = 2 * math.pi * i / 11 + 0.3
            x1 = cx + math.cos(a) * 100
            y1 = 502 + math.sin(a) * 90
            x2 = cx + math.cos(a + 0.3) * 100
            y2 = 502 + math.sin(a + 0.3) * 90
            xm = cx + math.cos(a + 0.15) * 144
            ym = 502 + math.sin(a + 0.15) * 130
            c.polygon([(x1, y1), (x2, y2), (xm, ym)], SOFA_DARK)
    # stuffing erupting from both holes
    for cx in (240, 784):
        c.cloud(cx, 482, 152, 130, rng)
        c.cloud(cx - 92, 398, 82, 64, rng)
        c.cloud(cx + 92, 398, 82, 64, rng)
        c.cloud(cx, 592, 118, 62, rng)
    # seat + arms
    c.rrect(66, 642, 958, 828, 56, SOFA)
    c.rrect(66, 642, 958, 702, 40, SOFA_LIGHT)
    c.rrect(42, 542, 170, 840, 52, SOFA_DARK)
    c.rrect(854, 542, 982, 840, 52, SOFA_DARK)
    c.rrect(58, 558, 154, 642, 40, SOFA_LIGHT)
    c.rrect(870, 558, 966, 642, 40, SOFA_LIGHT)
    c.cloud(106, 550, 74, 46, rng)    # stuffing spilling over arms
    c.cloud(918, 550, 74, 46, rng)
    c.cloud(216, 720, 118, 50, rng)   # and over the seat
    c.cloud(808, 720, 118, 50, rng)
    c.rrect(122, 828, 170, 874, 10, INK)   # feet
    c.rrect(854, 828, 902, 874, 10, INK)
    # a sofa spring escaping each hole
    for sx, sy, sgn in ((150, 430, -1), (874, 430, 1)):
        prev = (sx, sy)
        for i in range(1, 31):
            t = i / 30
            x = sx + sgn * t * 58 + math.sin(t * math.pi * 6) * 11
            y = sy - t * 52 - math.cos(t * math.pi * 6) * 6
            c.thick_line(prev[0], prev[1], x, y, 6, METAL)
            prev = (x, y)

    # --- THE GAG: giant tape X-strips sealing both exploded cushions ---
    # Stuffing bulges out AROUND the tape first, then the tape goes on
    # top so the X stays the biggest readable shape in the picture.
    for cx, tilt in ((212, 0.06), (812, -0.05)):
        c.cloud(cx - 128, 416, 58, 46, rng)
        c.cloud(cx + 128, 416, 58, 46, rng)
        c.cloud(cx - 122, 596, 60, 44, rng)
        c.cloud(cx + 122, 596, 60, 44, rng)
        c.cloud(cx, 376, 70, 40, rng)
        c.cloud(cx, 630, 78, 40, rng)
        c.tape_strip(cx, 502, 408, 88, 0.72 + tilt)
        c.tape_strip(cx, 502, 408, 88, -0.72 + tilt)
        # small tufts escaping over the tape edges
        c.cloud(cx - 96, 404, 40, 30, rng)
        c.cloud(cx + 96, 604, 42, 30, rng)
    # one extra desperate horizontal strip, left cushion only
    c.tape_strip(212, 502, 340, 56, 0.03)

    # --- Dog body (sitting, frontal, huge) ---
    c.ellipse(512, 800, 242, 192, GOLD_DARK)
    c.ellipse(512, 782, 228, 184, GOLD)
    c.ellipse(512, 822, 142, 128, CREAM)              # chest bib
    for i in range(46):                               # fur tufts, body edge
        a = math.pi * (0.08 + 0.84 * i / 45)
        x = 512 + math.cos(a) * 226
        y = 782 + math.sin(a) * 182
        c.thick_line(x, y, x + math.cos(a) * 20, y + math.sin(a) * 20,
                     7, GOLD_DARK)
    c.ellipse(324, 862, 98, 74, GOLD)                 # haunches
    c.ellipse(700, 862, 98, 74, GOLD)
    c.ellipse(302, 918, 86, 42, GOLD_DARK)            # back feet
    c.ellipse(722, 918, 86, 42, GOLD_DARK)
    c.ellipse(302, 910, 78, 36, GOLD)
    c.ellipse(722, 910, 78, 36, GOLD)
    for fx in (264, 302, 340, 684, 722, 760):
        c.thick_line(fx, 894, fx, 922, 5, GOLD_DEEP)
    # tail thumping guiltily at the side, stuffing stuck to it
    c.thick_line(712, 856, 836, 908, 54, GOLD_DARK)
    c.thick_line(712, 852, 836, 902, 42, GOLD)
    c.cloud(838, 900, 44, 32, rng)

    # --- Arms: left paw pressing tape down, right paw holding the roll ---
    c.thick_line(372, 706, 228, 600, 94, GOLD_DARK)   # left arm up-out
    c.thick_line(372, 706, 228, 600, 78, GOLD)
    c.thick_line(652, 706, 758, 786, 94, GOLD_DARK)   # right arm down-out
    c.thick_line(652, 706, 758, 786, 78, GOLD)

    # tape roll in the right paw: big donut, strand unrolling to the floor
    c.circle(806, 806, 86, TAPE_DARK)
    c.circle(800, 798, 84, TAPE)
    c.circle(800, 798, 52, TAPE_LIGHT)
    c.circle(800, 798, 40, (196, 168, 112))           # cardboard core
    c.circle(800, 798, 28, HOLE)
    for i in range(20):                               # wound-tape rings
        a = 2 * math.pi * i / 20
        c.thick_line(800 + math.cos(a) * 56, 798 + math.sin(a) * 56,
                     800 + math.cos(a) * 80, 798 + math.sin(a) * 80,
                     3, TAPE_DARK)
    strand = [(742, 862), (690, 916), (716, 962), (640, 986), (566, 972)]
    for i in range(len(strand) - 1):                  # loose strand on rug
        c.thick_line(strand[i][0], strand[i][1],
                     strand[i + 1][0], strand[i + 1][1], 30, TAPE_DARK)
    for i in range(len(strand) - 1):
        c.thick_line(strand[i][0], strand[i][1] - 4,
                     strand[i + 1][0], strand[i + 1][1] - 4, 24, TAPE)
    # right paw gripping the top of the roll, toes curled over it
    c.ellipse(758, 742, 64, 54, GOLD_DARK)
    c.ellipse(758, 735, 57, 48, GOLD)
    for dx in (-36, -12, 12, 36):
        c.ellipse(758 + dx, 772, 13, 20, GOLD)
        c.thick_line(758 + dx, 756, 758 + dx, 782, 4, GOLD_DEEP)
    # left paw flat on the tape X, pressing it down, clear of the ear
    c.ellipse(208, 612, 72, 62, GOLD_DARK)
    c.ellipse(208, 605, 64, 55, GOLD)
    c.ellipse(208, 620, 28, 23, PAD)
    for dx, dy in ((-40, -27), (-14, -40), (14, -40), (40, -27)):
        c.ellipse(208 + dx, 605 + dy, 12, 16, PAD)

    # --- Head ---
    c.ellipse(312, 456, 76, 170, GOLD_DEEP)           # floppy ears
    c.ellipse(712, 456, 76, 170, GOLD_DEEP)
    c.ellipse(324, 456, 56, 144, GOLD_DARK)
    c.ellipse(700, 456, 56, 144, GOLD_DARK)
    for ex in (324, 700):                             # ear fur strokes
        for i in range(9):
            y = 340 + i * 30
            c.thick_line(ex - 34, y, ex - 12, y + 44, 6, GOLD_DEEP)
            c.thick_line(ex + 34, y, ex + 12, y + 44, 6, GOLD_DEEP)
    c.ellipse(512, 442, 218, 204, GOLD_DARK)          # skull
    c.ellipse(512, 430, 210, 196, GOLD)
    c.ellipse(512, 334, 152, 98, GOLD_LIGHT)          # forehead light
    c.ellipse(350, 544, 72, 86, GOLD)                 # cheek fluff
    c.ellipse(674, 544, 72, 86, GOLD)
    for i in range(40):                               # fur tufts, skull edge
        a = math.pi * (1.02 + 0.96 * i / 39)
        x = 512 + math.cos(a) * 206
        y = 430 + math.sin(a) * 192
        c.thick_line(x, y, x + math.cos(a) * 10, y + math.sin(a) * 10,
                     6, GOLD_DARK)

    # muzzle + nose
    c.ellipse(512, 552, 124, 94, CREAM)
    c.ellipse(512, 532, 98, 68, (255, 242, 210))
    c.ellipse(512, 506, 47, 35, NOSE)
    c.ellipse(496, 494, 16, 10, (112, 98, 98))
    c.thick_line(512, 536, 512, 562, 7, INK)
    # guilty wavy flat mouth
    pts = [(440 + (i / 40) * 144,
            584 + math.sin((i / 40) * math.pi * 4) * 7) for i in range(41)]
    for i in range(len(pts) - 1):
        c.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 8, INK)
    c.feather(572, 604, 52, 0.9)                      # feather stuck to lip

    # eyes: big, side-glancing toward the tape roll (caught mid-repair)
    for ex in (426, 598):
        c.ellipse(ex, 420, 48, 55, WHITE)
        c.ellipse(ex + 18, 428, 26, 31, INK)
        c.circle(ex + 10, 414, 9, WHITE)
        c.circle(ex + 27, 440, 4, WHITE)
        c.arc(ex, 412, 51, 53, math.pi * 1.08, math.pi * 1.92, 10, GOLD_DEEP)
    # brows: one high innocent arch, one lower - asymmetric guilt
    c.arc(426, 350, 57, 35, math.pi * 1.12, math.pi * 1.88, 13, GOLD_DEEP)
    c.arc(598, 362, 57, 30, math.pi * 1.12, math.pi * 1.88, 13, GOLD_DEEP)
    c.ellipse(374, 516, 34, 20, PINK)                 # blush of guilt
    c.ellipse(650, 516, 34, 20, PINK)

    # --- Evidence worn by the repairer ---
    c.cloud(544, 480, 30, 18, rng)                    # stuffing on the nose
    c.cloud(336, 330, 52, 36, rng)                    # tuft on one ear
    c.cloud(648, 264, 54, 36, rng)                    # tuft on the crown
    # stray tape strip stuck diagonally across the forehead
    c.tape_strip(452, 280, 168, 44, -0.38)
    # small tape patch on the chest, holding nothing at all
    c.tape_strip(438, 838, 104, 38, 0.85)

    # --- Feathers, stuffing dust, pawprints ---
    for _ in range(95):
        x, y = rng.uniform(28, 996), rng.uniform(36, 986)
        if 322 < x < 702 and 240 < y < 650:           # keep the face clear
            continue
        c.feather(x, y, rng.uniform(26, 58), rng.uniform(0, math.pi))
    for _ in range(50):
        x, y = rng.uniform(28, 996), rng.uniform(56, 992)
        if 322 < x < 702 and 240 < y < 650:
            continue
        c.circle(x, y, rng.uniform(5, 13), WHITE)
    c.cloud(190, 956, 148, 42, rng)                   # drifts on the floor
    c.cloud(842, 952, 140, 40, rng)
    # pawprint trail in the stuffing dust, leading straight to the dog
    for px, py, ang in ((150, 988, 0.5), (238, 962, 0.35), (330, 984, 0.2),
                        (420, 958, 0.05)):
        c.pawprint(px, py, 1.15, ang, STUFF_SHADE)
        c.pawprint(px - 3, py - 4, 1.15, ang, WHITE)
    for _ in range(24):
        c.feather(rng.uniform(40, 984), rng.uniform(884, 1002),
                  rng.uniform(30, 56), rng.uniform(-0.4, 0.4))

    # --- Deterministic grain over everything (watercolour feel) ---
    for _ in range(9000):
        x = rng.randrange(W)
        y = rng.randrange(H)
        i = (y * W + x) * 3
        d = rng.choice((-9, -6, 6, 9))
        for k in range(3):
            c.px[i + k] = max(0, min(255, c.px[i + k] + d))

    return c


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h,
                                      8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else "./output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(draw(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
