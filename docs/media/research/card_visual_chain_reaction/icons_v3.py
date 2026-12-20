#!/usr/bin/env python3
"""Round 3 icons (32x21, Apollo): clean, few colours, flat background.

C - pictogram: two clean star bursts and a mine in a row, the chain reads left to right.
D - board cells: three closed cells of the field, the chain jumps cell to cell, the last one still holds a mine.
A, B - PixelLab candidates (transparent) put onto a flat background.

Usage: python3 icons_v3.py [A_candidate B_candidate]  -> icons/v3_<label>.png
"""
import sys

import numpy as np

from card_frames import HERE, hexc, read_png, write_png

IW, IH = 32, 21
BG = "#341c27"
BG_DARK = "#241527"

MINE = [
    "....o....",
    ".o.ooo.o.",
    "..oBBBo..",
    ".oBhBBBo.",
    "ooBBBBBoo",
    ".oBBBBBo.",
    "..oBBBo..",
    ".o.ooo.o.",
    "....o....",
]
MINE_COLORS = {"o": "#090a14", "B": "#202e37", "h": "#819796"}

STAR = [
    "......o......",
    ".....oro.....",
    "..o..oyo..o..",
    "..oroyyyoro..",
    "...ryywyyr...",
    ".ooyywwwyyoo.",
    "oryywwwwwyyro",
    ".ooyywwwyyoo.",
    "...ryywyyr...",
    "..oroyyyoro..",
    "..o..oyo..o..",
    ".....oro.....",
    "......o......",
]
STAR_COLORS = {"o": "#a53030", "r": "#cf573c", "y": "#de9e41", "w": "#e8c170"}
STAR_SMALL = [
    "....o....",
    "...oyo...",
    ".o.yyy.o.",
    "..yywyy..",
    "oyywwwyyo",
    "..yywyy..",
    ".o.yyy.o.",
    "...oyo...",
    "....o....",
]
STAR_SMALL_COLORS = {"o": "#cf573c", "y": "#de9e41", "w": "#ebede9"}


class Icon:
    def __init__(self, bg):
        self.a = np.zeros((IH, IW, 4), np.uint8)
        self.a[:] = hexc(bg)

    def px(self, x, y, c):
        if 0 <= x < IW and 0 <= y < IH:
            self.a[y, x] = hexc(c)

    def sprite(self, rows, colors, cx, cy):
        h, w = len(rows), len(rows[0])
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    self.px(cx - w // 2 + i, cy - h // 2 + j, colors[ch])

    def rect(self, x, y, w, h, c):
        for j in range(h):
            for i in range(w):
                self.px(x + i, y + j, c)

    def vignette(self):
        for y in range(IH):
            for x in range(IW):
                if (x < 2 or x > IW - 3 or y < 2 or y > IH - 3) and (x + y) % 2 == 0:
                    self.px(x, y, BG_DARK)

    def paste(self, img):
        m = img[..., 3] > 127
        self.a[m] = img[m]
        self.a[..., 3] = 255


def icon_c():
    ic = Icon(BG)
    pass
    ic.sprite(STAR, STAR_COLORS, 6, 10)
    ic.sprite(STAR_SMALL, STAR_SMALL_COLORS, 16, 10)
    ic.sprite(MINE, MINE_COLORS, 26, 10)
    for x in (11, 21):
        ic.px(x, 10, "#e8c170")
    return ic


def icon_d():
    ic = Icon(BG_DARK)
    cells = (2, 12, 22)
    for x in cells:
        y = 8
        ic.rect(x - 1, y - 1, 10, 10, "#090a14")
        ic.rect(x, y, 8, 8, "#7a4841")
        ic.rect(x, y, 8, 1, "#ad7757")
        ic.rect(x, y, 1, 8, "#ad7757")
        ic.rect(x, y + 7, 8, 1, "#4d2b32")
        ic.rect(x + 7, y, 1, 8, "#4d2b32")
    ic.sprite(STAR_SMALL, STAR_SMALL_COLORS, 6, 12)
    ic.sprite(STAR_SMALL, {"o": "#a53030", "y": "#cf573c", "w": "#de9e41"}, 16, 12)
    ic.sprite(MINE[1:-1], MINE_COLORS, 26, 12)
    # chain arcs over the cells
    for x0, x1, col in ((6, 16, "#e8c170"), (16, 26, "#de9e41")):
        for i in range(0, 41):
            t = i / 40
            x = round(x0 + (x1 - x0) * t)
            y = round(6 - 3 * 4 * t * (1 - t))
            if 0.12 < t < 0.88:
                ic.px(x, y, col)
    return ic


def from_candidate(path):
    ic = Icon(BG)
    pass
    ic.paste(read_png(path))
    return ic


def main():
    icons = {"C": icon_c(), "D": icon_d()}
    if len(sys.argv) == 3:
        icons["A"] = from_candidate(HERE / "candidates" / "V3A" / f"{sys.argv[1]}.png")
        icons["B"] = from_candidate(HERE / "candidates" / "V3B" / f"{sys.argv[2]}.png")
    for label, ic in icons.items():
        write_png(ic.a, HERE / "icons" / f"v3_{label}.png")


if __name__ == "__main__":
    main()
