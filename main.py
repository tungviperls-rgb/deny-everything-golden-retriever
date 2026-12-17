#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa -- entry v6.

Editorial cartoon, drawn entirely with the Python standard library.
Gag: "Incognito" -- a golden retriever sits dead centre of an exploded
sofa, white stuffing everywhere, wearing oversized sunglasses and a fake
moustache. Nobody will recognise the culprit. Nobody at all.

Deterministic: no randomness at runtime, no network, no third-party code.
Writes a 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png, or argv[1]/entry.png,
or /output/entry.png by default.
"""

import math
import os
import struct
import sys
import zlib

W = H = 1024

# Palette -- deep teal room so the golden dog and rust sofa pop at thumbnail size.
WALL = (20, 69, 82)
WALL_DARK = (15, 53, 64)
FLOOR = (92, 58, 40)
FLOOR_DARK = (74, 45, 30)
SOFA = (196, 74, 52)
SOFA_DARK = (158, 54, 38)
SOFA_LIGHT = (216, 98, 70)
DOG = (232, 168, 76)
DOG_DARK = (198, 128, 46)
DOG_EAR = (176, 108, 38)
CREAM = (250, 232, 198)
FLUFF = (252, 250, 244)
FLUFF_SHADE = (222, 216, 200)
INK = (28, 24, 22)
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        x0, x1 = max(0, int(x0)), min(self.w - 1, int(x1))
        y0, y1 = max(0, int(y0)), min(self.h - 1, int(y1))
        row = bytes(color) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.rect(cx - dx, y, cx + dx, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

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
                self.rect(nodes[i], y, nodes[i + 1], y, color)

    def thick_line(self, x1, y1, x2, y2, width, color):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color)

    def polyline(self, pts, width, color):
        for a, b in zip(pts, pts[1:]):
            self.thick_line(a[0], a[1], b[0], b[1], width, color)

    def blob(self, cx, cy, r, color=FLUFF, shade=FLUFF_SHADE):
        """A puff of sofa stuffing: shaded base, white lobes on top."""
        for dx, dy, rr in ((-0.55, 0.18, 0.62), (0.0, 0.30, 0.72), (0.55, 0.18, 0.62)):
            self.circle(cx + dx * r, cy + dy * r + 6, rr * r, shade)
        for dx, dy, rr in ((-0.55, 0.10, 0.60), (-0.18, -0.28, 0.66),
                           (0.28, -0.22, 0.62), (0.58, 0.12, 0.56), (0.0, 0.22, 0.70)):
            self.circle(cx + dx * r, cy + dy * r, rr * r, color)


def draw():
    c = Canvas(W, H, WALL)

    # --- room -------------------------------------------------------------
    c.rect(0, 760, W, H, FLOOR)
    for i, y in enumerate(range(800, H, 56)):          # floorboards
        c.rect(0, y, W, y + 5, FLOOR_DARK)
    c.rect(0, 748, W, 762, WALL_DARK)                  # skirting line
    # a picture frame knocked crooked by the explosion
    c.polygon([(96, 96), (268, 66), (292, 210), (118, 244)], (240, 196, 92))
    c.polygon([(116, 112), (252, 88), (272, 196), (134, 224)], (168, 206, 214))
    c.polygon([(150, 208), (206, 128), (240, 200)], (90, 140, 96))
    c.circle(232, 116, 16, (250, 220, 110))

    # --- exploded sofa ------------------------------------------------------
    # backrest, split by a jagged tear
    c.rounded_rect(120, 330, 904, 700, 70, SOFA_DARK)
    c.rounded_rect(140, 348, 884, 690, 60, SOFA)
    # seat base
    c.rounded_rect(104, 640, 920, 830, 46, SOFA_DARK)
    c.rounded_rect(124, 652, 900, 812, 40, SOFA)
    # armrests
    c.rounded_rect(84, 520, 226, 826, 56, SOFA_DARK)
    c.rounded_rect(798, 520, 940, 826, 56, SOFA_DARK)
    c.ellipse(155, 548, 62, 40, SOFA_LIGHT)
    c.ellipse(869, 548, 62, 40, SOFA_LIGHT)
    # sofa feet
    c.rect(170, 826, 208, 868, INK)
    c.rect(816, 826, 854, 868, INK)

    # jagged tear across the backrest with stuffing bursting out
    tear = [(168, 452), (252, 420), (318, 470), (396, 424), (470, 474),
            (548, 428), (624, 472), (700, 424), (772, 466), (856, 438)]
    c.polyline(tear, 30, INK)
    for x, y, r in ((210, 442, 52), (330, 448, 60), (452, 452, 54),
                    (576, 450, 58), (696, 446, 60), (812, 452, 50)):
        c.blob(x, y, r)
    # torn seat cushions, stuffing spilling either side of the dog
    c.blob(268, 700, 74)
    c.blob(756, 700, 74)
    c.blob(196, 618, 52)
    c.blob(828, 618, 52)
    # a popped spring, left; a bent spring, right
    spring = [(238 + (26 if i % 2 else -26), 560 - i * 26) for i in range(6)]
    c.polyline(spring, 9, (176, 182, 188))
    spring2 = [(786 + (22 if i % 2 else -22), 566 - i * 22) for i in range(5)]
    c.polyline(spring2, 9, (176, 182, 188))

    # --- the dog, dead centre, very large -----------------------------------
    # tail sweeping out to the right, unbothered
    c.thick_line(640, 760, 820, 700, 74, DOG_DARK)
    c.thick_line(700, 742, 830, 694, 52, DOG)
    # body
    c.ellipse(512, 700, 196, 190, DOG_DARK)
    c.ellipse(512, 692, 182, 178, DOG)
    c.ellipse(512, 724, 112, 128, CREAM)              # chest
    # front legs planted either side, paws forward
    for x in (408, 616):
        c.rounded_rect(x - 44, 700, x + 44, 856, 40, DOG)
        c.ellipse(x, 862, 62, 34, DOG)
        c.ellipse(x, 868, 52, 26, CREAM)
        for tx in (-26, 0, 26):                        # toe lines
            c.thick_line(x + tx, 846, x + tx, 874, 7, DOG_DARK)
    # haunches
    c.ellipse(352, 792, 84, 66, DOG)
    c.ellipse(672, 792, 84, 66, DOG)

    # ears: big floppy, darker
    c.ellipse(348, 392, 78, 150, DOG_EAR)
    c.ellipse(676, 392, 78, 150, DOG_EAR)
    c.ellipse(360, 404, 52, 118, DOG_DARK)
    c.ellipse(664, 404, 52, 118, DOG_DARK)
    # head
    c.ellipse(512, 408, 188, 176, DOG_DARK)
    c.ellipse(512, 400, 176, 166, DOG)
    # forehead tuft, suspiciously innocent
    c.blob(512, 248, 40, color=DOG, shade=DOG_DARK)
    # muzzle
    c.ellipse(512, 506, 104, 76, CREAM)
    c.ellipse(512, 468, 44, 30, INK)                  # nose
    c.ellipse(496, 458, 14, 9, (90, 84, 80))          # nose shine

    # --- the disguise: oversized sunglasses + fake moustache ----------------
    # moustache first: a drooping handlebar with a centre notch, so the
    # nose stays visible above it and the disguise reads instantly
    for side in (-1, 1):
        pts = [(512, 502),
               (512 + side * 58, 488), (512 + side * 128, 490),
               (512 + side * 182, 516), (512 + side * 196, 556),
               (512 + side * 158, 552), (512 + side * 128, 530),
               (512 + side * 66, 538), (512 + side * 24, 532),
               (512, 524)]
        c.polygon(pts, INK)
    # sunglasses: huge round lenses, bridge, arms to the ears
    c.thick_line(330, 364, 404, 376, 20, INK)
    c.thick_line(694, 364, 620, 376, 20, INK)
    for cx in (430, 594):
        c.circle(cx, 388, 86, INK)
        c.circle(cx, 388, 72, (44, 48, 58))
        c.thick_line(cx - 38, 432, cx + 22, 348, 20, (140, 160, 176))  # glint
        c.circle(cx + 34, 344, 10, WHITE)
    c.thick_line(502, 376, 522, 376, 22, INK)         # bridge
    # raised innocent eyebrows peeking above the frames
    c.polyline([(376, 296), (428, 278), (482, 294)], 14, DOG_EAR)
    c.polyline([(542, 294), (596, 278), (648, 296)], 14, DOG_EAR)
    # one bead of sweat: the disguise is not working
    c.polygon([(700, 268), (724, 316), (676, 316)], (150, 206, 232))
    c.circle(700, 314, 24, (150, 206, 232))
    c.circle(692, 306, 7, WHITE)

    # --- stuffing everywhere --------------------------------------------------
    # drifts on the floor
    for x, y, r in ((150, 918, 84), (330, 952, 96), (512, 922, 78),
                    (694, 952, 96), (874, 918, 84), (238, 878, 56),
                    (786, 878, 56)):
        c.blob(x, y, r)
    # puffs still floating in the air
    for x, y, r in ((120, 330, 40), (904, 318, 44), (196, 196, 34),
                    (842, 178, 36), (512, 118, 34), (330, 120, 28),
                    (700, 108, 28)):
        c.blob(x, y, r)
    # a fallen cushion on the floor, leaking
    c.polygon([(96, 856), (268, 828), (312, 892), (140, 924)], SOFA_DARK)
    c.polygon([(112, 856), (258, 834), (292, 886), (148, 910)], SOFA)
    c.blob(216, 884, 44)
    # stray feathers of fluff on the dog himself
    c.blob(392, 640, 34)
    c.blob(648, 618, 30)
    c.blob(512, 856, 36)

    return c


def write_png(canvas, path):
    raw = b"".join(b"\x00" + bytes(canvas.px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        sys.argv[1] if len(sys.argv) > 1 else "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(draw(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
