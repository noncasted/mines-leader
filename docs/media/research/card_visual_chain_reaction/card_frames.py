#!/usr/bin/env python3
"""Card frame mockups for the Chain Reaction variants (A-D).

Draws each frame at the native card size (38x52 px, Apollo palette), puts the 32x21 icon into the window,
upscales x10 and overlays the name, the description and the cost with the project font (Ithaca).

Usage: python3 card_frames.py   (icons are read from icons/<label>.png, output <label>_<slug>.png)
"""
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
FONT = str(HERE.parents[3] / "client/Assets/Art/Fonts/Ithaca-LVB75.ttf")
W, H, S = 38, 52, 10
ICON = (3, 4, 32, 21)  # x, y, w, h
NAME = (2, 26, 34, 6)
DESC = (3, 33, 32, 16)
NAME_TEXT = "Chain Reaction"
DESC_TEXT = "Chains through 3 mines, planting more"


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)] + [255], np.uint8)


class Canvas:
    def __init__(self):
        self.a = np.zeros((H, W, 4), np.uint8)

    def rect(self, x, y, w, h, c):
        self.a[y:y + h, x:x + w] = hexc(c)

    def px(self, x, y, c):
        self.a[y, x] = hexc(c)

    def frame(self, x, y, w, h, c):
        self.rect(x, y, w, 1, c)
        self.rect(x, y + h - 1, w, 1, c)
        self.rect(x, y, 1, h, c)
        self.rect(x + w - 1, y, 1, h, c)

    def bevel(self, x, y, w, h, light, dark):
        self.rect(x, y, w, 1, light)
        self.rect(x, y, 1, h, light)
        self.rect(x, y + h - 1, w, 1, dark)
        self.rect(x + w - 1, y, 1, h, dark)

    def round_corners(self):
        for x, y in ((0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)):
            self.a[y, x] = 0

    def paste(self, img, x, y):
        alpha = img[..., 3:4].astype(np.float32) / 255
        region = self.a[y:y + img.shape[0], x:x + img.shape[1]]
        region[..., :3] = (img[..., :3] * alpha + region[..., :3] * (1 - alpha)).astype(np.uint8)
        region[..., 3] = np.maximum(region[..., 3], img[..., 3])


def read_png(path):
    w, h = map(int, subprocess.run(["magick", "identify", "-format", "%w %h", str(path)], capture_output=True,
                                   text=True, check=True).stdout.split())
    raw = subprocess.run(["magick", str(path), "-depth", "8", "rgba:-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 4).copy()


def write_png(a, path):
    subprocess.run(["magick", "-size", f"{a.shape[1]}x{a.shape[0]}", "-depth", "8", "rgba:-", str(path)],
                   input=a.tobytes(), check=True)


# --- frames ---------------------------------------------------------------------------------------------------

def frame_a(c):
    """Dark iron plate, rivets, cold steel; dark text boxes."""
    c.rect(0, 0, W, H, "#202e37")
    c.frame(0, 0, W, H, "#090a14")
    c.bevel(1, 1, W - 2, H - 2, "#577277", "#151d28")
    c.rect(2, 2, W - 4, H - 4, "#394a50")
    c.bevel(2, 2, W - 4, H - 4, "#819796", "#202e37")
    for x, y in ((3, 3), (W - 4, 3), (3, H - 4), (W - 4, H - 4)):
        c.px(x, y, "#a8b5b2")
    c.frame(ICON[0] - 1, ICON[1] - 1, ICON[2] + 2, ICON[3] + 2, "#090a14")
    c.rect(*NAME, "#151d28")
    c.frame(*NAME, "#090a14")
    c.rect(NAME[0] + 1, NAME[1] + 1, NAME[2] - 2, 1, "#202e37")
    c.rect(*DESC, "#10141f")
    c.frame(*DESC, "#090a14")
    c.rect(DESC[0] + 1, DESC[1] + DESC[3] - 2, DESC[2] - 2, 1, "#202e37")
    c.round_corners()
    return dict(name="#e8c170", desc="#a8b5b2", cost_bg=("#172038", "#4f8fba"), cost="#a4dddb")


def frame_b(c):
    """Board stone: the frame is made of closed cells of the field, light and bevelled."""
    c.rect(0, 0, W, H, "#819796")
    c.frame(0, 0, W, H, "#202e37")
    for y in range(1, H - 1, 4):
        for x in range(1, W - 1, 4):
            w, h = min(4, W - 1 - x), min(4, H - 1 - y)
            c.rect(x, y, w, h, "#a8b5b2")
            c.bevel(x, y, w, h, "#c7cfcc", "#577277")
    c.frame(ICON[0] - 1, ICON[1] - 1, ICON[2] + 2, ICON[3] + 2, "#202e37")
    c.rect(*NAME, "#253a5e")
    c.frame(*NAME, "#172038")
    c.rect(NAME[0] + 1, NAME[1] + 1, NAME[2] - 2, 1, "#3c5e8b")
    c.rect(*DESC, "#ebede9")
    c.frame(*DESC, "#394a50")
    c.rect(DESC[0] + 1, DESC[1] + 1, DESC[2] - 2, 1, "#c7cfcc")
    c.round_corners()
    return dict(name="#ebede9", desc="#172038", cost_bg=("#253a5e", "#73bed3"), cost="#ebede9")


def frame_c(c):
    """Category colour: attack cards are red; a single thick border, the icon floats on a lit field."""
    c.rect(0, 0, W, H, "#a53030")
    c.frame(0, 0, W, H, "#241527")
    c.bevel(1, 1, W - 2, H - 2, "#cf573c", "#752438")
    ix, iy, iw, ih = ICON
    c.rect(ix, iy, iw, ih, "#752438")
    # lit centre: concentric steps toward the middle
    for i, col in enumerate(("#a53030", "#cf573c", "#da863e")):
        c.rect(ix + 4 + i * 4, iy + 3 + i * 3, iw - 8 - i * 8, ih - 6 - i * 6, col)
    c.frame(ix - 1, iy - 1, iw + 2, ih + 2, "#241527")
    c.rect(*NAME, "#241527")
    c.rect(*DESC, "#e7d5b3")
    c.frame(*DESC, "#241527")
    c.rect(DESC[0] + 1, DESC[1] + DESC[3] - 2, DESC[2] - 2, 1, "#d7b594")
    c.round_corners()
    return dict(name="#e8c170", desc="#341c27", cost_bg=("#de9e41", "#241527"), cost="#241527")


def frame_d(c):
    """Dark wood with brass corners and a brass ribbon for the name."""
    c.rect(0, 0, W, H, "#602c2c")
    c.frame(0, 0, W, H, "#241527")
    for y in range(2, H - 2, 3):
        for x in range(1, W - 1):
            if (x * 7 + y * 3) % 11 < 4:
                c.px(x, y, "#4d2b32")
    c.bevel(1, 1, W - 2, H - 2, "#884b2b", "#341c27")
    for cx, cy, dx, dy in ((1, 1, 1, 1), (W - 2, 1, -1, 1), (1, H - 2, 1, -1), (W - 2, H - 2, -1, -1)):
        for i in range(4):
            c.px(cx + dx * i, cy, "#de9e41")
            c.px(cx, cy + dy * i, "#de9e41")
        c.px(cx + dx, cy + dy, "#e8c170")
    c.frame(ICON[0] - 1, ICON[1] - 1, ICON[2] + 2, ICON[3] + 2, "#241527")
    nx, ny, nw, nh = NAME
    c.rect(nx - 1, ny, nw + 2, nh, "#be772b")
    c.rect(nx - 1, ny, nw + 2, 1, "#e8c170")
    c.rect(nx - 1, ny + nh - 1, nw + 2, 1, "#884b2b")
    c.frame(nx - 2, ny - 1, nw + 4, nh + 2, "#341c27")
    c.rect(*DESC, "#341c27")
    c.frame(*DESC, "#241527")
    c.round_corners()
    return dict(name="#341c27", desc="#e7d5b3", cost_bg=("#241527", "#de9e41"), cost="#e8c170")


VARIANTS = {"A": ("dark_iron", frame_a), "B": ("board_cells", frame_b), "C": ("category_red", frame_c),
            "D": ("wood_brass", frame_d)}


def cost_badge(c, bg, rim):
    x, y = W - 9, 1
    c.rect(x + 1, y, 6, 8, rim)
    c.rect(x, y + 1, 8, 6, rim)
    c.rect(x + 1, y + 1, 6, 6, bg)


def text(path, colors):
    def layer(args, w, h, x, y):
        tmp = path.with_suffix(".text.png")
        subprocess.run(["magick", "-background", "none", "-font", FONT, "-gravity", "center", *args, "-gravity", "center", "-extent",
                        f"{w}x{h}", str(tmp)], check=True)
        subprocess.run(["magick", str(path), str(tmp), "-gravity", "NorthWest", "-geometry", f"+{x}+{y}",
                        "-composite", str(path)], check=True)
        tmp.unlink()

    nx, ny, nw, nh = NAME
    layer(["-pointsize", "48", "-fill", colors["name"], f"label:{NAME_TEXT}"], nw * S, nh * S, nx * S, ny * S - 2)
    dx, dy, dw, dh = DESC
    layer(["-pointsize", "44", "-fill", colors["desc"], "-size", f"{(dw - 2) * S}x", f"caption:{DESC_TEXT}"],
          (dw - 2) * S, (dh - 2) * S, (dx + 1) * S, (dy + 1) * S)
    layer(["-pointsize", "64", "-fill", colors["cost"], "label:3"], 6 * S, 8 * S, (W - 8) * S, S - 4)


def main():
    for label, (slug, draw) in VARIANTS.items():
        c = Canvas()
        colors = draw(c)
        icon = read_png(HERE / "icons" / f"{label}.png")
        c.paste(icon, ICON[0], ICON[1])
        cost_badge(c, *colors["cost_bg"])
        native = HERE / "candidates" / f"{label}_native.png"
        write_png(c.a, native)
        out = HERE / f"{label}_{slug}.png"
        subprocess.run(["magick", str(native), "-filter", "point", "-resize", f"{S * 100}%", str(out)], check=True)
        text(out, colors)


if __name__ == "__main__":
    main()
