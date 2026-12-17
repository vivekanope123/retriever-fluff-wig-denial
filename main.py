"""Deny Everything: a golden retriever in exploded cushion fluff.

Editorial cartoon, drawn with the standard library only (the grader
image has no PIL): shapes are painted as horizontal spans into an
RGB buffer, then encoded as a 1024x1024 PNG with zlib + struct.
The gag reads in one glance — burst centre cushion, springs out,
fluff everywhere, and the dog sitting dead centre wearing a wig of
the evidence, looking the other way.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
PIX = bytearray(W * H * 3)


def span(y, x0, x1, rgb):
    if 0 <= y < H:
        x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
        if x1 >= x0:
            start = (y * W + x0) * 3
            shade = bytes(int(round(c)) for c in rgb)
            PIX[start:start + (x1 - x0 + 1) * 3] = shade * (x1 - x0 + 1)


def box(x0, y0, x1, y1, rgb):
    for y in range(int(y0), int(y1) + 1):
        span(y, x0, x1, rgb)


def disc(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            half = rx * math.sqrt(1 - t * t)
            span(y, cx - half, cx + half, rgb)


def rbox(x0, y0, x1, y1, rad, rgb):
    box(x0 + rad, y0, x1 - rad, y1, rgb)
    box(x0, y0 + rad, x1, y1 - rad, rgb)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        disc(cx, cy, rad, rad, rgb)


def tri(p, q, r, rgb):
    pts = sorted((p, q, r), key=lambda v: v[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    for y in range(int(ay), int(cy) + 1):
        def edge(xa, ya, xb, yb):
            return xa if yb == ya else xa + (xb - xa) * (y - ya) / (yb - ya)
        xs = [edge(ax, ay, cx, cy)]
        xs.append(edge(ax, ay, bx, by) if y <= by else edge(bx, by, cx, cy))
        span(y, min(xs), max(xs), rgb)


def stroke(p, q, width, rgb):
    steps = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) / 4))
    for i in range(steps + 1):
        t = i / steps
        disc(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
             width, width, rgb)


def arc(cx, cy, rx, ry, a0, a1, width, rgb):
    steps = 40
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            stroke(prev, pt, width, rgb)
        prev = pt


FLUFF = (255, 253, 248)
FLUFF_SH = (216, 228, 238)


def fluff(cx, cy, spread, count, seed, rmax=30):
    rng = random.Random(seed)
    blobs = [(cx + rng.uniform(-spread, spread),
              cy + rng.uniform(-spread * 0.45, spread * 0.45),
              rng.uniform(rmax * 0.45, rmax)) for _ in range(count)]
    for x, y, r in blobs:
        disc(x, y + r * 0.28, r, r * 0.78, FLUFF_SH)
    for x, y, r in blobs:
        disc(x, y, r, r * 0.8, FLUFF)


def room():
    for y in range(H):
        if y < 700:
            t = y / 700
            span(y, 0, W - 1, (243 - 18 * t, 226 - 22 * t, 199 - 30 * t))
        else:
            span(y, 0, W - 1, (176, 122, 79))
    for x in range(0, W, 128):  # floorboards
        stroke((x, 700), (x - 60, H), 2, (150, 100, 62))
    box(0, 692, W, 706, (214, 188, 152))
    disc(512, 912, 430, 86, (150, 58, 52))       # rug
    disc(512, 912, 388, 70, (172, 74, 62))
    disc(512, 912, 300, 50, (150, 58, 52))
    # crooked picture frame, knocked by the blast
    tri((96, 150), (252, 118), (262, 268), (120, 82, 50))
    tri((96, 150), (262, 268), (106, 300), (120, 82, 50))
    tri((118, 168), (236, 142), (242, 252), (250, 240, 214))
    tri((118, 168), (242, 252), (126, 278), (250, 240, 214))
    disc(180, 205, 34, 30, (224, 164, 88))       # portrait of a nobler dog
    disc(168, 198, 5, 6, (58, 42, 34))
    disc(194, 198, 5, 6, (58, 42, 34))
    # floor lamp, shade askew, fluff on top
    stroke((918, 760), (918, 430), 7, (90, 70, 55))
    disc(918, 768, 52, 12, (90, 70, 55))
    tri((856, 438), (972, 408), (946, 306), (244, 196, 110))
    tri((856, 438), (946, 306), (880, 322), (232, 178, 96))
    fluff(912, 312, 34, 7, seed=11, rmax=20)


SOFA = (194, 94, 58)
SOFA_D = (158, 70, 42)
SOFA_L = (214, 116, 76)


def sofa():
    for x in (196, 800):                          # legs
        box(x, 782, x + 26, 836, (96, 62, 40))
    rbox(150, 352, 874, 648, 56, SOFA_D)          # back
    rbox(168, 368, 856, 632, 48, SOFA)
    for x0 in (196, 618):                         # back cushions, intact
        rbox(x0, 392, x0 + 210, 606, 36, SOFA_L)
    rbox(406, 392, 618, 606, 36, (110, 54, 34))   # burst centre back
    rbox(104, 468, 238, 788, 52, SOFA_D)          # arms
    rbox(786, 468, 920, 788, 52, SOFA_D)
    rbox(122, 486, 222, 640, 42, SOFA)
    rbox(802, 486, 902, 640, 42, SOFA)
    box(150, 618, 874, 792, SOFA_D)               # base
    rbox(150, 618, 874, 700, 30, SOFA)
    rbox(238, 596, 424, 692, 30, SOFA_L)          # seat cushions
    rbox(600, 596, 786, 692, 30, SOFA_L)
    disc(512, 648, 104, 52, (84, 40, 26))         # crater where he sits
    # torn fabric flaps pointing out of the crater
    for p, q, r in (((428, 612), (372, 548), (452, 566)),
                    ((596, 612), (652, 548), (572, 566)),
                    ((470, 676), (440, 736), (512, 700)),
                    ((554, 676), (584, 736), (512, 700))):
        tri(p, q, r, (226, 138, 92))
    # escaped springs, zig-zagging out of the wreck
    for sx, sy, flip in ((448, 600, 1), (580, 596, -1), (512, 560, 1)):
        pts = [(sx + flip * (18 if i % 2 else -18), sy - i * 22)
               for i in range(5)]
        for a, b in zip(pts, pts[1:]):
            stroke(a, b, 5, (120, 124, 132))
    fluff(512, 640, 150, 26, seed=21, rmax=38)    # the main drift
    fluff(240, 640, 70, 10, seed=22, rmax=26)
    fluff(790, 640, 70, 10, seed=23, rmax=26)
    fluff(170, 500, 44, 8, seed=24, rmax=22)      # on the arms
    fluff(856, 500, 44, 8, seed=25, rmax=22)


GOLD = (224, 164, 88)
GOLD_D = (185, 122, 53)
CREAM = (247, 227, 189)
INK = (58, 42, 34)


def dog():
    # tail curled round the side, fluff stuck to the tip
    arc(648, 724, 66, 44, -0.4, 2.6, 17, GOLD_D)
    fluff(706, 690, 16, 5, seed=31, rmax=18)
    disc(512, 690, 166, 104, (84, 40, 26))        # crater ring round him
    disc(512, 694, 158, 98, GOLD_D)               # haunches
    disc(512, 688, 146, 90, GOLD)
    disc(512, 580, 118, 140, GOLD)                # body
    disc(512, 604, 74, 104, CREAM)                # chest
    for x in (446, 534):                          # front legs, planted
        rbox(x - 5, 618, x + 49, 782, 22, GOLD_D)  # outline so legs read
        rbox(x, 622, x + 44, 778, 20, GOLD)
        disc(x + 22, 786, 38, 19, GOLD_D)
        disc(x + 22, 782, 34, 16, GOLD)
        for toe in (-13, 0, 13):
            stroke((x + 22 + toe, 776), (x + 22 + toe, 790), 3, GOLD_D)
    fluff(474, 786, 26, 6, seed=32, rmax=18)      # evidence on one paw
    # ears first, head over them
    disc(404, 452, 46, 92, GOLD_D)
    disc(620, 452, 46, 92, GOLD_D)
    disc(412, 470, 30, 68, (168, 106, 46))
    disc(612, 470, 30, 68, (168, 106, 46))
    disc(512, 414, 122, 108, GOLD)                # head
    disc(512, 466, 66, 46, CREAM)                 # muzzle
    disc(512, 442, 26, 18, INK)                   # nose
    disc(503, 435, 8, 5, (120, 100, 90))
    arc(512, 458, 34, 24, 0.25, math.pi - 0.25, 5, INK)  # calm smile
    for ex in (462, 562):                         # eyes, looking away
        disc(ex, 398, 21, 24, (255, 255, 255))
        disc(ex - 9, 394, 10, 12, INK)
        disc(ex - 12, 389, 4, 4, (255, 255, 255))
        arc(ex, 362, 26, 14, math.pi * 1.15, math.pi * 1.85, 6, GOLD_D)
    disc(428, 452, 20, 12, (238, 178, 138))       # cheeks
    disc(596, 452, 20, 12, (238, 178, 138))
    # the wig: a proud powdered crest of cushion fluff
    fluff(512, 316, 86, 22, seed=33, rmax=34)
    fluff(420, 352, 26, 7, seed=34, rmax=22)
    fluff(604, 352, 26, 7, seed=35, rmax=22)
    fluff(548, 448, 10, 3, seed=36, rmax=13)      # one piece on the nose


def fallout():
    # burst evidence that must stay visible beside the dog: torn
    # flaps and two springs escaping either side of his haunches
    for p, q, r in (((392, 640), (318, 574), (416, 588)),
                    ((632, 640), (706, 574), (608, 588))):
        tri(p, q, r, (226, 138, 92))
        tri(p, q, ((p[0] + r[0]) // 2, (p[1] + r[1]) // 2), (240, 168, 118))
    for sx, flip in ((366, 1), (658, -1)):
        pts = [(sx + flip * (20 if i % 2 else -20), 660 - i * 26)
               for i in range(5)]
        for a, b in zip(pts, pts[1:]):
            stroke(a, b, 6, (120, 124, 132))
        fluff(pts[-1][0], pts[-1][1] - 8, 14, 4, seed=sx, rmax=17)
    fluff(300, 862, 130, 18, seed=41, rmax=34)    # drifts on the rug
    fluff(724, 868, 130, 18, seed=42, rmax=34)
    fluff(512, 920, 190, 16, seed=43, rmax=30)
    rng = random.Random(44)                       # still snowing fluff
    for _ in range(90):
        x, y = rng.uniform(60, 964), rng.uniform(60, 700)
        r = rng.uniform(3, 9)
        disc(x, y, r, r * 0.8, FLUFF)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += PIX[y * W * 3:(y + 1) * W * 3]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1048576, len(png)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    room()
    sofa()
    dog()
    fallout()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(os.path.join(out_dir, "entry.png"))
    print(f"entry.png {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
