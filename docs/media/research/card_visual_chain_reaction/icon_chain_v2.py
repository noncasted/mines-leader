#!/usr/bin/env python3
"""Hand-drawn 32x21 icon of Chain Reaction (Apollo palette): three mines on warm earth, the left one bursts,
a spark arc lands on the middle one (red hot), a dashed arc goes on to the right one.

Usage: python3 icon_chain_v2.py  -> icons/v2.png
"""
import math

import numpy as np

from card_frames import HERE, hexc, write_png

IW, IH = 32, 21
a = np.zeros((IH, IW, 4), np.uint8)


def px(x, y, c):
    if 0 <= x < IW and 0 <= y < IH:
        a[y, x] = hexc(c)


# sky and earth
for y in range(IH):
    col = "#241527" if y < 8 else "#341c27" if y < 14 else "#4d2b32"
    a[y, :] = hexc(col)
for x in range(IW):
    top = 14 + (1 if (x * 5) % 7 < 3 else 0)
    for y in range(top, IH):
        px(x, y, "#4d2b32" if y < 18 else "#341c27")
    if (x * 3) % 5 == 0:
        px(x, 19, "#602c2c")


def mine(cx, cy, body, rim, light, spike):
    for y in range(-3, 4):
        for x in range(-3, 4):
            d = x * x + y * y
            if d <= 10:
                px(cx + x, cy + y, rim if d > 6 else body)
    for dx, dy in ((0, -5), (0, 5), (-5, 0), (5, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)):
        px(cx + dx, cy + dy, spike)
        px(cx + int(dx * 0.8), cy + int(dy * 0.8), spike)
    px(cx - 1, cy - 1, light)
    px(cx - 2, cy - 1, light)
    px(cx - 1, cy - 2, light)


def burst(cx, cy):
    rings = ((5.2, "#a53030"), (4.2, "#cf573c"), (3.2, "#de9e41"), (2.2, "#e8c170"), (1.2, "#ebede9"))
    for r, col in rings:
        for y in range(-6, 7):
            for x in range(-6, 7):
                ang = math.atan2(y, x)
                rr = r * (1 + 0.25 * math.cos(ang * 5))
                if x * x + y * y <= rr * rr:
                    px(cx + x, cy + y, col)
    for dx, dy, col in ((-6, -5, "#e8c170"), (5, -6, "#de9e41"), (-7, 1, "#cf573c"), (1, -7, "#e8c170")):
        px(cx + dx, cy + dy, col)


def arc(x0, x1, base, peak, cols, dashed=False):
    seen = []
    for i in range(0, 101):
        t = i / 100
        x = round(x0 + (x1 - x0) * t)
        y = round(base - peak * 4 * t * (1 - t))
        if (x, y) in seen:
            continue
        seen.append((x, y))
        if dashed and len(seen) % 3 == 0:
            continue
        px(x, y, cols[0])
        if cols[1]:
            px(x, y + 1, cols[1])


burst(6, 12)
mine(16, 13, "#602c2c", "#a53030", "#e8c170", "#cf573c")      # red hot middle mine
for y in range(9, 18):                                       # glow halo
    for x in range(10, 23):
        if (a[y, x, :3] == hexc("#341c27")[:3]).all() and ((x - 16) ** 2 + (y - 13) ** 2) <= 40:
            px(x, y, "#602c2c")
mine(16, 13, "#a53030", "#241527", "#e8c170", "#de9e41")
mine(26, 13, "#10141f", "#202e37", "#577277", "#10141f")      # the next one, still cold
arc(9, 15, 7, 5, ("#e8c170", None))
px(15, 8, "#ebede9")
arc(18, 25, 7, 4, ("#be772b", None), dashed=True)

write_png(a, HERE / "icons" / "v2.png")
