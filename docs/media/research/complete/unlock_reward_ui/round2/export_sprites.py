#!/usr/bin/env python3
"""Export modular Apollo-palette pixel-art PNG sprites for the chosen
Round 2 Variant A (Ritual Flip Gilded Altar) directly into
client/Assets/Art/Menu/UnlockSelection/.

Every opaque pixel is strictly in the 46-color Apollo palette (or pure white
for runtime-tinted mask layers).
"""

import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

REPO = Path("/projects/mines-leader")
RESEARCH = REPO / "docs/media/research/complete/unlock_reward_ui"
sys.path.insert(0, str(RESEARCH))
import generate_variants as base  # noqa: E402

C = base.C
BAYER4 = base.BAYER4
OUT = REPO / "client/Assets/Art/Menu/UnlockSelection"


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


def draw_rivet_rgba(d, x, y):
    d.point((x, y), fill=rgba(C["gold_5"]))
    d.point((x + 1, y), fill=rgba(C["gold_4"]))
    d.point((x, y + 1), fill=rgba(C["gold_3"]))
    d.point((x + 1, y + 1), fill=rgba(C["gold_1"]))


def save_backdrop():
    """512x268 obsidian-violet Bayer-dithered altar backdrop with corner filigree & header wings."""
    w, h = 512, 268
    rgb_img = Image.new("RGB", (w, h), C["ink_0"])
    base.dither_vgrad(rgb_img, (0, 0, w, h), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    img = rgb_img.convert("RGBA")
    d = ImageDraw.Draw(img)

    # Gold corner filigree frames
    for fx, fy, dx, dy in [(6, 6, 1, 1), (w - 7, 6, -1, 1), (6, h - 7, 1, -1), (w - 7, h - 7, -1, -1)]:
        d.line([(fx, fy), (fx + dx * 24, fy)], fill=rgba(C["gold_3"]))
        d.line([(fx, fy), (fx, fy + dy * 18)], fill=rgba(C["gold_3"]))
        d.line([(fx + dx * 3, fy + dy * 3), (fx + dx * 14, fy + dy * 3)], fill=rgba(C["gold_2"]))
        d.line([(fx + dx * 3, fy + dy * 3), (fx + dx * 3, fy + dy * 10)], fill=rgba(C["gold_2"]))
        d.point((fx, fy), fill=rgba(C["gold_5"]))

    # Top symmetrical gold wings flanking medallion at (256, 18)
    d.line([(106, 18), (226, 18)], fill=rgba(C["gold_3"]))
    d.line([(128, 20), (222, 20)], fill=rgba(C["gold_2"]))
    d.line([(286, 18), (406, 18)], fill=rgba(C["gold_3"]))
    d.line([(290, 20), (384, 20)], fill=rgba(C["gold_2"]))
    for dx in [-150, 150, -108, 108]:
        rect(d, 256 + dx - 1, 17, 256 + dx + 1, 19, fill=rgba(C["gold_5"]))

    img.save(OUT / "Altar_Backdrop.png")


def save_medallion():
    """26x26 golden Mine-Star Trophy Medallion."""
    s = 26
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, r = 13, 13, 11
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            r2 = dx * dx + dy * dy
            if r2 <= r * r:
                if r2 >= (r - 2) * (r - 2):
                    col = C["gold_5"] if dy < 0 else C["gold_3"]
                elif r2 >= (r - 4) * (r - 4):
                    col = C["gold_1"]
                else:
                    col = C["ink_1"]
                d.point((cx + dx, cy + dy), fill=rgba(col))
    # Mine emblem inside
    for dx, dy in [(-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (-4, 4), (4, 4)]:
        d.point((cx + dx, cy + dy), fill=rgba(C["gold_5"]))
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)]:
        d.point((cx + dx, cy + dy), fill=rgba(C["gold_3"]))
    rect(d, cx - 3, cy - 2, cx + 3, cy + 2, fill=rgba(C["gold_3"]))
    rect(d, cx - 2, cy - 3, cx + 2, cy + 3, fill=rgba(C["gold_3"]))
    rect(d, cx - 1, cy - 1, cx + 1, cy + 1, fill=rgba(C["white"]))
    img.save(OUT / "Altar_Medallion.png")


def save_light_shaft():
    """148x224 pure-white Bayer-dithered vertical cathedral light shaft (tinted by Image.color at runtime)."""
    w, h = 148, 224
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    cx = w // 2
    for y in range(h):
        spread = 36 + int(y * 0.16)
        rx0 = max(0, cx - spread)
        rx1 = min(w - 1, cx + spread)
        xs = np.arange(rx0, rx1 + 1)
        nx = np.abs(xs - cx) / max(1, spread)
        vy = (0.35 + 0.65 * min(1.0, y / 95.0)) * (1.0 - max(0.0, (y - (h - 28)) / 28.0))
        strength = np.clip((1.0 - nx ** 1.7) * vy, 0.0, 1.0)
        thresh = BAYER4[y % 4, xs % 4]
        # Three crisp Bayer-dithered alpha tiers for authentic pixel-art light shaft!
        a = np.zeros_like(xs, dtype=np.uint8)
        m1 = strength > (0.14 + thresh * 0.30)
        m2 = strength > (0.42 + thresh * 0.30)
        m3 = strength > (0.72 + thresh * 0.25)
        a[m1] = 85
        a[m2] = 155
        a[m3] = 225
        arr[y, xs, 0] = 255
        arr[y, xs, 1] = 255
        arr[y, xs, 2] = 255
        arr[y, xs, 3] = a
    Image.fromarray(arr, "RGBA").save(OUT / "Altar_LightShaft.png")


def save_card_front_layers():
    """104x130 obsidian relic card front + tintable group border, gem, name tint, mana badge, and focus highlight."""
    w, h = 104, 130

    # 1. Base obsidian card body
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bevel_rgba(d, 0, 0, w - 1, h - 1, rgba(C["ink_1"]), rgba(C["ink_4"]), rgba(C["ink_0"]))
    # Top gold crown cap
    rect(d, w // 2 - 12, 0, w // 2 + 12, 3, fill=rgba(C["gold_4"]))
    # Art viewport bezel around 64x42 icon (x=20..83, y=10..51)
    ax, ay = (w - 64) // 2, 10
    rect(d, ax - 2, ay - 2, ax + 65, ay + 43, fill=rgba(C["ink_0"]), outline=rgba(C["ink_4"]))
    # Description dark inset (y=79..123)
    rect(d, 5, 79, w - 6, h - 6, fill=rgba(C["ink_0"]), outline=rgba(C["ink_3"]))
    img.save(OUT / "Altar_CardFront.png")

    # 2. Tintable group inner border + banner rules (white mask)
    gb = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gb)
    rect(gd, 2, 2, w - 3, h - 3, outline=(255, 255, 255, 255))
    gd.line([(4, 58), (w - 5, 58)], fill=(255, 255, 255, 255))
    gd.line([(4, 75), (w - 5, 75)], fill=(255, 255, 255, 210))
    gb.save(OUT / "Altar_CardFrontGroup.png")

    # 3. Tintable top center gem (white mask)
    gem = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gemd = ImageDraw.Draw(gem)
    rect(gemd, w // 2 - 3, 1, w // 2 + 3, 2, fill=(255, 255, 255, 255))
    gem.save(OUT / "Altar_CardFrontGem.png")

    # 4. Tintable name banner fill (96x18 white)
    nb = Image.new("RGBA", (96, 18), (255, 255, 255, 255))
    nb.save(OUT / "Altar_CardNameTint.png")

    # 5. Mana badge (15x16 sapphire & gold bevel box)
    mb = Image.new("RGBA", (15, 16), (0, 0, 0, 0))
    mbd = ImageDraw.Draw(mb)
    bevel_rgba(mbd, 1, 1, 13, 14, rgba(C["blue_1"]), rgba(C["blue_4"]), rgba(C["blue_0"]), outer=rgba(C["ink_0"]))
    mb.save(OUT / "Altar_ManaBadge.png")

    # 6. Focus highlight frame (108x134: outer tintable glow + inner gold border + art gold bezel)
    hi = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))
    hid = ImageDraw.Draw(hi)
    # Outer white pixel ring (tinted to card highlight color)
    rect(hid, 0, 0, w + 3, h + 3, outline=(255, 255, 255, 255))
    # Inner bright gold ring
    rect(hid, 1, 1, w + 2, h + 2, outline=rgba(C["gold_5"]))
    rect(hid, 2, 2, w + 1, h + 1, outline=rgba(C["gold_4"]))
    # Art gold frame highlight
    rect(hid, ax, ay, ax + 67, ay + 45, outline=rgba(C["gold_3"]))
    # Banner gold top/bottom highlight
    hid.line([(6, 60), (w - 3, 60)], fill=rgba(C["gold_4"]))
    hid.line([(6, 77), (w - 3, 77)], fill=rgba(C["gold_2"]))
    hi.save(OUT / "Altar_CardFrontHighlight.png")


def save_card_back_layers():
    """104x130 sealed relic card back: base obsidian+gold + tintable group pattern/mine."""
    w, h = 104, 130

    # Base layer (fixed gold/obsidian structure)
    base_im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base_im)
    rect(bd, 0, 0, w - 1, h - 1, fill=rgba(C["ink_1"]), outline=rgba(C["ink_0"]))
    rect(bd, 3, 3, w - 4, h - 4, outline=rgba(C["gold_3"]))
    rect(bd, 5, 5, w - 6, h - 6, fill=rgba(C["ink_1"]))

    # Corner gold rivets
    for rx, ry in [(7, 7), (w - 9, 7), (7, h - 9), (w - 9, h - 9)]:
        draw_rivet_rgba(bd, rx, ry)

    # Central golden ring (r=22) + dark core
    cx, cy = w // 2, h // 2 - 4
    for dy in range(-22, 23):
        for dx in range(-22, 23):
            r2 = dx * dx + dy * dy
            if 360 <= r2 <= 484:
                col = C["gold_5"] if dy < 0 else C["gold_3"]
                bd.point((cx + dx, cy + dy), fill=rgba(col))
            elif r2 < 360:
                bd.point((cx + dx, cy + dy), fill=rgba(C["ink_0"]))

    # Gold spikes & core of mine crest inside ring
    for dx, dy in [(-12, 0), (12, 0), (0, -12), (0, 12), (-9, -9), (9, -9), (-9, 9), (9, 9)]:
        rect(bd, cx + dx - 1, cy + dy - 1, cx + dx + 1, cy + dy + 1, fill=rgba(C["gold_5"]))
    rect(bd, cx - 3, cy - 3, cx + 3, cy + 3, fill=rgba(C["ink_0"]))
    rect(bd, cx - 2, cy - 2, cx + 2, cy + 2, fill=rgba(C["gold_4"]))
    rect(bd, cx - 1, cy - 1, cx + 1, cy + 1, fill=rgba(C["white"]))

    # Bottom sealed banner frame for "CLICK TO REVEAL"
    by = h - 22
    rect(bd, 12, by, w - 13, by + 13, fill=rgba(C["ink_2"]), outline=rgba(C["gold_4"]))
    base_im.save(OUT / "Altar_CardBack.png")

    # Tintable layer (white mask tinted to CardGroup primary color at runtime!)
    tint_im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tint_im)
    # Outer bevel rim + inner frame
    rect(td, 1, 1, w - 2, h - 2, outline=(255, 255, 255, 240))
    rect(td, 5, 5, w - 6, h - 6, outline=(255, 255, 255, 220))
    # Quilted diamond pattern
    for py in range(9, h - 24, 8):
        for px in range(9, w - 8, 8):
            if (px - cx) ** 2 + (py - cy) ** 2 < 24 * 24:
                continue
            td.point((px, py - 2), fill=(255, 255, 255, 110))
            td.point((px - 2, py), fill=(255, 255, 255, 110))
            td.point((px + 2, py), fill=(255, 255, 255, 110))
            td.point((px, py + 2), fill=(255, 255, 255, 110))
    # Tinted mine body & inner spikes inside ring
    for dx, dy in [(-9, 0), (9, 0), (0, -9), (0, 9), (-7, -7), (7, -7), (-7, 7), (7, 7)]:
        rect(td, cx + dx - 1, cy + dy - 1, cx + dx + 1, cy + dy + 1, fill=(255, 255, 255, 255))
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            r2 = dx * dx + dy * dy
            if 10 <= r2 <= 64:
                alpha = 255 if dx + dy < -2 else (220 if r2 <= 49 else 160)
                td.point((cx + dx, cy + dy), fill=(255, 255, 255, alpha))
    # Subtle fill tint inside reveal pill
    rect(td, 13, by + 1, w - 14, by + 12, fill=(255, 255, 255, 80))
    tint_im.save(OUT / "Altar_CardBackTint.png")


def save_pedestal_layers():
    """114x34 carved stone pedestal + top glow bar + engraved plate."""
    w, h = 114, 34
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Upper lip
    bevel_rgba(d, 4, 3, w - 5, 9, rgba(C["ink_3"]), rgba(C["ink_5"]), rgba(C["ink_1"]), outer=rgba(C["ink_0"]))
    # Middle block
    bevel_rgba(d, 10, 10, w - 11, 25, rgba(C["ink_2"]), rgba(C["ink_4"]), rgba(C["ink_0"]), outer=rgba(C["ink_0"]))
    # Wide base step
    bevel_rgba(d, 1, 26, w - 2, 32, rgba(C["ink_3"]), rgba(C["ink_4"]), rgba(C["ink_0"]), outer=rgba(C["ink_0"]))
    img.save(OUT / "Altar_Pedestal.png")

    # Focused golden top highlight trim for pedestal
    trim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(trim)
    td.line([(4, 3), (w - 5, 3)], fill=rgba(C["gold_4"]))
    td.line([(1, 26), (w - 2, 26)], fill=rgba(C["gold_3"]))
    trim.save(OUT / "Altar_PedestalGoldTrim.png")

    # Top glowing energy strip (96x4 white mask tinted to group color)
    gl = Image.new("RGBA", (96, 4), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gl)
    rect(gd, 0, 0, 95, 3, fill=(255, 255, 255, 200))
    rect(gd, 12, 1, 83, 2, fill=(255, 255, 255, 255))
    gl.save(OUT / "Altar_PedestalGlow.png")

    # Engraved front plate (72x12: dark obsidian fill baked into pedestal, crisp white 1px border tinted at runtime)
    pl = Image.new("RGBA", (72, 12), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pl)
    rect(pd, 1, 1, 70, 10, fill=(24, 20, 32, 235))
    rect(pd, 0, 0, 71, 11, outline=(255, 255, 255, 255))
    pl.save(OUT / "Altar_PedestalPlate.png")


def save_ui_accents():
    """Chevron, Claim badge, Reveal All button, and 5x5 pixel spark."""
    # 1. Golden downward chevron (14x9)
    ch = Image.new("RGBA", (14, 9), (0, 0, 0, 0))
    cd = ImageDraw.Draw(ch)
    cd.polygon([(1, 2), (12, 2), (7, 8), (6, 8)], fill=rgba(C["gold_5"]))
    cd.line([(1, 1), (12, 1)], fill=rgba(C["white"]))
    cd.line([(0, 2), (6, 8)], fill=rgba(C["ink_0"]))
    cd.line([(13, 2), (7, 8)], fill=rgba(C["ink_0"]))
    ch.save(OUT / "Altar_Chevron.png")

    # 2. Crimson-and-gold CLICK TO CLAIM badge (80x16)
    cb = Image.new("RGBA", (80, 16), (0, 0, 0, 0))
    cbd = ImageDraw.Draw(cb)
    bevel_rgba(cbd, 1, 1, 78, 14, rgba(C["red_3"]), rgba(C["gold_5"]), rgba(C["red_1"]), outer=rgba(C["ink_0"]))
    cb.save(OUT / "Altar_ClaimBadge.png")

    # 3. Sapphire REVEAL ALL button (104x18)
    rb = Image.new("RGBA", (104, 18), (0, 0, 0, 0))
    rbd = ImageDraw.Draw(rb)
    bevel_rgba(rbd, 1, 1, 102, 16, rgba(C["blue_0"]), rgba(C["blue_3"]), rgba(C["ink_0"]), outer=rgba(C["ink_0"]))
    rb.save(OUT / "Altar_RevealAllButton.png")

    # 4. Crisp 5x5 4-point pixel spark (white, tinted at runtime)
    sp = Image.new("RGBA", (5, 5), (0, 0, 0, 0))
    spd = ImageDraw.Draw(sp)
    spd.point((2, 2), fill=(255, 255, 255, 255))
    for px, py in [(1, 2), (3, 2), (2, 1), (2, 3)]:
        spd.point((px, py), fill=(255, 255, 255, 190))
    for px, py in [(0, 2), (4, 2), (2, 0), (2, 4)]:
        spd.point((px, py), fill=(255, 255, 255, 95))
    sp.save(OUT / "Altar_Spark.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    save_backdrop()
    save_medallion()
    save_light_shaft()
    save_card_front_layers()
    save_card_back_layers()
    save_pedestal_layers()
    save_ui_accents()
    files = sorted(OUT.glob("*.png"))
    print(f"Exported {len(files)} sprites to {OUT}:")
    for f in files:
        im = Image.open(f)
        print(f"  {f.name}: {im.size}")


if __name__ == "__main__":
    main()
