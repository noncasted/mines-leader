#!/usr/bin/env python3
"""Round 6: 64x42 art in the frame D (the frame stays 38x52 at 12 PPU, the art is drawn at 24 PPU).

The frame is upscaled x10, the art x5 into the same window, then the text. Output: round6/<label>_<slug>.png.
Usage: python3 icons_v6.py && python3 card_frames_v6.py
"""
import subprocess

import numpy as np

from card_frames import HERE, ICON, S, Canvas, cost_badge, frame_d, read_png, text, write_png


def x2(a):
    return a.repeat(2, 0).repeat(2, 1)

OUT = HERE / "round6"
VARIANTS = {"A": "burst_scene", "B": "next_mine_scene", "C": "chain_on_smoke", "D": "spark_on_cold_smoke"}


def main():
    OUT.mkdir(exist_ok=True)
    for label, slug in VARIANTS.items():
        c = Canvas()
        colors = frame_d(c)
        card = x2(c.a)
        art = read_png(HERE / "icons" / f"v6_{label}.png")
        card[ICON[1] * 2:ICON[1] * 2 + art.shape[0], ICON[0] * 2:ICON[0] * 2 + art.shape[1]] = art
        badge = Canvas()
        cost_badge(badge, *colors["cost_bg"])
        b = x2(badge.a)
        m = b[..., 3] > 0
        card[m] = b[m]
        native = HERE / "candidates" / f"v6_{label}_native.png"
        write_png(card, native)
        out = OUT / f"{label}_{slug}.png"
        subprocess.run(["magick", str(native), "-filter", "point", "-resize", f"{S * 50}%", str(out)], check=True)
        text(out, colors)


if __name__ == "__main__":
    main()
