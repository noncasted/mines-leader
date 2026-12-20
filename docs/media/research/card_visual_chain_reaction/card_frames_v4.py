#!/usr/bin/env python3
"""Round 4: full-composition icons on the chosen frame (round 1 D, wood + brass). Output: round4/<label>_<slug>.png.
Usage: python3 icons_v4.py && python3 card_frames_v4.py
"""
import subprocess

from card_frames import HERE, ICON, S, Canvas, cost_badge, frame_d, read_png, text, write_png

OUT = HERE / "round4"
VARIANTS = {"A": "glow_burst", "B": "glow_grey_mine", "C": "glow_rim_mine", "D": "glow_bomb"}


def main():
    OUT.mkdir(exist_ok=True)
    for label, slug in VARIANTS.items():
        c = Canvas()
        colors = frame_d(c)
        c.paste(read_png(HERE / "icons" / f"v4_{label}.png"), ICON[0], ICON[1])
        cost_badge(c, *colors["cost_bg"])
        native = HERE / "candidates" / f"v4_{label}_native.png"
        write_png(c.a, native)
        out = OUT / f"{label}_{slug}.png"
        subprocess.run(["magick", str(native), "-filter", "point", "-resize", f"{S * 100}%", str(out)], check=True)
        text(out, colors)


if __name__ == "__main__":
    main()
