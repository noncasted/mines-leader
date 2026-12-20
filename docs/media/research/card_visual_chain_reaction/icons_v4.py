#!/usr/bin/env python3
"""Round 4 icons: full compositions - a background scene with one big subject in front.

Two-part variants: a PixelLab background (create_image_pro, 32x21, Apollo) + a PixelLab object (create_image_pixen,
20x20, transparent) snapped to Apollo and put at the bottom centre. One-part variant: a whole PixelLab scene.
Usage: python3 icons_v4.py  -> icons/v4_<label>.png
"""
import numpy as np

from card_frames import HERE, hexc, read_png, write_png

APOLLO = np.array([hexc(h)[:3] for h in (HERE / "apollo.txt").read_text().split()], np.int32)
C = HERE / "candidates"

# label: (background, object or None, rim colour around the object)
VARIANTS = {
    "A": (C / "BG4/03.png", C / "FG/crack_12.png", "#090a14"),
    "B": (C / "BG4/27.png", C / "FG/mine_21.png", "#090a14"),
    "C": (C / "BG4/13.png", C / "FG/mine_22.png", "#090a14"),
    "D": (C / "BG4/45.png", C / "FG/bomb_3.png", "#090a14"),
}
# object pixels to repaint (the bomb of Pixen has two orange "eyes")
FIXES = {"D": "#10141f"}


def snap(img):
    rgb = img[..., :3].astype(np.int32)
    d = ((rgb[:, :, None, :] - APOLLO[None, None]) ** 2).sum(-1)
    img[..., :3] = APOLLO[d.argmin(-1)].astype(np.uint8)
    return img


def trim(img):
    ys, xs = np.nonzero(img[..., 3] > 127)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def main():
    for label, (bg, obj, rim) in VARIANTS.items():
        a = read_png(bg)
        if obj is not None:
            o = trim(snap(read_png(obj)))
            if label in FIXES:
                body = o[..., :3].astype(int)
                warm = (body[..., 0] > 150) & (body[..., 2] < 90)
                rows = np.arange(o.shape[0])[:, None] > o.shape[0] // 3
                o[warm & rows, :3] = hexc(FIXES[label])[:3]
            h, w = o.shape[:2]
            x, y = (32 - w) // 2, 21 - h
            m = o[..., 3] > 127
            ring = np.zeros_like(m)
            ring[1:] |= m[:-1]; ring[:-1] |= m[1:]; ring[:, 1:] |= m[:, :-1]; ring[:, :-1] |= m[:, 1:]
            ring &= ~m
            a[y:y + h, x:x + w][ring] = hexc(rim)
            a[y:y + h, x:x + w][m] = o[m]
            a[..., 3] = 255
        write_png(a, HERE / "icons" / f"v4_{label}.png")


if __name__ == "__main__":
    main()
