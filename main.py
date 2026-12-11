#!/usr/bin/env python3
"""The Fridge at 3 A.M. — a pure-stdlib PNG illustration.

A slice of birthday cake has made a break for it: frosting footprints
trail from the layered cut face it left behind, it tiptoes past the
pointing milk toward the open door, and the rest of the cake reaches
after it with a fork while the whole fridge stares.

No external assets, no network, no third-party packages: a small span
rasteriser draws at 2x and box-downsamples for anti-aliasing, then a
zlib/struct PNG encoder writes /output/entry.png (MAKEFUN_OUTPUT
overrides the path for local testing).
"""
import math
import os
import struct
import zlib

W = H = 1024
S = 2  # supersampling factor
IW, IH = W * S, H * S

# Palette
INK = (38, 32, 54)
NIGHT = (13, 16, 42)
NIGHT2 = (27, 32, 72)
WALL = (20, 24, 58)
FRIDGE_OUT = (168, 188, 205)
FRIDGE_EDGE = (96, 118, 140)
INSIDE = (196, 232, 238)
INSIDE_D = (150, 205, 220)
SHELF = (235, 248, 250)
SHELF_EDGE = (120, 170, 188)
GLOW = (255, 244, 190)
CAKE = (255, 138, 171)
CAKE_D = (232, 84, 128)
CREAM = (255, 240, 224)
CHERRY = (205, 24, 58)
CHOC = (94, 52, 36)
MILK = (250, 250, 246)
MILK_BLUE = (52, 116, 196)
PICKLE = (74, 160, 74)
PICKLE_D = (42, 110, 52)
CARROT = (245, 124, 32)
LEAF = (62, 170, 84)
CHEESE = (250, 196, 52)
TOMATO = (226, 52, 48)
WHITE = (255, 255, 255)
BLACK = (24, 20, 34)

rows = [bytearray(IW * 3) for _ in range(IH)]


def _span(y, x0, x1, col, alpha=255):
    if y < 0 or y >= IH:
        return
    x0 = max(0, int(x0)); x1 = min(IW - 1, int(x1))
    if x1 < x0:
        return
    r, g, b = col
    row = rows[y]
    if alpha >= 255:
        row[x0 * 3:(x1 + 1) * 3] = bytes((r, g, b)) * (x1 - x0 + 1)
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        for x in range(x0, x1 + 1):
            i = x * 3
            row[i] = int(row[i] * ia + r * a)
            row[i + 1] = int(row[i + 1] * ia + g * a)
            row[i + 2] = int(row[i + 2] * ia + b * a)


def rect(x, y, w, h, col, alpha=255):
    for yy in range(int(y * S), int((y + h) * S)):
        _span(yy, x * S, (x + w) * S - 1, col, alpha)


def ellipse(cx, cy, rx, ry, col, alpha=255):
    y0, y1 = int((cy - ry) * S), int((cy + ry) * S)
    for yy in range(y0, y1 + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t > 1:
            continue
        dx = rx * math.sqrt(1 - t)
        _span(yy, (cx - dx) * S, (cx + dx) * S, col, alpha)


def circle(cx, cy, r, col, alpha=255):
    ellipse(cx, cy, r, r, col, alpha)


def poly(pts, col, alpha=255):
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys) * S), int(max(ys) * S)
    n = len(pts)
    for yy in range(y0, y1 + 1):
        y = yy / S
        xs = []
        for i in range(n):
            x1, y1p = pts[i]
            x2, y2p = pts[(i + 1) % n]
            if (y1p <= y < y2p) or (y2p <= y < y1p):
                xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, xs[i] * S, xs[i + 1] * S, col, alpha)


def line(x1, y1, x2, y2, w, col, alpha=255):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col, alpha)


def arc(cx, cy, rx, ry, a0, a1, w, col):
    steps = 60
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, col)
        prev = p


def rrect(x, y, w, h, r, col, alpha=255):
    rect(x + r, y, w - 2 * r, h, col, alpha)
    rect(x, y + r, w, h - 2 * r, col, alpha)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, col, alpha)


def eyes(cx, cy, dx, r, look_x, look_y=0, lid=0.0):
    for sgn in (-1, 1):
        ex = cx + sgn * dx
        ellipse(ex, cy, r * 0.82, r, WHITE)
        ellipse(ex, cy, r * 0.82, r, INK, 0)  # no-op keeps shape order clear
        circle(ex + look_x, cy + look_y, r * 0.42, BLACK)
        circle(ex + look_x + r * 0.14, cy + look_y - r * 0.16, r * 0.13, WHITE)
        if lid:
            ellipse(ex, cy - r * (1 - lid), r * 0.86, r * lid, INK, 90)


def brow(x, y, w, tilt, col=INK):
    line(x - w / 2, y + tilt, x + w / 2, y - tilt, 7, col)


def shadow(cx, cy, rx, ry):
    ellipse(cx, cy, rx, ry, (90, 140, 160), 110)


# ---------------------------------------------------------------- scene
def draw():
    # night kitchen wall, vertical gradient
    for y in range(H):
        t = y / H
        col = tuple(int(NIGHT[i] + (NIGHT2[i] - NIGHT[i]) * t) for i in range(3))
        rect(0, y, W, 1, col)
    rect(0, 930, W, 94, (10, 12, 32))          # floor
    # moonlit window sliver, far left
    rrect(28, 300, 92, 210, 10, (36, 48, 96))
    rrect(38, 310, 72, 190, 8, (70, 96, 160))
    circle(84, 356, 22, (240, 240, 210))
    circle(94, 348, 19, (70, 96, 160))
    line(74, 310, 74, 500, 6, (36, 48, 96))
    line(38, 405, 110, 405, 6, (36, 48, 96))

    # wall clock reading 3:00
    circle(96, 132, 62, INK)
    circle(96, 132, 54, CREAM)
    for k in range(12):
        a = math.radians(k * 30)
        r1 = 42 if k % 3 == 0 else 46
        line(96 + r1 * math.sin(a), 132 - r1 * math.cos(a),
             96 + 50 * math.sin(a), 132 - 50 * math.cos(a), 5, INK)
    line(96, 132, 96, 90, 6, INK)              # minute hand on 12…
    line(96, 132, 124, 132, 10, INK)           # …hour hand on 3 -> 3:00
    circle(96, 132, 7, CHERRY)

    # fridge body
    rrect(178, 58, 642, 912, 26, FRIDGE_EDGE)
    rrect(190, 70, 618, 888, 20, FRIDGE_OUT)
    rrect(222, 104, 554, 820, 14, INSIDE)
    # interior back shading + bulb glow
    rect(222, 104, 554, 60, INSIDE_D, 120)
    ellipse(499, 210, 260, 130, GLOW, 80)
    ellipse(499, 170, 170, 80, GLOW, 100)
    rrect(452, 104, 94, 34, 12, (255, 252, 230))
    circle(499, 138, 17, (255, 226, 120))
    for a in range(0, 360, 45):                # bulb rays
        ar = math.radians(a)
        line(499 + 30 * math.cos(ar), 138 + 30 * math.sin(ar),
             499 + 44 * math.cos(ar), 138 + 44 * math.sin(ar), 5, (255, 214, 92))

    # open door, right, in perspective
    poly([(820, 84), (962, 150), (962, 902), (820, 956)], FRIDGE_EDGE)
    poly([(820, 104), (942, 164), (942, 884), (820, 932)], (214, 232, 240))
    for sy in (330, 560, 790):                 # door shelves
        poly([(828, sy), (934, sy - 42), (934, sy - 26), (828, sy + 16)], SHELF_EDGE)
    # jars on the door
    for jx, jy, jc in ((856, 238, TOMATO), (896, 222, CHEESE),
                       (856, 468, PICKLE), (898, 452, (150, 90, 200)),
                       (862, 700, CARROT), (902, 684, MILK_BLUE)):
        rrect(jx, jy, 34, 62, 8, jc)
        rect(jx + 3, jy - 10, 28, 12, INK)
        ellipse(jx + 10, jy + 18, 5, 14, WHITE, 110)

    # shelves
    for sy in (352, 648, 924):
        rect(222, sy, 554, 14, SHELF)
        rect(222, sy + 14, 554, 6, SHELF_EDGE)

    # ---- top shelf: pickle jar + ketchup, watching from above
    shadow(330, 350, 62, 10)
    rrect(276, 216, 108, 134, 16, (190, 228, 210))
    for px in (300, 330, 358):
        rrect(px - 13, 238, 26, 104, 13, PICKLE)
        for py in (262, 292, 322):
            circle(px - 4, py, 3, PICKLE_D)
    rect(270, 200, 120, 22, CHERRY)
    eyes(330, 286, 24, 15, 6, 6)               # pickles look down at cake
    shadow(640, 350, 44, 9)
    poly([(606, 350), (614, 252), (632, 214), (648, 214), (666, 252), (674, 350)], TOMATO)
    rect(630, 196, 20, 20, CREAM)
    rrect(616, 282, 48, 44, 6, CREAM)
    circle(640, 304, 11, TOMATO)
    eyes(640, 262, 15, 11, -5, 5)
    ellipse(640, 286, 7, 9, INK)               # shocked O mouth (over label edge)
    # sleepy eggs, top right
    rrect(700, 306, 66, 44, 10, (214, 196, 170))
    for ex in (716, 733, 750):
        ellipse(ex, 306, 11, 15, (250, 244, 230))
    arc(733, 300, 10, 6, 15, 165, 4, INK)

    # ---- middle shelf: THE CAKE
    shadow(452, 646, 190, 16)
    ellipse(452, 636, 196, 24, (210, 228, 236))       # plate
    ellipse(452, 630, 196, 24, WHITE)
    # (the fork appears later, in the cake's reaching hand)
    # cake body: two layers
    rrect(282, 478, 340, 148, 18, CAKE_D)
    rect(282, 540, 340, 26, CREAM)
    rrect(282, 392, 340, 104, 18, CAKE)
    rect(282, 462, 340, 24, CREAM)
    # the missing slice: a wedge cut out of the right side, its cut face
    # showing the same pink/cream layers as the outside of the cake
    def wedge_x(y):
        if y <= 540:
            return 622 - 130 * (y - 392) / 148
        return 492 + 130 * (y - 540) / 86
    for y0, y1, col in ((392, 462, (255, 214, 226)), (462, 486, CREAM),
                        (486, 540, (255, 196, 214)), (540, 566, CREAM),
                        (566, 626, (255, 214, 226))):
        poly([(wedge_x(y0), y0), (622, y0), (622, y1), (wedge_x(y1), y1)], col)
    line(622, 392, 492, 540, 6, CAKE_D)
    line(492, 540, 622, 626, 6, CAKE_D)
    for crumb_x, crumb_y in ((560, 470), (545, 520), (575, 565), (530, 575)):
        circle(crumb_x, crumb_y, 5, CAKE)
    # frosting cap with drips
    rrect(272, 366, 360, 52, 24, CREAM)
    for dx, dl in ((300, 34), (356, 52), (420, 30), (486, 56), (548, 36), (600, 26)):
        rrect(dx, 398, 26, dl, 12, CREAM)
    for cx in (330, 420, 510, 586):            # cherries
        circle(cx, 362, 17, CHERRY)
        circle(cx - 6, 355, 5, WHITE)
        arc(cx + 4, 340, 12, 10, 200, 330, 4, PICKLE_D)
    # alarmed face: eyes locked on the escaping slice, brows raised
    eyes(424, 452, 44, 27, 13, 2)
    brow(380, 408, 44, 12)
    brow(468, 408, 44, -12)
    ellipse(424, 512, 15, 19, INK)             # shocked O mouth
    ellipse(424, 520, 8, 8, (150, 60, 80))
    # left arm thrown up in alarm
    line(288, 540, 238, 486, 15, CAKE_D)
    circle(234, 480, 15, CAKE_D)
    for fx in (-14, 0, 14):
        line(234, 472, 234 + fx, 448, 7, CAKE_D)
    # right arm reaching after the slice, fork in hand (slice drawn later
    # overlaps the arm, so the fork tines peek out above the slice)
    line(560, 576, 642, 502, 15, CAKE_D)
    circle(646, 498, 14, CAKE_D)
    line(646, 498, 672, 436, 9, (150, 158, 170))
    for fx in (-12, 0, 12):
        line(672 + fx, 436, 672 + fx, 404, 6, (150, 158, 170))

    # frosting footprints trailing from cake to the milk
    for fx, fy, fr in ((596, 642, 8), (618, 654, 7)):
        ellipse(fx, fy, fr, fr * 0.55, CAKE)
        circle(fx + fr, fy - 6, 3, CAKE)

    # ---- the milk, pointing at the escaping slice
    shadow(752, 646, 48, 11)
    poly([(712, 648), (712, 478), (752, 436), (792, 478), (792, 648)], MILK)
    poly([(712, 478), (752, 436), (792, 478)], MILK_BLUE)
    rect(712, 548, 80, 48, MILK_BLUE)
    circle(752, 572, 15, WHITE)
    poly([(741, 572), (752, 560), (763, 572), (752, 584)], MILK_BLUE)
    eyes(752, 512, 19, 16, -8, 5)             # staring down at the slice
    brow(733, 484, 30, -9)
    brow(771, 484, 30, 9)
    ellipse(752, 538, 8, 10, INK)
    line(716, 566, 684, 600, 13, MILK_BLUE)    # pointing arm, down at slice
    circle(680, 604, 12, MILK_BLUE)
    line(680, 604, 660, 622, 8, MILK_BLUE)

    # ---- the escaping slice, tiptoeing toward the open door
    shadow(678, 650, 60, 9)
    for mx, my in ((586, 516), (578, 552), (590, 588)):   # motion lines
        line(mx, my, mx + 30, my, 7, (120, 170, 188))
    # little legs mid-stride, drawn first so the body overlaps the tops
    line(664, 614, 644, 646, 12, CAKE_D)
    line(644, 646, 624, 646, 12, CAKE_D)       # back foot, toe pointed
    line(700, 614, 720, 640, 12, CAKE_D)
    line(720, 640, 742, 636, 12, CAKE_D)       # front foot reaching out
    # wedge body: point to the left, frosted crust edge on the right,
    # bold layered bands matching the cake it escaped from
    poly([(602, 562), (732, 462), (732, 622)], CAKE)
    poly([(630, 546), (732, 500), (732, 534), (656, 562)], CREAM)
    poly([(644, 580), (732, 552), (732, 622), (668, 598)], CAKE_D)
    line(732, 462, 732, 622, 22, CREAM)        # frosting crust
    for dy in (482, 526, 570, 606):
        circle(732, dy, 14, CREAM)
    line(602, 562, 732, 462, 7, CAKE_D)
    line(602, 562, 732, 622, 7, CAKE_D)
    circle(712, 454, 16, CHERRY)               # its cherry, still on top
    circle(706, 448, 5, WHITE)
    arc(718, 434, 12, 10, 200, 330, 4, PICKLE_D)
    eyes(684, 536, 0, 17, -8, -2)             # one wide eye, glancing back
    brow(684, 506, 30, 9)
    arc(680, 574, 14, 10, 200, 340, 7, INK)    # gritted little mouth
    line(676, 590, 640, 612, 11, CAKE_D)       # arm pumping as it runs
    circle(636, 614, 11, CAKE_D)
    # carrot witness, far left of middle shelf
    shadow(258, 646, 26, 8)
    poly([(238, 648), (262, 648), (250, 742 - 190)], CARROT)
    for lx, ly in ((238, 540), (250, 528), (262, 540)):
        line(250, 556, lx, ly, 8, LEAF)
    eyes(250, 596, 0, 11, 5, 0)

    # string lights the food strung up under the middle shelf
    bulb_cols = (CHERRY, CHEESE, PICKLE, MILK_BLUE, CAKE, CARROT)
    for i in range(9):
        bx = 262 + i * 60
        by = 690 + int(26 * math.sin(i * math.pi / 8))
        if i:
            px = 262 + (i - 1) * 60
            py = 690 + int(26 * math.sin((i - 1) * math.pi / 8))
            line(px, py - 14, bx, by - 14, 4, INK)
        circle(bx, by, 17, bulb_cols[i % len(bulb_cols)], 70)   # halo
        circle(bx, by, 10, bulb_cols[i % len(bulb_cols)])
        circle(bx - 3, by - 3, 3, WHITE)

    # ---- bottom shelf: cheese, tomato, sleeping lettuce
    shadow(340, 922, 92, 12)
    poly([(258, 924), (430, 924), (430, 828)], CHEESE)
    poly([(258, 924), (430, 924), (430, 884), (300, 924)], (232, 168, 36))
    for hx, hy, hr in ((382, 884, 15), (336, 902, 11), (404, 850, 9)):
        circle(hx, hy, hr, (214, 146, 28))
    eyes(372, 872, 20, 14, -4, -6)
    ellipse(372, 898, 8, 10, INK)
    shadow(560, 922, 62, 11)
    circle(560, 862, 60, TOMATO)
    ellipse(536, 838, 16, 24, WHITE, 90)
    for a in range(0, 360, 60):
        ar = math.radians(a)
        line(560, 806, 560 + 26 * math.cos(ar), 806 + 12 * math.sin(ar), 9, LEAF)
    line(560, 806, 560, 786, 8, PICKLE_D)
    eyes(560, 856, 22, 16, -7, -5)
    ellipse(560, 886, 9, 11, INK)
    # lettuce asleep, unbothered
    for lx, lr in ((676, 44), (722, 52), (768, 42)):
        circle(lx, 880, lr, LEAF)
    for lx, lr in ((700, 36), (744, 38)):
        circle(lx, 862, lr, (92, 196, 110))
    arc(722, 876, 16, 9, 15, 165, 5, INK)      # closed eye
    arc(722, 898, 12, 8, 15, 165, 5, INK)      # sleepy smile
    # little "z" trail (drawn, not text): three shrinking zigzags
    for zx, zy, zs in ((768, 806, 14), (788, 778, 11), (802, 756, 8)):
        line(zx - zs, zy - zs, zx + zs, zy - zs, 5, (170, 210, 235))
        line(zx + zs, zy - zs, zx - zs, zy + zs, 5, (170, 210, 235))
        line(zx - zs, zy + zs, zx + zs, zy + zs, 5, (170, 210, 235))

    # cold mist spilling from the fridge onto the floor
    ellipse(500, 952, 330, 34, (170, 215, 235), 70)
    ellipse(420, 936, 220, 26, (200, 235, 245), 80)
    ellipse(620, 940, 180, 22, (200, 235, 245), 60)


def encode_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        top, bot = rows[2 * y], rows[2 * y + 1]
        for x in range(W):
            i = 6 * x
            raw.append((top[i] + top[i + 3] + bot[i] + bot[i + 3] + 2) // 4)
            raw.append((top[i + 1] + top[i + 4] + bot[i + 1] + bot[i + 4] + 2) // 4)
            raw.append((top[i + 2] + top[i + 5] + bot[i + 2] + bot[i + 5] + 2) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    encode_png(os.environ.get("MAKEFUN_OUTPUT", "/output/entry.png"))


if __name__ == "__main__":
    main()
