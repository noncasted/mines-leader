#!/usr/bin/env python3
"""Export modular Apollo-palette pixel-art PNG sprites for Round 2 Variant D
(Altar Tablets + Claim Next) into client/Assets/Art/Menu/UnlockTiles/.
"""

import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

REPO = Path("/projects/mines-leader")
R1_REWARD = REPO / "docs/media/research/complete/unlock_reward_ui"
OUT = REPO / "client/Assets/Art/Menu/UnlockTiles"

spec = importlib.util.spec_from_file_location("r1_reward", str(R1_REWARD / "generate_variants.py"))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)

C = base.C
BAYER4 = base.BAYER4


def rgba(rgb, a=255):
    return (rgb[0], rgb[1], rgb[2], a)


def rect(d, x0, y0, x1, y1, fill=None, outline=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def bevel_rgba(d, x0, y0, x1, y1, fill, hi, lo, outer=None):
    if outer is not None:
        d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], outline=outer)
    d.rectangle([x0, y0, x1, y1], fill=fill)
    d.line([(x0, y0), (x1, y0)], fill=hi)
    d.line([(x0, y0), (x0, y1)], fill=hi)
    d.line([(x0, y1), (x1, y1)], fill=lo)
    d.line([(x1, y0), (x1, y1)], fill=lo)


def draw_filigree_corners(d, w, h, col):
    for fx, fy, dx, dy in [(2, 2, 1, 1), (w - 3, 2, -1, 1), (2, h - 3, 1, -1), (w - 3, h - 3, -1, -1)]:
        d.line([(fx, fy), (fx + dx * 6, fy)], fill=rgba(col))
        d.line([(fx, fy), (fx, fy + dy * 5)], fill=rgba(col))


def save_tab_backdrop():
    w, h = 512, 268
    rgb = Image.new("RGB", (w, h), C["ink_0"])
    base.dither_vgrad(rgb, (0, 0, w, h), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    rgb.convert("RGBA").save(OUT / "Altar_TabBackdrop.png")


def save_header_and_buttons():
    # Header bar (488 x 24)
    w, h = 488, 24
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bevel_rgba(d, 1, 1, w - 2, h - 2, rgba(C["ink_1"]), rgba(C["gold_3"]), rgba(C["ink_0"]), outer=rgba(C["ink_0"]))
    im.save(OUT / "Altar_HeaderBar.png")

    # Claim Next button (108 x 16)
    w, h = 108, 16
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bevel_rgba(d, 1, 1, w - 2, h - 2, rgba(C["red_3"]), rgba(C["gold_5"]), rgba(C["red_1"]), outer=rgba(C["ink_0"]))
    im.save(OUT / "Altar_ClaimNextButton.png")

    # Unveil button on Ready tablets (66 x 28)
    w, h = 66, 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bevel_rgba(d, 1, 1, w - 2, h - 2, rgba(C["red_3"]), rgba(C["gold_5"]), rgba(C["red_1"]), outer=rgba(C["ink_0"]))
    rect(d, 3, 3, w - 4, h - 4, outline=rgba(C["red_4"]))
    im.save(OUT / "Altar_UnveilButton.png")


def save_tablets():
    w, h = 238, 72

    # 1. Active obsidian tablet
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bevel_rgba(d, 1, 1, w - 2, h - 2, rgba(C["ink_1"]), rgba(C["ink_4"]), rgba(C["ink_0"]), outer=rgba(C["ink_0"]))
    draw_filigree_corners(d, w, h, C["gold_2"])
    d.line([(10, 22), (w - 11, 22)], fill=rgba(C["ink_3"]))
    im.save(OUT / "Altar_Tablet_Active.png")

    # 2. Subtle tintable top-left Bayer radial glow overlay for Active tablets (white + alpha)
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - 34.0) / 92.0) ** 2 + ((yy - 18.0) / 44.0) ** 2)
    strength = np.clip(1.0 - dist, 0.0, 1.0)
    thresh = BAYER4[yy % 4, xx % 4]
    mask = (strength > (0.18 + thresh * 0.65)) & (xx >= 3) & (xx <= w - 4) & (yy >= 3) & (yy <= h - 4)
    arr[mask] = (255, 255, 255, 160)
    Image.fromarray(arr, "RGBA").save(OUT / "Altar_Tablet_GlowOverlay.png")

    # 3. Ready crimson-gold glowing tablet
    rgb = Image.new("RGB", (w, h), C["ink_1"])
    base.dither_radial(rgb, (2, 2, w - 2, h - 2), w - 44, 40, 120, 48, [C["red_2"], C["red_1"], C["gold_0"], C["ink_1"]])
    im = rgb.convert("RGBA")
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, w - 1, h - 1, outline=rgba(C["gold_5"]))
    d.line([(1, 1), (w - 2, 1)], fill=rgba(C["gold_4"]))
    d.line([(1, 1), (1, h - 2)], fill=rgba(C["gold_4"]))
    d.line([(1, h - 2), (w - 2, h - 2)], fill=rgba(C["ink_0"]))
    d.line([(w - 2, 1), (w - 2, h - 2)], fill=rgba(C["ink_0"]))
    draw_filigree_corners(d, w, h, C["gold_5"])
    d.line([(10, 22), (w - 11, 22)], fill=rgba(C["gold_3"]))
    im.save(OUT / "Altar_Tablet_Ready.png")

    # 4. Mastered 5/5 emerald-gold glowing tablet
    rgb = Image.new("RGB", (w, h), C["ink_1"])
    base.dither_radial(rgb, (2, 2, w - 2, h - 2), w // 2, h // 2, 130, 50, [C["green_1"], C["green_0"], C["ink_1"]])
    im = rgb.convert("RGBA")
    d = ImageDraw.Draw(im)
    bevel_rgba(d, 1, 1, w - 2, h - 2, None, rgba(C["gold_3"]), rgba(C["ink_0"]), outer=rgba(C["ink_0"]))
    draw_filigree_corners(d, w, h, C["gold_4"])
    d.line([(10, 22), (w - 11, 22)], fill=rgba(C["gold_3"]))
    im.save(OUT / "Altar_Tablet_Mastered.png")


def save_parts():
    # Mini sealed relic card (20 x 26)
    w, h = 20, 26
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, w - 1, h - 1, outline=rgba(C["gold_5"]))
    bevel_rgba(d, 1, 1, w - 2, h - 2, rgba(C["ink_1"]), rgba(C["gold_4"]), rgba(C["gold_2"]))
    cx, cy = w // 2, h // 2
    rect(d, cx - 3, cy - 3, cx + 3, cy + 3, fill=rgba(C["gold_3"]), outline=rgba(C["gold_5"]))
    rect(d, cx - 1, cy - 1, cx + 1, cy + 1, fill=rgba(C["white"]))
    im.save(OUT / "Altar_MiniSealedCard.png")

    # Diamond rune pip (9 x 9, white fill for runtime tinting + dark outline)
    s = 9
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(4, 0), (8, 4), (4, 8), (0, 4)], fill=(255, 255, 255, 255), outline=rgba(C["ink_0"]))
    im.save(OUT / "Altar_DiamondPip.png")

    # Diamond pip bright core + outer white rim for Ready pip (9 x 9)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(4, 0), (8, 4), (4, 8), (0, 4)], outline=rgba(C["white"]))
    d.point((4, 4), fill=rgba(C["white"]))
    im.save(OUT / "Altar_DiamondPipHighlight.png")

    # Progress bar background (134 x 8) & fill (132 x 6)
    im = Image.new("RGBA", (134, 8), rgba(C["ink_0"]))
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, 133, 7, fill=rgba(C["ink_0"]), outline=rgba(C["ink_3"]))
    im.save(OUT / "Altar_ProgressBg.png")

    im = Image.new("RGBA", (132, 6), rgba(C["gold_3"]))
    d = ImageDraw.Draw(im)
    d.line([(0, 0), (131, 0)], fill=rgba(C["gold_5"]))
    d.line([(0, 1), (131, 1)], fill=rgba(C["gold_4"]))
    d.line([(0, 5), (131, 5)], fill=rgba(C["gold_2"]))
    im.save(OUT / "Altar_ProgressFill.png")

    # Earned card slot border frame (24 x 18, white 1px border tinted by CardGroup)
    im = Image.new("RGBA", (24, 18), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rect(d, 0, 0, 23, 17, fill=rgba(C["ink_0"]), outline=(255, 255, 255, 255))
    im.save(OUT / "Altar_EarnedSlotFrame.png")

    # Checkmark (7 x 5)
    im = Image.new("RGBA", (7, 5), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(0, 2), (2, 4)], fill=rgba(C["green_4"]))
    d.line([(2, 4), (6, 0)], fill=rgba(C["green_4"]))
    im.save(OUT / "Altar_Checkmark.png")


def save_glyphs():
    """11x11 crisp pixel series glyphs (white/light-shaded so Image.color tints each series!)."""
    w = 11
    c = w // 2

    def make(fn, name):
        im = Image.new("RGBA", (w, w), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        fn(d)
        im.save(OUT / f"Altar_Glyph_{name}.png")

    # Crown
    def g_crown(d):
        d.polygon([(1, 8), (1, 3), (4, 6), (5, 2), (6, 6), (9, 3), (9, 8)], fill=(235, 235, 235, 255))
        d.line([(1, 8), (9, 8)], fill=(180, 180, 180, 255))
        for p in [(1, 3), (5, 2), (9, 3)]:
            d.point(p, fill=(255, 255, 255, 255))

    # Flag
    def g_flag(d):
        d.line([(3, 1), (3, 9)], fill=(220, 220, 220, 255))
        d.polygon([(4, 1), (9, 3), (4, 5)], fill=(255, 255, 255, 255))
        d.line([(1, 9), (5, 9)], fill=(170, 170, 170, 255))

    # Mine
    def g_mine(d):
        for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)]:
            d.point((c + dx, c + dy), fill=(255, 255, 255, 255))
        rect(d, c - 2, c - 2, c + 2, c + 2, fill=(220, 220, 220, 255))
        rect(d, c - 1, c - 1, c + 1, c + 1, fill=(255, 255, 255, 255))

    # Shovel
    def g_shovel(d):
        d.line([(2, 8), (8, 2)], fill=(200, 200, 200, 255))
        rect(d, 1, 6, 4, 9, fill=(255, 255, 255, 255))
        rect(d, 7, 1, 9, 3, fill=(255, 255, 255, 255))

    # Card
    def g_card(d):
        rect(d, 2, 1, 8, 9, fill=(220, 220, 220, 255), outline=(255, 255, 255, 255))
        rect(d, 4, 3, 6, 6, fill=(40, 40, 40, 200))
        d.point((5, 4), fill=(255, 255, 255, 255))

    # Shield
    def g_shield(d):
        d.polygon([(2, 1), (8, 1), (8, 6), (5, 9), (2, 6)], fill=(225, 225, 225, 255), outline=(255, 255, 255, 255))
        d.line([(5, 2), (5, 8)], fill=(255, 255, 255, 255))

    # Mana / Star
    def g_mana(d):
        d.polygon([(5, 1), (8, 5), (5, 9), (2, 5)], fill=(225, 225, 225, 255), outline=(255, 255, 255, 255))
        rect(d, 4, 4, 6, 6, fill=(255, 255, 255, 255))

    make(g_crown, "Crown")
    make(g_flag, "Flag")
    make(g_mine, "Mine")
    make(g_shovel, "Shovel")
    make(g_card, "Card")
    make(g_shield, "Shield")
    make(g_mana, "Mana")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    save_tab_backdrop()
    save_header_and_buttons()
    save_tablets()
    save_parts()
    save_glyphs()
    files = sorted(OUT.glob("*.png"))
    print(f"Exported {len(files)} sprites to {OUT}:")
    for f in files:
        im = Image.open(f)
        print(f"  {f.name}: {im.size}")


if __name__ == "__main__":
    main()
