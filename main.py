#!/usr/bin/env python3
"""Draw the Cutest Puppy -- a cartoon puppy drawn entirely with code.

A big-headed golden puppy with floppy ears, huge glossy eyes, a wet
nose, its pink tongue poking out, tiny front paws and a red collar with
a gold tag, on a warm peach background with paw prints and hearts.

Pure Python 3 standard library only: the PNG writer is hand-rolled
(zlib + struct, filter byte 0 per scanline). No randomness, no network,
no input files -- every run writes the exact same bytes to
/output/entry.png (1024x1024, RGB).
"""
import math
import os
import struct
import zlib

W = H = 1024
OUT = "/output/entry.png"

# Warm palette
BG_TOP = (255, 238, 221)
BG_BOT = (255, 217, 184)
GLOW = (255, 248, 236)
FUR = (246, 200, 142)
FUR_DARK = (224, 168, 102)
EAR = (138, 90, 51)
EAR_IN = (169, 113, 63)
CREAM = (255, 246, 232)
NOSE = (51, 36, 28)
EYE = (43, 29, 22)
TONGUE = (242, 139, 168)
TONGUE_DARK = (217, 106, 138)
COLLAR = (217, 79, 79)
GOLD = (242, 193, 78)
GOLD_DARK = (201, 150, 40)
BLUSH = (242, 160, 160)
BALL = (232, 93, 93)
WHITE = (255, 255, 255)
BROWN_LINE = (122, 74, 46)
TOE = (214, 164, 110)
PRINT = (232, 178, 120)
HEART = (244, 150, 160)
FRECKLE = (190, 140, 95)

buf = bytearray(W * H * 3)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def blend_px(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(c[0] * a + buf[i] * (1 - a))
        buf[i + 1] = int(c[1] * a + buf[i + 1] * (1 - a))
        buf[i + 2] = int(c[2] * a + buf[i + 2] * (1 - a))


def hline(x0, x1, y, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1 - dy * dy))
        hline(int(cx - dx), int(cx + dx), y, c)


def alpha_ellipse(cx, cy, rx, ry, c, a):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        dy = (y - cy) / ry
        dx = rx * math.sqrt(max(0.0, 1 - dy * dy))
        for x in range(max(0, int(cx - dx)), min(W - 1, int(cx + dx)) + 1):
            blend_px(x, y, c, a)


def rellipse(cx, cy, a, b, ang, c):
    """Filled ellipse rotated by ang radians."""
    ca, sa = math.cos(ang), math.sin(ang)
    ex = int(math.sqrt((a * ca) ** 2 + (b * sa) ** 2)) + 1
    ey = int(math.sqrt((a * sa) ** 2 + (b * ca) ** 2)) + 1
    for y in range(max(0, cy - ey), min(H, cy + ey + 1)):
        for x in range(max(0, cx - ex), min(W, cx + ex + 1)):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if (u / a) ** 2 + (v / b) ** 2 <= 1:
                set_px(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    n = len(points)
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            hline(int(xs[k]), int(xs[k + 1]), y, c)


def thick_line(x0, y0, x1, y1, w, c):
    d = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(d))
    for i in range(n + 1):
        t = i / n
        circle(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t), w // 2, c)


def bezier(p0, p1, p2, w, c):
    prev = None
    for i in range(21):
        t = i / 20
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        if prev is not None:
            thick_line(int(prev[0]), int(prev[1]), int(x), int(y), w, c)
        prev = (x, y)


def paw_print(cx, cy, s, c, a):
    alpha_ellipse(cx, cy + 8 * s, 26 * s, 20 * s, c, a)
    for dx in (-24, 0, 24):
        alpha_ellipse(cx + dx * s, cy - 14 * s, 10 * s, 12 * s, c, a)


def heart(cx, cy, s, c, a):
    alpha_ellipse(cx - s // 2, cy - s // 4, s // 2, s // 2, c, a)
    alpha_ellipse(cx + s // 2, cy - s // 4, s // 2, s // 2, c, a)
    poly([(cx - s, cy), (cx + s, cy), (cx, cy + s)], c)


def draw():
    # 1. Warm vertical-gradient background.
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        i = y * W * 3
        buf[i:i + W * 3] = bytes(c) * W
    # Soft glow behind the puppy.
    alpha_ellipse(512, 480, 470, 450, GLOW, 0.45)

    # 2. Decorations: faint paw prints and little hearts.
    paw_print(95, 120, 1, PRINT, 0.45)
    paw_print(930, 120, 1, PRINT, 0.45)
    paw_print(925, 470, 1, PRINT, 0.30)
    heart(170, 320, 28, HEART, 0.75)
    heart(862, 300, 24, HEART, 0.75)

    # 3. Red ball, bottom right.
    circle(858, 872, 74, BALL)
    prev = None
    for i in range(41):
        x = 792 + i * 3.3
        y = 872 + 18 * math.sin((x - 792) / 136 * math.pi)
        if prev is not None:
            thick_line(int(prev[0]), int(prev[1]), int(x), int(y), 16, WHITE)
        prev = (x, y)
    alpha_ellipse(832, 842, 16, 12, WHITE, 0.7)

    # 4. Body, chest and tiny front paws (outlined so they read as paws).
    ellipse(512, 980, 330, 190, FUR)
    ellipse(512, 945, 130, 85, CREAM)
    for px in (385, 639):
        ellipse(px, 965, 92, 58, TOE)
        ellipse(px, 965, 85, 51, CREAM)
    for px, py in ((360, 992), (410, 992), (614, 992), (664, 992)):
        thick_line(px, py, px, py + 18, 5, TOE)

    # 5. Floppy ears (behind the head) with lighter inner ears.
    rellipse(210, 480, 125, 250, 0.32, EAR)
    rellipse(814, 480, 125, 250, -0.32, EAR)
    rellipse(232, 505, 70, 175, 0.32, EAR_IN)
    rellipse(792, 505, 70, 175, -0.32, EAR_IN)

    # 6. Big head, darker patch over the left eye, forehead tuft.
    ellipse(512, 470, 335, 295, FUR)
    ellipse(395, 420, 108, 98, FUR_DARK)
    poly([(470, 192), (492, 148), (505, 192)], FUR_DARK)
    poly([(505, 192), (528, 146), (545, 192)], FUR_DARK)
    poly([(540, 192), (560, 152), (575, 195)], FUR_DARK)

    # 7. White muzzle.
    ellipse(512, 600, 175, 115, CREAM)

    # 8. Huge glossy eyes with highlights.
    for ex in (395, 629):
        circle(ex, 425, 54, EYE)
        circle(ex - 18, 405, 20, WHITE)
        circle(ex + 19, 444, 8, WHITE)
    # Gentle arched eyebrows.
    bezier((358, 338), (395, 320), (432, 330), 10, EAR)
    bezier((666, 338), (629, 320), (592, 330), 10, EAR)

    # 9. Blush cheeks and freckles.
    alpha_ellipse(338, 548, 56, 30, BLUSH, 0.55)
    alpha_ellipse(686, 548, 56, 30, BLUSH, 0.55)
    for fx, fy in ((420, 615), (445, 635), (418, 640),
                   (604, 615), (579, 635), (606, 640)):
        alpha_ellipse(fx, fy, 4, 4, FRECKLE, 0.7)

    # 10. Wet nose with a shine spot.
    ellipse(512, 542, 62, 42, NOSE)
    alpha_ellipse(490, 528, 15, 9, WHITE, 0.9)

    # 11. Mouth curves, then the pink tongue poking out.
    bezier((512, 590), (480, 640), (452, 618), 9, BROWN_LINE)
    bezier((512, 590), (544, 640), (572, 618), 9, BROWN_LINE)
    ellipse(512, 668, 50, 58, TONGUE)
    thick_line(512, 648, 512, 705, 6, TONGUE_DARK)

    # 12. Red collar (a band across the neck, lying on the chest) + gold tag.
    ellipse(512, 805, 215, 45, COLLAR)
    circle(512, 850, 30, GOLD_DARK)
    circle(512, 850, 24, GOLD)
    alpha_ellipse(502, 841, 7, 5, WHITE, 0.8)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    draw()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(png_bytes())
    print(f"Wrote {OUT} ({os.path.getsize(OUT)} bytes)")


if __name__ == "__main__":
    main()
