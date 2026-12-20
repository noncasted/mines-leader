#!/usr/bin/env python3
"""Round 6 icons: the art window at double density (64x42 instead of 32x21, 24 PPU inside a 12 PPU frame).

A, B - whole PixelLab scenes (create_image_pro 64x42, Apollo, candidates/H1, H2).
C, D - two parts: a smoke background (candidates/HBG) + a transparent chain subject (candidates/HF), the subject
alpha-cut (> 127) and put over the background as is (both are already in Apollo).
Usage: python3 icons_v6.py  -> icons/v6_<label>.png
"""
import numpy as np

from card_frames import HERE, read_png, write_png

C = HERE / "candidates"
# label: (background, subject or None, background brightness)
VARIANTS = {
    "A": (C / "H1/06.png", None, 1.0),
    "B": (C / "H2/00.png", None, 1.0),
    "C": (C / "HBG/08.png", C / "HF/11.png", 1.0),
    "D": (C / "HBG/14.png", C / "HF/10.png", 1.0),
}


def main():
    for label, (bg, subject, dim) in VARIANTS.items():
        a = read_png(bg)
        a[..., :3] = (a[..., :3] * dim).astype(np.uint8)
        if subject:
            s = read_png(subject)
            m = s[..., 3] > 127
            a[m] = s[m]
        a[..., 3] = 255
        write_png(a, HERE / "icons" / f"v6_{label}.png")


if __name__ == "__main__":
    main()
