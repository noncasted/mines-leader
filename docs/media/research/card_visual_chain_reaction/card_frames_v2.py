#!/usr/bin/env python3
"""Round 2: variations of frame D (dark wood + brass) for Chain Reaction.

Same card size and layout as card_frames.py; one shared icon (icons/v2.png). Output: round2/<label>_<slug>.png.
Usage: python3 card_frames_v2.py
"""
import subprocess

from card_frames import DESC, H, HERE, ICON, NAME, S, W, Canvas, read_png, text, write_png

OUT = HERE / "round2"

WOOD_DARK, WOOD, WOOD_LIGHT, WOOD_GRAIN = "#341c27", "#602c2c", "#884b2b", "#4d2b32"
BRASS_DARK, BRASS, BRASS_LIGHT = "#be772b", "#de9e41", "#e8c170"
INK = "#241527"


def grain(c, x0, y0, w, h, step=3):
    for y in range(y0, y0 + h, step):
        for x in range(x0, x0 + w):
            if (x * 7 + y * 3) % 11 < 4:
                c.px(x, y, WOOD_GRAIN)


def wood_body(c):
    c.rect(0, 0, W, H, WOOD)
    c.frame(0, 0, W, H, INK)
    grain(c, 1, 2, W - 2, H - 4)
    c.bevel(1, 1, W - 2, H - 2, WOOD_LIGHT, WOOD_DARK)


def window(c, rim=INK):
    c.frame(ICON[0] - 1, ICON[1] - 1, ICON[2] + 2, ICON[3] + 2, rim)


def coin_badge(c):
    """Round brass coin on the top-right corner, half over the frame."""
    x, y = W - 10, 0
    c.rect(x + 2, y, 6, 10, INK)
    c.rect(x, y + 2, 10, 6, INK)
    c.rect(x + 1, y + 1, 8, 8, INK)
    c.rect(x + 2, y + 1, 6, 8, BRASS)
    c.rect(x + 1, y + 2, 8, 6, BRASS)
    c.rect(x + 2, y + 1, 6, 1, BRASS_LIGHT)
    c.rect(x + 1, y + 2, 1, 5, BRASS_LIGHT)
    c.rect(x + 2, y + 8, 6, 1, BRASS_DARK)
    c.rect(x + 8, y + 3, 1, 5, BRASS_DARK)


def brass_plate(c, x, y, w, h, screws=True):
    c.rect(x, y, w, h, BRASS)
    c.rect(x, y, w, 1, BRASS_LIGHT)
    c.rect(x, y + h - 1, w, 1, BRASS_DARK)
    c.frame(x - 1, y - 1, w + 2, h + 2, INK)
    if screws:
        for sx in (x + 1, x + w - 2):
            c.px(sx, y + h // 2, BRASS_DARK)


def frame_d1(c):
    """D cleaned up: big L-shaped brass corners with a rivet, coin cost badge, brass name plate."""
    wood_body(c)
    for cx, cy, dx, dy in ((1, 1, 1, 1), (W - 2, 1, -1, 1), (1, H - 2, 1, -1), (W - 2, H - 2, -1, -1)):
        for i in range(6):
            c.px(cx + dx * i, cy, BRASS)
            c.px(cx, cy + dy * i, BRASS)
            c.px(cx + dx * i, cy + dy, BRASS_DARK if i > 1 else BRASS)
            c.px(cx + dx, cy + dy * i, BRASS_DARK if i > 1 else BRASS)
        c.px(cx + dx, cy + dy, BRASS_LIGHT)
    window(c)
    nx, ny, nw, nh = NAME
    brass_plate(c, nx, ny, nw, nh)
    c.rect(*DESC, WOOD_DARK)
    c.frame(*DESC, INK)
    c.round_corners()
    return dict(name=WOOD_DARK, desc="#e7d5b3", cost_bg=None, cost=INK)


def frame_d2(c):
    """Brass inner rim around the art, the name on a ribbon whose tails stick out of the card."""
    wood_body(c)
    ix, iy, iw, ih = ICON
    c.frame(ix - 2, iy - 2, iw + 4, ih + 4, INK)
    c.frame(ix - 1, iy - 1, iw + 2, ih + 2, BRASS)
    c.rect(ix - 1, iy - 1, iw + 2, 1, BRASS_LIGHT)
    nx, ny, nw, nh = NAME
    # ribbon tails: darker folds at both sides, out to the card edge
    for side in (0, 1):
        x = 0 if side == 0 else W - 3
        c.rect(x, ny + 1, 3, nh, BRASS_DARK)
        c.px(x if side == 0 else W - 1, ny + nh, INK)
        c.frame(x, ny + 1, 3, nh, INK)
    c.rect(nx, ny, nw, nh, BRASS)
    c.rect(nx, ny, nw, 1, BRASS_LIGHT)
    c.rect(nx, ny + nh - 1, nw, 1, BRASS_DARK)
    c.frame(nx - 1, ny - 1, nw + 2, nh + 2, INK)
    c.rect(*DESC, WOOD_DARK)
    c.frame(*DESC, INK)
    c.frame(DESC[0] + 1, DESC[1] + 1, DESC[2] - 2, DESC[3] - 2, WOOD_GRAIN)
    c.round_corners()
    return dict(name=WOOD_DARK, desc="#e7d5b3", cost_bg=None, cost=INK)


def frame_d3(c):
    """Darker wood with brass studs along the edges; parchment description with dark text."""
    c.rect(0, 0, W, H, WOOD_DARK)
    c.frame(0, 0, W, H, INK)
    grain(c, 1, 2, W - 2, H - 4)
    c.bevel(1, 1, W - 2, H - 2, WOOD, INK)
    for x in range(3, W - 3, 5):
        c.px(x, 2, BRASS_LIGHT)
        c.px(x, H - 3, BRASS)
    for y in range(6, H - 3, 5):
        c.px(1, y, BRASS)
        c.px(W - 2, y, BRASS)
    window(c, BRASS_DARK)
    c.frame(ICON[0] - 2, ICON[1] - 2, ICON[2] + 4, ICON[3] + 4, INK)
    nx, ny, nw, nh = NAME
    brass_plate(c, nx, ny, nw, nh)
    dx, dy, dw, dh = DESC
    c.rect(dx, dy, dw, dh, "#e7d5b3")
    c.frame(dx, dy, dw, dh, INK)
    c.rect(dx + 1, dy + dh - 2, dw - 2, 1, "#d7b594")
    c.rect(dx + 1, dy + 1, 1, dh - 2, "#d7b594")
    c.round_corners()
    return dict(name=WOOD_DARK, desc=WOOD_DARK, cost_bg=None, cost=INK)


def frame_d4(c):
    """Ammo crate: horizontal planks, brass bands across the top and the bottom, stencil-like name."""
    c.rect(0, 0, W, H, WOOD)
    c.frame(0, 0, W, H, INK)
    for y in range(4, H - 1, 6):
        c.rect(1, y, W - 2, 1, WOOD_DARK)
        c.rect(1, y + 1, W - 2, 1, WOOD_LIGHT)
    grain(c, 1, 2, W - 2, H - 4, step=6)
    for y in (2, H - 5):
        c.rect(1, y, W - 2, 3, BRASS)
        c.rect(1, y, W - 2, 1, BRASS_LIGHT)
        c.rect(1, y + 2, W - 2, 1, BRASS_DARK)
        for x in range(3, W - 3, 6):
            c.px(x, y + 1, BRASS_DARK)
    window(c)
    nx, ny, nw, nh = NAME
    c.rect(nx, ny, nw, nh, WOOD_DARK)
    c.frame(nx, ny, nw, nh, INK)
    c.rect(*DESC, WOOD_DARK)
    c.frame(*DESC, INK)
    c.round_corners()
    return dict(name=BRASS_LIGHT, desc="#e7d5b3", cost_bg=None, cost=INK)


VARIANTS = {"A": ("brass_corners", frame_d1), "B": ("ribbon_rim", frame_d2), "C": ("studs_parchment", frame_d3),
            "D": ("ammo_crate", frame_d4)}


def main():
    OUT.mkdir(exist_ok=True)
    icon = read_png(HERE / "icons" / "v2.png")
    for label, (slug, draw) in VARIANTS.items():
        c = Canvas()
        colors = draw(c)
        c.paste(icon, ICON[0], ICON[1])
        coin_badge(c)
        native = HERE / "candidates" / f"v2_{label}_native.png"
        write_png(c.a, native)
        out = OUT / f"{label}_{slug}.png"
        subprocess.run(["magick", str(native), "-filter", "point", "-resize", f"{S * 100}%", str(out)], check=True)
        text(out, colors)


if __name__ == "__main__":
    main()
