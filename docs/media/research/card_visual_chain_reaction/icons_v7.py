#!/usr/bin/env python3
"""Round 7 icons (64x42): the directions B and D of round 6.

A, B - the chain subject HF/10 (burst -> red-hot -> cold) moved left 3 and down 5 so the cost badge no longer covers the
third mine, on a cool smoke background (A - HBG/14 as in round 6 D, B - HBG/12, lighter, closer to round 6 B).
C, D - whole cool scenes like round 6 B: a big mine with a sparking fuse while its neighbour blows up (H2/15, H2/04).
Usage: python3 icons_v7.py  -> icons/v7_<label>.png
"""
import numpy as np

from card_frames import HERE, read_png, write_png

C = HERE / "candidates"
SHIFT = (-3, 5)
# label: (background, subject or None)
VARIANTS = {
    "A": (C / "HBG/14.png", C / "HF/10.png"),
    "B": (C / "HBG/12.png", C / "HF/10.png"),
    "C": (C / "H2/15.png", None),
    "D": (C / "H2/04.png", None),
}


def shifted(img, dx, dy):
    out = np.zeros_like(img)
    h, w = img.shape[:2]
    out[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = img[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
    return out


def main():
    for label, (bg, subject) in VARIANTS.items():
        a = read_png(bg)
        if subject:
            s = shifted(read_png(subject), *SHIFT)
            m = s[..., 3] > 127
            a[m] = s[m]
        a[..., 3] = 255
        write_png(a, HERE / "icons" / f"v7_{label}.png")


if __name__ == "__main__":
    main()
