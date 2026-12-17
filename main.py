"""Deny Everything: Golden Retriever Sofa -- v5 "Indoor Snow Alibi".

Editorial cartoon, pure stdlib. A huge golden retriever sits proudly in the
burst centre cushion of an indigo sofa, white stuffing everywhere, wearing a
teal scarf and holding a big coral umbrella over its head while fluff falls
around it like snow. One paw grips the umbrella, the other points up at the
falling fluff; eyes side-glance upward, brows raised, smug little smile:
"It started snowing indoors. I came prepared. I did nothing."

Internal concept competition (16 genuinely different gag mechanisms, scored
thumbnail-readability / denial-clarity / novelty-vs-v1-v4, each /5).
History excluded: v1 fluff crown on wreckage throne, v2 blaming a grey cat,
v3 shrug + offset fluff halo + fluff moustache, v4 hasty tape repair.
Neighbours avoided: whistling side-eye + popped springs + paw trail,
raised-paw evidence markers, "No Comment".

 #  concept                                   thumb denial novel total
 1  Indoor-snow umbrella + scarf alibi          5      5      5    15  WINNER
 2  Bubble-bath shower cap + rubber duck        4      4      5    13  runner-up
 3  Sweeping fluff under a giant rug lump       4      5      4    13
 4  Action-hero sunglasses, explosion walkaway  5      3      4    12
 5  Popcorn-bucket sofa                         4      3      5    12
 6  Lifeguard ring in a fluff sea-foam          4      3      5    12
 7  Vacuum-cleaner cleanup crew                 3      4      4    11
 8  Meditation lotus on a fluff cloud           4      3      4    11
 9  Newspaper with eye holes                    4      4      3    11
10  Surfing a cushion fragment on fluff wave    4      2      5    11
11  Pointing at an invisible culprit            3      5      3    11
12  Detective magnifier investigating itself    3      4      3    10
13  Snow-angel made in the fluff                3      3      4    10
14  Fire-extinguisher foam confusion            3      3      4    10
15  Sheep-wool fluff disguise                   4      4      2    10
16  Santa fluff beard + hat                     4      3      2     9

Why #1 wins: the coral umbrella canopy is one giant bold silhouette that
reads at thumbnail size before anything else; scarf + umbrella + pointing
paw + upward side-eye tell the denial story in one frame ("snow, not me");
the mechanism is new (weather alibi, not repair/blame/shrug/worn fluff);
the dog stays huge and central with a fully visible expressive face.
Runner-up #2 loses because the sofa starts reading as a bathtub, weakening
"exploded sofa cushion"; #3 loses because the dog leaves the cushion centre
and a broom is a thin, weak thumbnail shape.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_draw as sd

W = H = 2048

INK = (64, 40, 30)
WALL_TOP = (254, 238, 208)
WALL_BOT = (247, 204, 156)
FLOOR_TOP = (154, 98, 62)
FLOOR_BOT = (104, 62, 38)
RUG = (36, 122, 124)
RUG_DARK = (26, 96, 100)
CREAM = (255, 243, 220)
SOFA_LT = (82, 108, 190)
SOFA = (54, 76, 156)
SOFA_DK = (38, 54, 114)
SOFA_IN = (30, 42, 92)
GOLD_LT = (248, 196, 110)
GOLD = (238, 168, 80)
GOLD_DK = (206, 126, 50)
EAR = (192, 112, 44)
EAR_IN = (226, 154, 88)
NOSE = (72, 44, 36)
FLUFF = (255, 253, 247)
FLUFF_SH = (233, 224, 206)
FLUFF_DK = (210, 198, 178)
CORAL = (234, 76, 58)
CORAL_DK = (204, 52, 44)
CORAL_LT = (248, 116, 86)
TEAL = (30, 152, 146)
TEAL_DK = (22, 118, 114)
WOOD = (110, 70, 44)


def blob(cv, cx, cy, r, base=FLUFF, shade_c=FLUFF_SH):
    """One puffy fluff blob: shaded underside + overlapping white lobes."""
    cv.ellipse(cx, cy + int(r * 0.34), int(r * 1.02), int(r * 0.72), shade_c)
    cv.ellipse(cx - int(r * 0.52), cy + int(r * 0.08), int(r * 0.62),
               int(r * 0.55), base)
    cv.ellipse(cx + int(r * 0.52), cy + int(r * 0.08), int(r * 0.62),
               int(r * 0.55), base)
    cv.ellipse(cx, cy - int(r * 0.30), int(r * 0.72), int(r * 0.62), base)
    cv.ellipse(cx - int(r * 0.18), cy - int(r * 0.42), int(r * 0.34),
               int(r * 0.26), (255, 255, 255))


def fluff_pile(cv, cx, cy, w, h, n, seed):
    rng = sd.LCG(seed)
    for _ in range(n):
        x = cx + rng.randint(-w // 2, w // 2)
        t = abs(x - cx) / max(1.0, w / 2.0)
        y = cy + rng.randint(-int(h * (1.0 - t) * 0.5), int(h * 0.4))
        blob(cv, x, y, rng.randint(34, 78))


def dashed(cv, x0, y0, x1, y1, color, width=7, dash=26, gap=20):
    L = math.hypot(x1 - x0, y1 - y0)
    if L == 0:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    d = 0.0
    while d < L:
        e = min(L, d + dash)
        cv.thick_line(x0 + ux * d, y0 + uy * d, x0 + ux * e, y0 + uy * e,
                      color, width)
        d = e + gap


def rot(px, py, cx, cy, deg):
    th = math.radians(deg)
    dx, dy = px - cx, py - cy
    return (cx + dx * math.cos(th) - dy * math.sin(th),
            cy + dx * math.sin(th) + dy * math.cos(th))


def draw_room(cv):
    sd.vgrad(cv, 0, 0, W, 1490, [(0.0, WALL_TOP), (1.0, WALL_BOT)])
    # subtle wall panelling
    for x in range(170, W, 340):
        cv.rect(x, 60, x + 6, 1420, sd.mix(WALL_BOT, INK, 0.10))
    cv.rect(0, 1420, W, 1490, sd.mix(WALL_BOT, INK, 0.16))  # baseboard
    sd.vgrad(cv, 0, 1490, W, H, [(0.0, FLOOR_TOP), (1.0, FLOOR_BOT)])
    for i, y in enumerate(range(1560, H, 118)):
        cv.rect(0, y, W, y + 7, sd.mix(FLOOR_BOT, INK, 0.35))
        for x in range((i % 3) * 420 + 200, W, 840):
            cv.rect(x, y - 112, x + 7, y, sd.mix(FLOOR_BOT, INK, 0.25))
    # tilted picture frame, knocked crooked by the "snowstorm"
    cx, cy, ang = 1735, 760, 9
    corners = [(cx - 175, cy - 225), (cx + 175, cy - 225),
               (cx + 175, cy + 225), (cx - 175, cy + 225)]
    cv.polygon([rot(x, y, cx, cy, ang) for x, y in corners], WOOD)
    inner = [(cx - 140, cy - 190), (cx + 140, cy - 190),
             (cx + 140, cy + 190), (cx - 140, cy + 190)]
    cv.polygon([rot(x, y, cx, cy, ang) for x, y in inner], (196, 226, 240))
    sun = rot(cx - 70, cy - 105, cx, cy, ang)
    cv.ellipse(int(sun[0]), int(sun[1]), 42, 42, (250, 205, 80))
    hill = [rot(x, y, cx, cy, ang) for x, y in
            [(cx - 140, cy + 190), (cx - 140, cy + 40), (cx - 10, cy - 30),
             (cx + 90, cy + 60), (cx + 140, cy + 20), (cx + 140, cy + 190)]]
    cv.polygon(hill, (110, 176, 110))
    # rug
    cv.ellipse(1024, 1865, 850, 205, RUG_DARK)
    cv.ellipse(1024, 1855, 800, 185, RUG)
    cv.ellipse(1024, 1855, 660, 145, sd.mix(RUG, CREAM, 0.16))
    cv.ellipse(1024, 1855, 520, 108, RUG)


def draw_sofa(cv):
    # legs + floor shadow
    sd.soft_shadow(cv, 1024, 1760, 860, 120, 0, 30, (60, 34, 20), 0.38,
                   lambda y: sd.vgrad_color(
                       [(0.0, FLOOR_TOP), (1.0, FLOOR_BOT)], y, 1490, H))
    for x in (430, 1618):
        cv.polygon([(x - 46, 1640), (x + 46, 1640), (x + 32, 1775),
                    (x - 32, 1775)], WOOD)
    # backrest
    cv.rounded_rect(215, 745, 1833, 1400, 150, SOFA, outline=INK, ow=12)
    cv.rounded_rect(215, 745, 1833, 1010, 150, SOFA_LT)
    cv.rect(215, 960, 1833, 1010, SOFA_LT)
    # intact side cushions with piping, stitching, buttons
    for x0, x1 in ((300, 712), (1336, 1748)):
        cv.rounded_rect(x0, 830, x1, 1300, 80, sd.mix(SOFA, SOFA_LT, 0.45),
                        outline=SOFA_DK, ow=9)
        dashed(cv, x0 + 42, 878, x1 - 42, 878, CREAM, 6, 24, 18)
        dashed(cv, x0 + 42, 1252, x1 - 42, 1252, CREAM, 6, 24, 18)
        dashed(cv, x0 + 42, 878, x0 + 42, 1252, CREAM, 6, 24, 18)
        dashed(cv, x1 - 42, 878, x1 - 42, 1252, CREAM, 6, 24, 18)
        cxm = (x0 + x1) // 2
        cv.ellipse(cxm, 1065, 30, 30, SOFA_DK, outline=INK, ow=6)
        cv.ellipse(cxm - 8, 1056, 10, 10, SOFA_LT)
    # exploded centre cushion: dark cavity, jagged tear, stuffing burst
    cv.ellipse(1024, 1105, 545, 385, SOFA_IN)
    rng = sd.LCG(4242)
    pts = []
    for i in range(44):
        a = 2.0 * math.pi * i / 44
        jag = 1.0 + (0.16 if i % 2 else -0.10) + rng.uniform(-0.05, 0.05)
        pts.append((1024 + 520 * jag * math.cos(a),
                    1085 + 365 * jag * math.sin(a)))
    cv.polygon(pts, FLUFF_SH)
    # torn fabric flaps pointing outward
    for i in range(0, 44, 3):
        a = 2.0 * math.pi * i / 44
        bx, by = 1024 + 500 * math.cos(a), 1085 + 350 * math.sin(a)
        tx, ty = 1024 + 640 * math.cos(a), 1085 + 470 * math.sin(a)
        px, py = -math.sin(a) * 62, math.cos(a) * 62
        cv.polygon([(bx + px, by + py), (bx - px, by - py), (tx, ty)],
                   SOFA_DK if i % 6 else SOFA)
        cv.thick_line(bx + px, by + py, tx, ty, INK, 7)
        cv.thick_line(bx - px, by - py, tx, ty, INK, 7)
    fluff_pile(cv, 1024, 1085, 900, 560, 46, 777)
    # loose stuffing strands spilling from the tear
    rng = sd.LCG(99)
    for _ in range(26):
        a = rng.uniform(0, 2 * math.pi)
        x0, y0 = 1024 + 430 * math.cos(a), 1085 + 300 * math.sin(a)
        x1, y1 = 1024 + 600 * math.cos(a), 1085 + 430 * math.sin(a)
        cv.thick_line(x0, y0, x1, y1, FLUFF, 13)
        blob(cv, int(x1), int(y1), rng.randint(26, 46))
    # seat surface + front base
    cv.ellipse(1024, 1435, 700, 130, sd.mix(SOFA, SOFA_LT, 0.3))
    cv.rounded_rect(355, 1465, 1693, 1685, 70, SOFA_DK, outline=INK, ow=12)
    dashed(cv, 420, 1525, 1628, 1525, CREAM, 6, 26, 20)
    dashed(cv, 420, 1625, 1628, 1625, sd.mix(CREAM, SOFA_DK, 0.4), 6, 26, 20)
    # arms
    for x0, x1 in ((165, 475), (1573, 1883)):
        cv.rounded_rect(x0, 1030, x1, 1605, 110, SOFA, outline=INK, ow=12)
        cv.ellipse((x0 + x1) // 2, 1052, (x1 - x0) // 2 - 6, 92, SOFA_LT,
                   outline=INK, ow=10)
        cv.ellipse((x0 + x1) // 2, 1345, 92, 150, sd.mix(SOFA, SOFA_DK, 0.35),
                   outline=SOFA_DK, ow=8)
        dashed(cv, x0 + 48, 1180, x0 + 48, 1540, CREAM, 6, 24, 18)
        dashed(cv, x1 - 48, 1180, x1 - 48, 1540, CREAM, 6, 24, 18)
    # stuffing spilling from a split arm seam (left)
    for i in range(7):
        blob(cv, 300 + i * 26, 1165 + (i % 3) * 30, 40 - i * 2)


def draw_umbrella(cv):
    cx, cy, rx, ry, ang = 905, 565, 815, 475, 10
    # shaft first (dog's paw will grip over it)
    apex = rot(cx, cy - ry, cx, cy, ang)
    grip = (1362, 908)
    cv.thick_line(apex[0], apex[1], grip[0] + 55, grip[1] + 105, WOOD, 30)
    cv.thick_line(apex[0], apex[1], grip[0] + 55, grip[1] + 105, INK, 10)
    # hook handle below the grip
    sd.bezier(cv, (grip[0] + 55, grip[1] + 105), (grip[0] + 95, grip[1] + 190),
              (grip[0] + 5, grip[1] + 225), (grip[0] - 45, grip[1] + 150),
              WOOD, 28)
    # canopy polygon: arc over the top, scalloped lower edge back
    arc_pts = []
    for i in range(49):
        a = math.pi * i / 48.0
        arc_pts.append(rot(cx + rx * math.cos(a), cy - ry * math.sin(a),
                           cx, cy, ang))
    ribs = []
    for k in range(9):
        x = cx - rx + k * (2 * rx / 8.0)
        ribs.append(rot(x, cy, cx, cy, ang))
    lower = []
    for k in range(8, 0, -1):
        x1 = cx - rx + k * (2 * rx / 8.0)
        x0 = cx - rx + (k - 1) * (2 * rx / 8.0)
        for j in range(7):
            t = j / 7.0
            x = x1 + (x0 - x1) * t
            y = cy - 58 * math.sin(math.pi * t)
            lower.append(rot(x, y, cx, cy, ang))
    cv.polygon(arc_pts + lower, CORAL)
    # alternating segment shading (fan slices from the apex)
    for k in range(8):
        seg = [apex]
        for i in range(13):
            a = math.pi * (k + i / 12.0) / 8.0
            seg.append(rot(cx + rx * math.cos(a), cy - ry * math.sin(a),
                           cx, cy, ang))
        seg.append(ribs[8 - k])
        cv.polygon(seg, CORAL_DK if k % 2 else CORAL_LT)
    # rib lines + bold outline
    for r in ribs:
        cv.thick_line(apex[0], apex[1], r[0], r[1], sd.mix(CORAL_DK, INK, 0.35), 9)
    for i in range(len(arc_pts) - 1):
        cv.thick_line(arc_pts[i][0], arc_pts[i][1], arc_pts[i + 1][0],
                      arc_pts[i + 1][1], INK, 13)
    # cream scallop trim along the lower edge
    for k in range(8):
        x = cx - rx + (k + 0.5) * (2 * rx / 8.0)
        p = rot(x, cy - 52, cx, cy, ang)
        cv.ellipse(int(p[0]), int(p[1]), 52, 40, CREAM, outline=INK, ow=7)
    for r in ribs:
        cv.ellipse(int(r[0]), int(r[1]), 17, 17, INK)
    # finial
    tip = rot(cx, cy - ry - 78, cx, cy, ang)
    cv.thick_line(apex[0], apex[1], tip[0], tip[1], WOOD, 22)
    cv.ellipse(int(tip[0]), int(tip[1]), 30, 30, CORAL_DK, outline=INK, ow=7)
    # "snow" accumulating on top of the canopy
    rng = sd.LCG(31337)
    for i in range(15):
        a = math.pi * (0.14 + 0.72 * i / 14.0)
        p = rot(cx + rx * 0.97 * math.cos(a), cy - ry * 0.97 * math.sin(a) - 16,
                cx, cy, ang)
        blob(cv, int(p[0]), int(p[1]), rng.randint(38, 66))
    return grip


def draw_dog(cv, grip):
    # tail curling out on the seat, cream tip
    sd.bezier(cv, (1330, 1470), (1560, 1500), (1620, 1330), (1500, 1265),
              GOLD_DK, 105)
    sd.bezier(cv, (1330, 1470), (1560, 1500), (1620, 1330), (1500, 1265),
              GOLD, 78)
    blob(cv, 1492, 1258, 52, base=CREAM, shade_c=sd.mix(CREAM, GOLD_DK, 0.35))
    # body + chest
    cv.grad_ellipse(1024, 1215, 395, 420, GOLD_LT, GOLD_DK, outline=INK, ow=13)
    cv.grad_ellipse(1024, 1290, 245, 320, CREAM, sd.mix(CREAM, GOLD, 0.45))
    sd.fur_tufts(cv, 1024, 1215, 385, 410, [GOLD_DK, GOLD], 80, 42,
                 seed=5150, width=9, inward=True)
    # hind legs + big proud paws planted on the seat
    for sgn in (-1, 1):
        cv.rotated_ellipse(1024 + sgn * 330, 1470, 150, 105, sgn * 24, GOLD,
                           outline=INK, ow=11)
        cv.ellipse(1024 + sgn * 345, 1568, 128, 72, GOLD_LT, outline=INK, ow=11)
        for t in (-58, 0, 58):
            cv.thick_line(1024 + sgn * 345 + t, 1518,
                          1024 + sgn * 345 + t, 1578, GOLD_DK, 10)
    # left arm raised, paw pointing up at the falling "snow"
    cv.thick_line(745, 1175, 600, 1015, INK, 128)
    cv.thick_line(600, 1015, 548, 858, INK, 118)
    cv.thick_line(745, 1175, 600, 1015, GOLD, 104)
    cv.thick_line(600, 1015, 548, 858, GOLD, 94)
    cv.thick_line(540, 800, 522, 688, INK, 58)      # pointing digit
    cv.thick_line(540, 800, 522, 688, GOLD_LT, 40)
    cv.rotated_ellipse(548, 838, 78, 92, -14, GOLD_LT, outline=INK, ow=11)
    cv.ellipse(548, 862, 38, 30, sd.mix(GOLD_DK, (200, 110, 100), 0.45))
    for dx, dy in ((-48, -38), (2, -52), (48, -34)):
        cv.ellipse(548 + dx, 838 + dy, 17, 21,
                   sd.mix(GOLD_DK, (200, 110, 100), 0.45))
    # right arm up to grip the umbrella shaft
    cv.thick_line(1305, 1175, 1425, 1052, INK, 128)
    cv.thick_line(1425, 1052, grip[0] + 18, grip[1] + 42, INK, 118)
    cv.thick_line(1305, 1175, 1425, 1052, GOLD, 104)
    cv.thick_line(1425, 1052, grip[0] + 18, grip[1] + 42, GOLD, 94)
    cv.rotated_ellipse(grip[0] + 22, grip[1] + 30, 84, 76, 32, GOLD_LT,
                       outline=INK, ow=11)
    for i in range(3):  # fingers wrapped round the shaft
        cv.arc(grip[0] + 6, grip[1] + 6 + i * 34, 56, 40, -55, 130, GOLD_DK, 15)
    # ears behind the head
    for sgn in (-1, 1):
        cv.rotated_ellipse(1024 + sgn * 322, 782, 118, 252, sgn * 17, EAR,
                           outline=INK, ow=12)
        cv.rotated_ellipse(1024 + sgn * 330, 800, 66, 178, sgn * 17, EAR_IN)
    # head
    cv.grad_ellipse(1024, 738, 338, 308, GOLD_LT, GOLD, outline=INK, ow=13)
    sd.fur_tufts(cv, 1024, 738, 330, 300, [GOLD, GOLD_DK], 64, 36,
                 seed=6160, width=8, inward=True)
    for dx in (-70, 0, 70):  # forehead tuft
        cv.ellipse(1024 + dx, 452, 52, 66, GOLD_LT)
    # muzzle, nose, smug smile
    cv.ellipse(1024, 878, 198, 138, CREAM, outline=sd.mix(GOLD_DK, INK, 0.4), ow=8)
    for sgn in (-1, 1):  # cheek blush
        cv.ellipse(1024 + sgn * 238, 862, 66, 42, sd.mix(GOLD, (240, 130, 100), 0.5))
    cv.ellipse(1024, 826, 76, 52, NOSE, outline=INK, ow=8)
    cv.ellipse(998, 808, 26, 15, (255, 240, 230))
    cv.thick_line(1024, 874, 1024, 916, INK, 11)
    sd.bezier(cv, (1024, 916), (1078, 952), (1148, 946), (1172, 896), INK, 14)
    sd.bezier(cv, (1024, 916), (982, 940), (942, 934), (928, 902), INK, 14)
    rng = sd.LCG(2024)
    for sgn in (-1, 1):  # whisker dots
        for _ in range(7):
            cv.ellipse(1024 + sgn * rng.randint(70, 150),
                       862 + rng.randint(-26, 40), 6, 6, GOLD_DK)
    # eyes: big side-glance up-left at the falling fluff, raised brows
    for sgn in (-1, 1):
        ex = 1024 + sgn * 128
        cv.ellipse(ex, 700, 64, 76, (255, 255, 255), outline=INK, ow=10)
        cv.ellipse(ex - 26, 668, 31, 36, INK)          # pupil up-left
        cv.ellipse(ex - 37, 654, 11, 13, (255, 255, 255))
        cv.arc(ex, 700, 70, 82, 195, 345, INK, 13)      # upper lid line
    sd.bezier(cv, (812, 592), (872, 548), (952, 544), (992, 578), INK, 20)
    sd.bezier(cv, (1062, 578), (1108, 540), (1188, 542), (1236, 584), INK, 20)
    # one fluff blob landed on the head -- "snow", obviously
    blob(cv, 866, 478, 58)
    blob(cv, 1188, 500, 34)
    # scarf: band + striped tail + fringe (came prepared for the weather)
    cv.rounded_rect(748, 992, 1300, 1128, 62, TEAL, outline=INK, ow=12)
    for i, x in enumerate(range(812, 1260, 92)):
        cv.rect(x, 1006, x + 40, 1114, CREAM if i % 2 else CORAL)
    cv.rounded_rect(748, 992, 1300, 1042, 40, TEAL_DK)
    cv.polygon([(806, 1100), (962, 1100), (938, 1448), (782, 1448)], TEAL)
    cv.polygon([(806, 1100), (962, 1100), (938, 1448), (782, 1448)], TEAL)
    for i, y in enumerate(range(1170, 1400, 76)):
        cv.rect(792 + i * 2, y, 952 - i * 2, y + 34, CREAM if i % 2 else CORAL)
    for x in range(796, 936, 28):
        cv.thick_line(x, 1448, x - 6, 1512, TEAL_DK, 13)
    cv.thick_line(806, 1100, 782, 1448, INK, 10)
    cv.thick_line(962, 1100, 938, 1448, INK, 10)


def draw_fluff_weather(cv):
    rng = sd.LCG(8675309)
    # falling fluff, back layer (small, everywhere but the face)
    placed = 0
    while placed < 85:
        x, y = rng.randint(60, W - 60), rng.randint(70, 1560)
        if 640 < x < 1410 and 400 < y < 1080:
            continue
        blob(cv, x, y, rng.randint(17, 44))
        placed += 1
    # foreground piles: seat, arms, floor, rug
    fluff_pile(cv, 520, 1470, 430, 150, 16, 111)
    fluff_pile(cv, 1560, 1470, 430, 150, 16, 222)
    fluff_pile(cv, 320, 1015, 300, 110, 10, 333)
    fluff_pile(cv, 1728, 1015, 300, 110, 10, 444)
    fluff_pile(cv, 300, 1785, 520, 170, 18, 555)
    fluff_pile(cv, 1760, 1785, 520, 170, 18, 666)
    fluff_pile(cv, 1024, 1905, 900, 150, 16, 888)
    # a few big foreground flakes drifting past the camera
    for x, y, r in ((215, 640, 74), (1865, 420, 82), (300, 1330, 66),
                    (1810, 1280, 70), (130, 300, 56), (1930, 900, 60)):
        blob(cv, x, y, r)
    # gentle drift lines
    for x, y in ((420, 420), (1620, 300), (250, 980), (1800, 1080),
                 (560, 240), (1500, 640)):
        sd.bezier(cv, (x, y), (x + 55, y + 26), (x + 110, y + 26),
                  (x + 165, y), FLUFF_DK, 9)


def refine(cv):
    """Revision pass after reading the first render.

    Fixes what the eye caught: the umbrella shaft was hidden behind the
    head so the grip paw held nothing; the round eyes read surprised, not
    smug; the cushion tear hid behind the body so the sofa looked intact;
    the pointing digit was lost against the ear.
    """
    # torn fabric flaps + stuffing spilling beside the body (tear must read)
    for pts in ([(655, 965), (505, 1135), (670, 1310)],
                [(1415, 1160), (1575, 1325), (1395, 1445)]):
        cv.polygon(pts, SOFA_DK)
        cv.thick_line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], INK, 10)
        cv.thick_line(pts[1][0], pts[1][1], pts[2][0], pts[2][1], INK, 10)
        dashed(cv, pts[0][0], pts[0][1], pts[2][0], pts[2][1], CREAM, 7, 26, 18)
    for x, y, r in ((620, 1050, 62), (585, 1190, 70), (650, 1285, 54),
                    (1450, 1265, 60), (1425, 1375, 52)):
        blob(cv, x, y, r)
    # zigzag torn seams across both side cushions, stuffing leaking out
    for x0 in (345, 1385):
        pts = [(x0 + i * 52, 1010 + (38 if i % 2 else -38)) for i in range(7)]
        for i in range(len(pts) - 1):
            cv.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                          INK, 11)
        for x, y in pts[1:-1:2]:
            blob(cv, x, y + 26, 40)
    # pointing digit extended clear of the ear, up at the falling fluff
    cv.thick_line(522, 782, 448, 600, INK, 62)
    cv.thick_line(522, 782, 448, 600, GOLD_LT, 42)
    cv.ellipse(448, 596, 30, 30, GOLD_LT, outline=INK, ow=8)
    # umbrella shaft redrawn in front, from under the canopy to the paw,
    # with the hook handle and a fresh grip paw wrapped round it
    grip = (1452, 982)
    cv.thick_line(1425, 1052, grip[0], grip[1], INK, 124)
    cv.thick_line(1425, 1052, grip[0], grip[1], GOLD, 100)
    cv.thick_line(1246, 590, grip[0] + 42, grip[1] + 96, INK, 46)
    cv.thick_line(1246, 590, grip[0] + 42, grip[1] + 96, WOOD, 31)
    sd.bezier(cv, (grip[0] + 42, grip[1] + 96), (grip[0] + 92, grip[1] + 196),
              (grip[0] - 2, grip[1] + 238), (grip[0] - 58, grip[1] + 158),
              INK, 40)
    sd.bezier(cv, (grip[0] + 42, grip[1] + 96), (grip[0] + 92, grip[1] + 196),
              (grip[0] - 2, grip[1] + 238), (grip[0] - 58, grip[1] + 158),
              WOOD, 27)
    cv.rotated_ellipse(grip[0] + 14, grip[1] + 26, 86, 78, 32, GOLD_LT,
                       outline=INK, ow=11)
    for i in range(3):
        cv.arc(grip[0] - 2, grip[1] + 2 + i * 36, 58, 42, -55, 130, GOLD_DK, 16)
    # smug face: half-lidded side-eye, one brow up one flat, asymmetric smirk
    for sgn in (-1, 1):
        ex = 1024 + sgn * 128
        cv.ellipse(ex, 646, 70, 48, GOLD_LT)                 # heavy lid
        cv.ellipse(ex - 30, 686, 29, 33, INK)               # pupil, far left
        cv.ellipse(ex - 41, 672, 11, 13, (255, 255, 255))
        sd.bezier(cv, (ex - 66, 664), (ex - 20, 640), (ex + 34, 640),
                  (ex + 66, 660), INK, 15)                   # lid line
    cv.ellipse(1152, 562, 100, 36, GOLD_LT)                  # erase right brow
    sd.bezier(cv, (1066, 596), (1120, 574), (1196, 576), (1238, 600), INK, 19)
    cv.ellipse(1024, 934, 158, 52, CREAM)                    # erase old mouth
    cv.thick_line(1024, 888, 1024, 922, INK, 11)
    sd.bezier(cv, (1024, 922), (1092, 962), (1162, 950), (1186, 892), INK, 15)
    sd.bezier(cv, (1024, 922), (986, 942), (950, 938), (940, 914), INK, 15)
    cv.arc(1186, 918, 30, 34, -70, 60, GOLD_DK, 10)          # smirk crease
    blob(cv, 866, 478, 58)                                   # head fluff back


def main():
    cv = sd.Canvas(W, H, WALL_TOP)
    draw_room(cv)
    draw_sofa(cv)
    grip = draw_umbrella(cv)
    draw_dog(cv, grip)
    refine(cv)
    draw_fluff_weather(cv)
    # fallen cushion on the floor, torn, stuffing spilling (front left)
    cv.rotated_ellipse(330, 1690, 215, 105, -14, sd.mix(SOFA, SOFA_LT, 0.4),
                       outline=INK, ow=11)
    cv.rotated_ellipse(330, 1682, 150, 66, -14, SOFA_LT)
    dashed(cv, 185, 1652, 475, 1580, CREAM, 6, 24, 18)
    blob(cv, 452, 1662, 56)
    blob(cv, 520, 1708, 44)
    # watercolour grain over everything (one subtle warm layer only --
    # a second sofa-coloured layer speckled blue dots over the dog)
    sd.speckle(cv, 0, 0, W, H, 11000,
               [(222, 196, 164), (200, 176, 148), (240, 220, 190)],
               seed=777, rmin=1, rmax=3)
    sd.save(cv, sd.output_path("entry.png"), 1024, 1024)


if __name__ == "__main__":
    main()
