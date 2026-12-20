#!/usr/bin/env python3
"""Round 5 icons: smoke-glow background (BG4) + a foreground subject that shows the chain reaction.

Subjects: PixelLab create_image_pro 32x21 on a transparent background (candidates/F1..F4), 64 candidates per idea.
D is put together from two pieces of F4 (the bursting mine and the cracked one) with a shockwave arc between them.
Usage: python3 icons_v5.py  -> icons/v5_<label>.png
"""
import numpy as np

from card_frames import HERE, hexc, read_png, write_png
from icons_v4 import snap, trim

C = HERE / "candidates"
OUTLINE = "#090a14"


# the metal of the subject goes one step up the cold ramp: cold steel against the warm dimmed glow
LIFT = {"#090a14": "#151d28", "#10141f": "#202e37", "#151d28": "#253a5e", "#202e37": "#394a50",
        "#394a50": "#577277", "#577277": "#819796"}


def lift(obj):
    out = obj.copy()
    for src, dst in LIFT.items():
        m = (obj[..., :3] == hexc(src)[:3]).all(-1)
        out[m, :3] = hexc(dst)[:3]
    return out


def put(a, obj, x, y):
    obj = lift(obj)
    h, w = obj.shape[:2]
    m = obj[..., 3] > 127
    ring = np.zeros_like(m)
    ring[1:] |= m[:-1]; ring[:-1] |= m[1:]; ring[:, 1:] |= m[:, :-1]; ring[:, :-1] |= m[:, 1:]
    ring &= ~m
    region = a[y:y + h, x:x + w]
    region[m] = obj[m]


DIM = 0.5


def background(bg):
    """The glow is dimmed so that the fire of the subject stays the brightest thing in the picture."""
    a = read_png(C / bg)
    a[..., :3] = (a[..., :3].astype(np.float32) * DIM).astype(np.uint8)
    return snap(a)


def whole(bg, fg):
    a = background(bg)
    o = snap(read_png(C / fg))
    put(a, o, 0, 0)
    return a


def shockwave(bg):
    a = background(bg)
    blast = trim(snap(read_png(C / "F4/25.png"))[:, :16])
    cracked = trim(snap(read_png(C / "F4/15.png"))[:, 8:])
    by = max(0, (21 - blast.shape[0]) // 2)
    put(a, blast, 1, by)
    put(a, cracked, 31 - cracked.shape[1], max(0, (21 - cracked.shape[0]) // 2 + 1))
    # shockwave: two concentric arc segments from the blast toward the cracked mine
    cx, cy = 1 + blast.shape[1] // 2, by + blast.shape[0] // 2
    for r, col in ((10, "#e8c170"), (12, "#de9e41")):
        for i in range(-30, 31):
            t = np.radians(i)
            x, y = round(cx + r * np.cos(t)), round(cy + r * np.sin(t))
            if 0 <= x < 32 and 0 <= y < 21:
                a[y, x] = hexc(col)
    return a


VARIANTS = {
    "A": lambda: whole("BG4/03.png", "F1/26.png"),
    "B": lambda: whole("BG4/45.png", "F2/14.png"),
    "C": lambda: whole("BG4/13.png", "F3/54.png"),
    "D": lambda: shockwave("BG4/27.png"),
}


def main():
    for label, make in VARIANTS.items():
        a = make()
        a[..., 3] = 255
        write_png(a, HERE / "icons" / f"v5_{label}.png")


if __name__ == "__main__":
    main()
