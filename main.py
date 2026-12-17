#!/usr/bin/env python3
"""
Deny Everything: The Golden Retriever Sofa Cushion Contest (v3).

Editorial cartoon, 1024x1024, no text. Pure standard library,
deterministic (fixed seed, no clock, no network). Writes entry.png
into $MAKEFUN_OUTPUT_DIR (default /output).

INTERNAL COMPETITION - 14 genuinely different concepts considered:

 1. Throne of stuffing, feather crown. REJECTED: already used (v1).
 2. Paw pointing at a cat wearing a stuffing tuft. REJECTED: already
    used (v2), and a second animal splits the joke.
 3. Dog in sunglasses, cool and unbothered. REJECTED: sunglasses hide
    the eyes, and the denial lives in the eyes.
 4. Dog whistling, looking at the ceiling. REJECTED: whistling is
    hard to read without music notes, and notes risk reading as text.
 5. Dog hiding behind one tiny cushion, body fully visible. REJECTED:
    classic, but the face (the charm) gets covered.
 6. Dog wearing the torn cushion cover as a cape, hero pose.
    REJECTED: reads as proud, not as denying.
 7. Dog asleep on the wreckage, fake snoring. REJECTED: closed eyes
    kill the guilty expression; sleep reads calm, not caught.
 8. Dog holding a broom, mid-cleanup, caught red-pawed. REJECTED:
    prop needs explaining; broom at small size reads as a stick.
 9. Extreme close-up face only, stuffing in teeth. REJECTED: loses
    the exploded sofa, which is half the brief.
10. Dog tiptoeing away from the sofa, glancing back. REJECTED: side
    profile weakens eye contact with the viewer; denial is frontal.
11. Dog with paws over its eyes ("see no evil"). REJECTED: covers
    the most expressive part of the face.
12. Dog shrugging, both front paws raised, palms out, side-eye,
    stuffing beard and moustache, tilted stuffing halo. WINNER: the
    shrug is the universal one-second "wasn't me" gesture, the face
    stays fully visible and huge, the evidence is literally worn on
    the dog (beard, moustache, head tuft), and the halo made of the
    stolen stuffing is the single extra twist - innocence performed
    with the crime scene as the costume.
13. Dog presenting an empty cushion cover like a magician ("ta-da").
    REJECTED: magician pose reads as showing off, not denying.
14. Split scene: innocent portrait left, chaos right. REJECTED:
    two-panel layout halves the subject size and slows the read.

Winner layout: frontal, subject huge and centred, deep teal wall,
crimson sofa torn open on both sides with white stuffing erupting,
golden dog shrugging in the middle, guilty side-glance, raised
brows, wavy flat mouth, stuffing beard/moustache/tuft, tilted
stuffing halo, feathers everywhere. Strong colour contrast, few
details, no text.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024

# Palette
TEAL_DARK = (16, 66, 72)
TEAL = (22, 92, 99)
TEAL_LIGHT = (34, 118, 124)
FLOOR = (88, 58, 40)
FLOOR_DARK = (70, 45, 31)
SOFA = (168, 38, 48)
SOFA_DARK = (128, 26, 38)
SOFA_LIGHT = (196, 58, 68)
HOLE = (52, 14, 20)
GOLD = (232, 164, 66)
GOLD_DARK = (196, 124, 40)
GOLD_DEEP = (164, 96, 28)
CREAM = (252, 230, 188)
WHITE = (252, 250, 244)
STUFF_SHADE = (222, 218, 205)
INK = (38, 26, 20)
NOSE = (30, 22, 22)
PINK = (232, 140, 140)
PAD = (196, 110, 105)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def span(self, x0, x1, y, color):
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w - 1, x1)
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
            self.span(int(cx - dx), int(cx + dx), y, color)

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
            self.span(int(x0 + dx), int(x1 - dx), y, color)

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
                self.span(int(nodes[i]), int(nodes[i + 1]), y, color)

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
        """A puffy stuffing cloud: shaded base, white lobes on top."""
        self.ellipse(cx, cy + ry * 0.22, rx, ry * 0.85, shade)
        lobes = 9
        for i in range(lobes):
            a = 2 * math.pi * i / lobes + rng.uniform(-0.15, 0.15)
            lx = cx + math.cos(a) * rx * 0.58
            ly = cy + math.sin(a) * ry * 0.5
            lr = rng.uniform(0.34, 0.5) * max(rx, ry)
            self.circle(lx, ly, lr, color)
        self.ellipse(cx, cy, rx * 0.72, ry * 0.66, color)

    def feather(self, cx, cy, length, angle, color=WHITE):
        """One small feather: tapered ellipse plus a centre shaft."""
        ca, sa = math.cos(angle), math.sin(angle)
        steps = int(length)
        for i in range(steps + 1):
            t = i / steps - 0.5
            wdt = (1 - (2 * t) ** 2) * length * 0.16 + 1
            x = cx + ca * t * length
            y = cy + sa * t * length
            self.circle(x, y, wdt, color)
        self.thick_line(cx - ca * length * 0.5, cy - sa * length * 0.5,
                        cx + ca * length * 0.55, cy + sa * length * 0.55,
                        2.5, STUFF_SHADE)


def draw():
    rng = random.Random(20261217)
    c = Canvas(W, H, TEAL)

    # --- Room: teal wall with a soft spotlight, wooden floor ---
    for y in range(H):
        if y < 800:
            t = y / 800
            col = tuple(int(TEAL_LIGHT[i] + (TEAL_DARK[i] - TEAL_LIGHT[i]) * t)
                        for i in range(3))
        else:
            col = FLOOR if (y // 46) % 2 == 0 else FLOOR_DARK
        c.span(0, W - 1, y, col)
    # spotlight glow behind the dog
    for r in range(430, 60, -14):
        t = (430 - r) / 370
        col = tuple(int(TEAL[i] + (70, 150, 148)[i] * 0 + (58 - TEAL[i]) * t * 0.0
                        + (96 - TEAL[i]) * t * 0.35) for i in range(3))
        c.ellipse(512, 470, r, r * 0.92, col)

    # --- Sofa: crimson, torn open on both sides ---
    c.rrect(64, 330, 960, 800, 70, SOFA_DARK)          # back frame
    c.rrect(88, 352, 936, 780, 58, SOFA)               # back cushions
    c.rrect(88, 352, 500, 640, 48, SOFA_LIGHT)         # left cushion sheen
    c.rrect(524, 352, 936, 640, 48, SOFA_LIGHT)        # right cushion sheen
    # torn holes where the stuffing burst out
    c.ellipse(238, 500, 128, 118, HOLE)
    c.ellipse(786, 500, 128, 118, HOLE)
    c.ellipse(238, 500, 104, 94, (70, 20, 28))
    c.ellipse(786, 500, 104, 94, (70, 20, 28))
    # jagged fabric flaps around the holes
    for cx in (238, 786):
        for i in range(10):
            a = 2 * math.pi * i / 10 + 0.3
            x1 = cx + math.cos(a) * 96
            y1 = 500 + math.sin(a) * 86
            x2 = cx + math.cos(a + 0.32) * 96
            y2 = 500 + math.sin(a + 0.32) * 86
            xm = cx + math.cos(a + 0.16) * 138
            ym = 500 + math.sin(a + 0.16) * 124
            c.polygon([(x1, y1), (x2, y2), (xm, ym)], SOFA_DARK)
    # stuffing erupting from both holes
    c.cloud(238, 478, 150, 128, rng)
    c.cloud(786, 478, 150, 128, rng)
    c.cloud(150, 392, 84, 66, rng)
    c.cloud(874, 392, 84, 66, rng)
    c.cloud(330, 372, 76, 58, rng)
    c.cloud(694, 372, 76, 58, rng)
    # seat + arms
    c.rrect(64, 640, 960, 826, 56, SOFA)
    c.rrect(64, 640, 960, 700, 40, SOFA_LIGHT)
    c.rrect(40, 540, 168, 838, 52, SOFA_DARK)          # left arm
    c.rrect(856, 540, 984, 838, 52, SOFA_DARK)         # right arm
    c.rrect(56, 556, 152, 640, 40, SOFA_LIGHT)
    c.rrect(872, 556, 968, 640, 40, SOFA_LIGHT)
    # stuffing spilling over the arms and seat
    c.cloud(104, 548, 72, 46, rng)
    c.cloud(920, 548, 72, 46, rng)
    c.cloud(210, 716, 120, 52, rng)
    c.cloud(814, 716, 120, 52, rng)
    # sofa feet
    c.rrect(120, 826, 168, 872, 10, INK)
    c.rrect(856, 826, 904, 872, 10, INK)

    # --- Dog body (sitting, frontal, huge) ---
    c.ellipse(512, 790, 238, 190, GOLD_DARK)           # body shadow side
    c.ellipse(512, 772, 224, 182, GOLD)                # body
    c.ellipse(512, 812, 140, 128, CREAM)               # chest bib
    # haunches + back feet poking out at the base
    c.ellipse(322, 856, 96, 72, GOLD)
    c.ellipse(702, 856, 96, 72, GOLD)
    c.ellipse(300, 916, 84, 40, GOLD_DARK)
    c.ellipse(724, 916, 84, 40, GOLD_DARK)
    c.ellipse(300, 908, 76, 34, GOLD)
    c.ellipse(724, 908, 76, 34, GOLD)
    for fx in (262, 300, 338, 686, 724, 762):          # toe lines
        c.thick_line(fx, 892, fx, 918, 5, GOLD_DEEP)

    # --- Raised shrug arms (behind head, in front of sofa) ---
    # left arm: shoulder up-out to a raised paw, palm facing viewer.
    # Paws sit clear of the ears so the shrug reads in one second.
    c.thick_line(356, 700, 206, 528, 92, GOLD_DARK)
    c.thick_line(356, 700, 206, 528, 76, GOLD)
    c.thick_line(668, 700, 818, 528, 92, GOLD_DARK)
    c.thick_line(668, 700, 818, 528, 76, GOLD)
    for px, py in ((188, 496), (836, 496)):            # raised paws
        c.ellipse(px, py, 72, 82, GOLD_DARK)
        c.ellipse(px, py - 6, 64, 74, GOLD)
        c.ellipse(px, py + 16, 30, 36, PAD)            # main pad
        for dx, dy in ((-38, -34), (-13, -48), (13, -48), (38, -34)):
            c.ellipse(px + dx, py + dy, 13, 18, PAD)   # toe pads

    # --- Head ---
    # floppy ears first
    c.ellipse(310, 452, 74, 168, GOLD_DEEP)
    c.ellipse(714, 452, 74, 168, GOLD_DEEP)
    c.ellipse(322, 452, 54, 142, GOLD_DARK)
    c.ellipse(702, 452, 54, 142, GOLD_DARK)
    # skull
    c.ellipse(512, 438, 216, 202, GOLD_DARK)
    c.ellipse(512, 426, 208, 194, GOLD)
    c.ellipse(512, 330, 150, 96, (240, 182, 88))       # forehead light
    # cheek fluff
    c.ellipse(348, 540, 70, 84, GOLD)
    c.ellipse(676, 540, 70, 84, GOLD)

    # muzzle
    c.ellipse(512, 548, 122, 92, CREAM)
    c.ellipse(512, 528, 96, 66, (255, 240, 208))
    # nose
    c.ellipse(512, 502, 46, 34, NOSE)
    c.ellipse(496, 490, 16, 10, (110, 96, 96))         # nose shine
    c.thick_line(512, 532, 512, 560, 7, INK)
    # guilty wavy flat mouth (the denial mouth)
    pts = []
    for i in range(41):
        t = i / 40
        x = 438 + t * 148
        y = 578 + math.sin(t * math.pi * 4) * 7
        pts.append((x, y))
    for i in range(len(pts) - 1):
        c.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 8, INK)
    # one stuffing strand stuck to the lip
    c.feather(566, 596, 54, 0.9)

    # --- Eyes: big, side-glancing (caught, looking away) ---
    for ex in (424, 600):
        c.ellipse(ex, 416, 47, 54, WHITE)              # sclera
        c.ellipse(ex - 17, 424, 25, 30, INK)           # pupil glancing left
        c.circle(ex - 25, 410, 9, WHITE)               # catchlight
        c.circle(ex - 8, 436, 4, WHITE)
        # heavy upper lid line
        c.arc(ex, 408, 50, 52, math.pi * 1.08, math.pi * 1.92, 10, GOLD_DEEP)
    # raised innocent brows, high and arched
    c.arc(424, 348, 56, 34, math.pi * 1.12, math.pi * 1.88, 13, GOLD_DEEP)
    c.arc(600, 348, 56, 34, math.pi * 1.12, math.pi * 1.88, 13, GOLD_DEEP)
    # blush of guilt
    c.ellipse(372, 512, 34, 20, PINK)
    c.ellipse(652, 512, 34, 20, PINK)

    # --- Evidence worn on the dog ---
    # stuffing moustache (two white wings under the nose)
    c.cloud(452, 556, 58, 30, rng)
    c.cloud(572, 556, 58, 30, rng)
    # stuffing beard around the chin
    c.cloud(512, 652, 128, 62, rng)
    c.cloud(404, 618, 66, 48, rng)
    c.cloud(620, 618, 66, 48, rng)
    c.cloud(512, 700, 92, 48, rng)
    # redraw the wavy mouth over the moustache so it still reads
    for i in range(len(pts) - 1):
        c.thick_line(pts[i][0], pts[i][1] + 16, pts[i + 1][0],
                     pts[i + 1][1] + 16, 8, INK)
    # stuffing tuft on top of the head
    c.cloud(512, 238, 92, 52, rng)
    c.cloud(430, 262, 56, 38, rng)
    c.cloud(594, 262, 56, 38, rng)
    # tilted halo made of stuffing - performed innocence
    for i in range(26):
        a = 2 * math.pi * i / 26
        hx = 512 + math.cos(a) * 128
        hy = 168 + math.sin(a) * 30 + math.cos(a) * 16   # tilted ring
        c.circle(hx, hy, 17, STUFF_SHADE)
    for i in range(26):
        a = 2 * math.pi * i / 26
        hx = 512 + math.cos(a) * 128
        hy = 162 + math.sin(a) * 30 + math.cos(a) * 16
        c.circle(hx, hy, 15, WHITE)
    # a sofa spring poking out of the beard
    sx, sy = 606, 668
    prev = (sx, sy)
    for i in range(1, 31):
        t = i / 30
        x = sx + t * 66 + math.sin(t * math.pi * 6) * 12
        y = sy + t * 44 - math.cos(t * math.pi * 6) * 6
        c.thick_line(prev[0], prev[1], x, y, 6, (120, 124, 132))
        prev = (x, y)

    # --- Feathers and stuffing everywhere ---
    for _ in range(90):
        x = rng.uniform(30, 994)
        y = rng.uniform(40, 980)
        # keep the face clear
        if 330 < x < 694 and 250 < y < 640:
            continue
        c.feather(x, y, rng.uniform(26, 58), rng.uniform(0, math.pi))
    for _ in range(46):
        x = rng.uniform(30, 994)
        y = rng.uniform(60, 990)
        if 330 < x < 694 and 250 < y < 640:
            continue
        c.circle(x, y, rng.uniform(5, 13), WHITE)
    # stuffing drifts on the floor
    c.cloud(196, 952, 150, 44, rng)
    c.cloud(828, 952, 150, 44, rng)
    c.cloud(512, 972, 180, 40, rng)
    for _ in range(26):
        c.feather(rng.uniform(40, 984), rng.uniform(880, 1000),
                  rng.uniform(30, 56), rng.uniform(-0.4, 0.4))

    return c


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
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


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw()
    write_png(canvas, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
