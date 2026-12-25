#!/usr/bin/env python3
"""Generate 4 radically different 512x288 Apollo-palette pixel-art UI mockups
for the Unlocks card-reward selection window (MenuUnlockSelection).

Outputs:
  A_tavern_draft.png   - Warm oak & felt tabletop fan with candlelight
  B_arsenal_crate.png  - Tactical steel supply crate (master-detail inspector)
  C_gilded_altar.png   - Obsidian ceremonial shrine with group-colored light shafts
  D_dossier_drawer.png - Light parchment slide-up drawer anchored to Unlocks grid
"""

import math
import os
import struct
import zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
OUT_DIR = REPO / "docs/media/research/complete/unlock_reward_ui"
FONT_DIR = REPO / "client/Assets/Art/Fonts"
ICON_DIR = REPO / "client/Assets/Art/Cards/Icons"
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"

W, H = 512, 288

# Exact 46-color Apollo palette (from apollo.txt / apollo.colors)
HEX_PALETTE = [line.strip() for line in APOLLO_TXT.read_text().splitlines() if line.strip()]


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGB = [hex_rgb(h) for h in HEX_PALETTE]
PALETTE_SET = set(PALETTE_RGB)
PALETTE_ARR = np.array(PALETTE_RGB, dtype=np.int32)

# Named Apollo palette tokens for clarity & strict compliance
C = {
    # Blues
    "blue_0": hex_rgb("#172038"),
    "blue_1": hex_rgb("#253a5e"),
    "blue_2": hex_rgb("#3c5e8b"),
    "blue_3": hex_rgb("#4f8fba"),
    "blue_4": hex_rgb("#73bed3"),
    "blue_5": hex_rgb("#a4dddb"),
    # Greens
    "green_0": hex_rgb("#19332d"),
    "green_1": hex_rgb("#25562e"),
    "green_2": hex_rgb("#468232"),
    "green_3": hex_rgb("#75a743"),
    "green_4": hex_rgb("#a8ca58"),
    "green_5": hex_rgb("#d0da91"),
    # Wood / Parchment
    "wood_0": hex_rgb("#4d2b32"),
    "wood_1": hex_rgb("#7a4841"),
    "wood_2": hex_rgb("#ad7757"),
    "wood_3": hex_rgb("#c09473"),
    "wood_4": hex_rgb("#d7b594"),
    "wood_5": hex_rgb("#e7d5b3"),
    # Amber / Brass / Gold
    "gold_0": hex_rgb("#341c27"),
    "gold_1": hex_rgb("#602c2c"),
    "gold_2": hex_rgb("#884b2b"),
    "gold_3": hex_rgb("#be772b"),
    "gold_4": hex_rgb("#de9e41"),
    "gold_5": hex_rgb("#e8c170"),
    # Crimson / Fire
    "red_0": hex_rgb("#241527"),
    "red_1": hex_rgb("#411d31"),
    "red_2": hex_rgb("#752438"),
    "red_3": hex_rgb("#a53030"),
    "red_4": hex_rgb("#cf573c"),
    "red_5": hex_rgb("#da863e"),
    # Violet / Purple
    "purp_0": hex_rgb("#1e1d39"),
    "purp_1": hex_rgb("#402751"),
    "purp_2": hex_rgb("#7a367b"),
    "purp_3": hex_rgb("#a23e8c"),
    "purp_4": hex_rgb("#c65197"),
    "purp_5": hex_rgb("#df84a5"),
    # Slate / Neutrals
    "ink_0": hex_rgb("#090a14"),
    "ink_1": hex_rgb("#10141f"),
    "ink_2": hex_rgb("#151d28"),
    "ink_3": hex_rgb("#202e37"),
    "ink_4": hex_rgb("#394a50"),
    "ink_5": hex_rgb("#577277"),
    "gray_0": hex_rgb("#819796"),
    "gray_1": hex_rgb("#a8b5b2"),
    "gray_2": hex_rgb("#c7cfcc"),
    "white": hex_rgb("#ebede9"),
}

# Bayer 4x4 threshold matrix (0..15)
BAYER4 = np.array(
    [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ],
    dtype=np.float32,
) / 16.0

# Fonts
F_ITHACA_16 = ImageFont.truetype(str(FONT_DIR / "Ithaca-LVB75.ttf"), 16)
F_ITHACA_24 = ImageFont.truetype(str(FONT_DIR / "Ithaca-LVB75.ttf"), 24)
F_M5X7_16 = ImageFont.truetype(str(FONT_DIR / "m5x7.ttf"), 16)
F_TINY5_8 = ImageFont.truetype(str(FONT_DIR / "Tiny5-Regular.ttf"), 8)
F_M3X6_16 = ImageFont.truetype(str(FONT_DIR / "m3x6.ttf"), 16)


def quantize_to_apollo(img: Image.Image) -> Image.Image:
    """Snap every pixel of an RGB/RGBA image to the nearest Apollo palette color."""
    has_alpha = img.mode == "RGBA"
    arr = np.array(img)
    rgb = arr[..., :3].astype(np.int32)
    flat = rgb.reshape(-1, 3)
    # Squared Euclidean distance (int32 prevents overflow: 255^2 * 3 = 195075)
    dists = ((flat[:, None, :] - PALETTE_ARR[None, :, :]) ** 2).sum(axis=2)
    idx = np.argmin(dists, axis=1)
    mapped = PALETTE_ARR[idx].astype(np.uint8).reshape(rgb.shape)
    if has_alpha:
        out = np.dstack([mapped, arr[..., 3]])
        return Image.fromarray(out, "RGBA")
    return Image.fromarray(mapped, "RGB")


def verify_apollo(img: Image.Image, label: str) -> None:
    arr = np.array(img.convert("RGB")).reshape(-1, 3)
    uniq = set(map(tuple, np.unique(arr, axis=0)))
    bad = uniq - PALETTE_SET
    if bad:
        raise AssertionError(f"{label} has {len(bad)} non-Apollo colors: {list(bad)[:5]}")


def load_aseprite_icon(path: Path) -> Image.Image:
    """Load first frame of an Aseprite file and crop to non-transparent bbox."""
    data = path.read_bytes()
    _, magic, _, w, h, bpp = struct.unpack_from("<IHHHHH", data, 0)
    assert magic == 0xA5E0
    palette = [(0, 0, 0, 0)] * 256
    layers, cels = [], []
    pos = 128
    _, _, old_chunks, _, _, new_chunks = struct.unpack_from("<IHHH2sI", data, pos)
    nchunks = new_chunks if new_chunks else old_chunks
    pos += 16
    for _ in range(nchunks):
        csize, ctype = struct.unpack_from("<IH", data, pos)
        cdata = data[pos + 6 : pos + csize]
        pos += csize
        if ctype == 0x2004:
            flags = struct.unpack_from("<H", cdata, 0)[0]
            layers.append(flags)
        elif ctype == 0x2019:
            _, first, last = struct.unpack_from("<III", cdata, 0)
            ppos = 20
            for idx in range(first, last + 1):
                eflags, r, g, b, a = struct.unpack_from("<HBBBB", cdata, ppos)
                ppos += 6
                if eflags & 1:
                    ppos += 2 + struct.unpack_from("<H", cdata, ppos)[0]
                palette[idx] = (r, g, b, a)
        elif ctype == 0x2005:
            lidx, x, y, _, ctype2 = struct.unpack_from("<HhhBH", cdata, 0)
            if ctype2 in (0, 2):
                cw, ch = struct.unpack_from("<HH", cdata, 16)
                raw = cdata[20:] if ctype2 == 0 else zlib.decompress(cdata[20:])
                if bpp == 32:
                    im = Image.frombytes("RGBA", (cw, ch), raw)
                elif bpp == 8:
                    rgba = bytearray()
                    for b in raw:
                        rgba.extend(palette[b])
                    im = Image.frombytes("RGBA", (cw, ch), bytes(rgba))
                else:
                    continue
                cels.append((lidx, x, y, im))
    comp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for lidx, x, y, im in cels:
        if layers[lidx] & 1:
            comp.alpha_composite(im, (x, y))
    bb = comp.getbbox()
    if bb:
        comp = comp.crop(bb)
    return quantize_to_apollo(comp)


def get_card_icon_64x42(name: str) -> Image.Image:
    im = load_aseprite_icon(ICON_DIR / f"{name}.aseprite")
    if im.size == (64, 42):
        return im
    # Integer 2x upscale for 32x21 or 31x21 icons
    im2 = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
    canvas = Image.new("RGBA", (64, 42), C["ink_0"] + (255,))
    ox = (64 - im2.width) // 2
    oy = (42 - im2.height) // 2
    canvas.alpha_composite(im2, (ox, oy))
    return canvas


# Sample real cards offered by the achievement reward
CARDS = [
    {
        "id": "Excavator",
        "name": "Excavator",
        "group": "SCOUT",
        "mana": "2",
        "desc": "Clears a cross, flagging mines",
        "target": "YOUR FIELD",
        "tag": "CROSS + FLAG",
        "color": C["gold_3"],
        "hi": C["gold_5"],
        "dark": C["gold_1"],
        "deep": C["gold_0"],
    },
    {
        "id": "ChainReaction",
        "name": "Chain Reaction",
        "group": "ATTACK",
        "mana": "3",
        "desc": "Chains through 3 mines, planting more",
        "target": "ENEMY FIELD",
        "tag": "CHAIN x3",
        "color": C["red_3"],
        "hi": C["red_5"],
        "dark": C["red_2"],
        "deep": C["red_1"],
    },
    {
        "id": "Shield",
        "name": "Shield",
        "group": "DEFENSE",
        "mana": "2",
        "desc": "Blocks the next mine hit",
        "target": "SELF BUFF",
        "tag": "ABSORB 1",
        "color": C["blue_2"],
        "hi": C["blue_4"],
        "dark": C["blue_1"],
        "deep": C["blue_0"],
    },
]


# ---------------------------------------------------------------------------
# Crisp pixel drawing helpers
# ---------------------------------------------------------------------------

def mk_draw(img: Image.Image) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    return d


def text_size(d: ImageDraw.ImageDraw, txt: str, font) -> tuple[int, int]:
    bb = d.textbbox((0, 0), txt, font=font)
    return bb[2] - bb[0], bb[3] - bb[1]


def draw_text(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    txt: str,
    font,
    fill,
    shadow=None,
    align: str = "left",
    w: int = 0,
):
    bb = d.textbbox((0, 0), txt, font=font)
    tw = bb[2] - bb[0]
    ox = x - bb[0]
    if align == "center":
        ox = x + (w - tw) // 2 - bb[0]
    elif align == "right":
        ox = x + w - tw - bb[0]
    oy = y - bb[1]
    if shadow is not None:
        d.text((ox, oy + 1), txt, font=font, fill=shadow)
    d.text((ox, oy), txt, font=font, fill=fill)


def wrap_lines(d: ImageDraw.ImageDraw, txt: str, font, max_w: int) -> list[str]:
    words = txt.split()
    lines, cur = [], ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if text_size(d, cand, font)[0] <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    txt: str,
    font,
    fill,
    line_h: int = 10,
    shadow=None,
    align: str = "center",
):
    lines = wrap_lines(d, txt, font, w)
    for i, ln in enumerate(lines):
        draw_text(d, x, y + i * line_h, ln, font, fill, shadow=shadow, align=align, w=w)
    return len(lines)


def dither_fill_rect(img: Image.Image, box: tuple[int, int, int, int], c0, c1, ratio: float):
    """Fill rectangle with 4x4 Bayer dither mix of c0 and c1."""
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(img.width, x1), min(img.height, y1)
    if x1 <= x0 or y1 <= y0:
        return
    arr = np.array(img)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    mask = BAYER4[yy % 4, xx % 4] < ratio
    region = arr[y0:y1, x0:x1]
    region[mask] = c1
    region[~mask] = c0
    img.paste(Image.fromarray(region, img.mode), (x0, y0))


def dither_vgrad(img: Image.Image, box: tuple[int, int, int, int], stops: list[tuple[int, int, int]]):
    """Vertical Bayer-dithered multi-stop gradient inside box."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    arr = np.array(img)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    t = (yy - y0) / max(1, h - 1) * (len(stops) - 1)
    i0 = np.clip(np.floor(t).astype(int), 0, len(stops) - 2)
    frac = t - i0
    thresh = BAYER4[yy % 4, xx % 4]
    pick = np.where(frac > thresh, i0 + 1, i0)
    stop_arr = np.array(stops, dtype=np.uint8)
    arr[y0:y1, x0:x1] = stop_arr[pick]
    img.paste(Image.fromarray(arr[y0:y1, x0:x1], "RGB"), (x0, y0))


def dither_radial(
    img: Image.Image,
    box: tuple[int, int, int, int],
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    stops: list[tuple[int, int, int]],
):
    """Radial Bayer-dithered gradient from center (stops[0]) to outer (stops[-1])."""
    x0, y0, x1, y1 = box
    arr = np.array(img)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    dist = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    t = np.clip(dist, 0.0, 1.0) * (len(stops) - 1)
    i0 = np.clip(np.floor(t).astype(int), 0, len(stops) - 2)
    frac = t - i0
    thresh = BAYER4[yy % 4, xx % 4]
    pick = np.where(frac > thresh, i0 + 1, i0)
    stop_arr = np.array(stops, dtype=np.uint8)
    arr[y0:y1, x0:x1] = stop_arr[pick]
    img.paste(Image.fromarray(arr[y0:y1, x0:x1], "RGB"), (x0, y0))


def rect(d: ImageDraw.ImageDraw, x0, y0, x1, y1, fill=None, outline=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def bevel_box(d, x0, y0, x1, y1, fill, hi, lo, outer=None):
    if outer is not None:
        d.rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], outline=outer)
    d.rectangle([x0, y0, x1, y1], fill=fill)
    d.line([(x0, y0), (x1, y0)], fill=hi)
    d.line([(x0, y0), (x0, y1)], fill=hi)
    d.line([(x0, y1), (x1, y1)], fill=lo)
    d.line([(x1, y0), (x1, y1)], fill=lo)


def draw_rivet(d, x, y, hi=None, lo=None):
    hi = hi or C["gold_5"]
    lo = lo or C["gold_1"]
    d.point((x, y), fill=hi)
    d.point((x + 1, y), fill=C["gold_4"])
    d.point((x, y + 1), fill=C["gold_3"])
    d.point((x + 1, y + 1), fill=lo)


def draw_steel_bolt(d, x, y):
    d.rectangle([x, y, x + 2, y + 2], fill=C["ink_4"])
    d.point((x, y), fill=C["gray_1"])
    d.point((x + 1, y), fill=C["gray_0"])
    d.point((x + 2, y + 2), fill=C["ink_1"])
    d.point((x + 1, y + 1), fill=C["ink_2"])


def draw_padlock(d, x, y, color=None):
    c = color or C["ink_5"]
    # Shackle
    d.line([(x + 2, y), (x + 4, y)], fill=c)
    d.line([(x + 1, y + 1), (x + 1, y + 3)], fill=c)
    d.line([(x + 5, y + 1), (x + 5, y + 3)], fill=c)
    # Body
    d.rectangle([x, y + 4, x + 6, y + 8], fill=c, outline=C["ink_0"])
    d.point((x + 3, y + 6), fill=C["ink_0"])


def draw_mine_emblem(d, cx, cy, body_c, hi_c, glow_c):
    """Crisp 11x11 pixel-art naval mine emblem centered at (cx, cy)."""
    # Spikes
    for dx, dy in [(-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, -4), (-4, 4), (4, 4)]:
        d.point((cx + dx, cy + dy), fill=hi_c)
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)]:
        d.point((cx + dx, cy + dy), fill=body_c)
    # Core circle
    d.rectangle([cx - 3, cy - 2, cx + 3, cy + 2], fill=body_c)
    d.rectangle([cx - 2, cy - 3, cx + 2, cy + 3], fill=body_c)
    # Highlight & center dot
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=glow_c)
    d.point((cx - 1, cy - 1), fill=hi_c)


def draw_top_nav(d: ImageDraw.ImageDraw, dimmed: bool = False):
    """Draw the authentic top menu navigation bar (512x18)."""
    bg = C["ink_0"] if dimmed else C["ink_1"]
    line_c = C["ink_2"] if dimmed else C["ink_3"]
    rect(d, 0, 0, W - 1, 17, fill=bg)
    d.line([(0, 17), (W - 1, 17)], fill=line_c)
    tabs = ["PLAY", "DECK", "UNLOCKS", "PROFILE", "SETTINGS"]
    tab_w = 72
    start_x = (W - tab_w * len(tabs)) // 2
    for i, name in enumerate(tabs):
        tx = start_x + i * tab_w
        active = name == "UNLOCKS"
        if active:
            rect(d, tx, 0, tx + tab_w - 2, 16, fill=C["ink_2"] if not dimmed else C["ink_1"])
            d.line([(tx, 16), (tx + tab_w - 2, 16)], fill=C["blue_3"] if not dimmed else C["blue_1"])
            d.line([(tx + tab_w - 2, 1), (tx + tab_w - 2, 16)], fill=C["blue_3"] if not dimmed else C["blue_1"])
        col = (
            (C["gray_2"] if active else C["ink_5"])
            if not dimmed
            else (C["ink_5"] if active else C["ink_4"])
        )
        draw_text(d, tx, 5, name, F_TINY5_8, col, align="center", w=tab_w - 2)
        if i < len(tabs) - 1:
            d.line([(tx + tab_w - 1, 4), (tx + tab_w - 1, 13)], fill=C["ink_3"])


def draw_unlocks_bg_grid(img: Image.Image, d: ImageDraw.ImageDraw, y_start: int, rows: int, highlight_cell=None, dim=True):
    """Draw realistic Unlocks tab achievement tiles (matching Menu_Unlocks.aseprite)."""
    # Subtle diamond wallpaper pattern from Menu_Backgrounds
    bg = C["ink_0"] if dim else C["ink_1"]
    rect(d, 0, y_start, W - 1, H - 1, fill=bg)
    pat_c = C["ink_1"] if dim else C["ink_2"]
    for py in range(y_start + 8, H, 24):
        for px in range(12, W, 24):
            d.point((px, py), fill=pat_c)
            d.point((px + 2, py + 2), fill=pat_c)
            d.point((px - 2, py + 2), fill=pat_c)

    tile_w, tile_h = 84, 22
    gap_x, gap_y = 8, 6
    grid_w = 5 * tile_w + 4 * gap_x
    sx = (W - grid_w) // 2

    sample_rows = [
        ("Win 1 match", "Win 10 matches", "Win 100 matches", "Win 1K", "Win 10K", [0, 2, 1, 3, 3]),
        ("Set 10 flags", "Set 100 flags", "Set 1K flags", "Set 10K", "Set 100K", [0, 0, 1, 3, 3]),
        ("Open 50 cells", "Open 500 cells", "Open 5K cells", "Open 50K", "Open 500K", [0, 0, 0, 1, 3]),
        ("Play 25 cards", "Play 250 cards", "Play 2.5K cards", "Play 25K", "Play 250K", [0, 1, 3, 3, 3]),
        ("Detonate 5", "Detonate 50", "Detonate 500", "Detonate 5K", "Detonate 50K", [0, 2, 1, 3, 3]),
        ("Spend 100 mana", "Spend 1K mana", "Spend 10K", "Spend 100K", "Spend 1M", [0, 0, 1, 3, 3]),
    ]
    # status: 0=Taken, 1=InProgress, 2=Available, 3=Locked
    for r in range(min(rows, len(sample_rows))):
        row_data = sample_rows[r]
        ty = y_start + 6 + r * (tile_h + gap_y)
        if ty > H:
            break
        for c_idx in range(5):
            tx = sx + c_idx * (tile_w + gap_x)
            st = row_data[5][c_idx]
            is_hi = highlight_cell == (r, c_idx)
            if is_hi:
                # Glowing golden active unlocked tile!
                rect(d, tx - 2, ty - 2, tx + tile_w + 2, ty + tile_h + 2, fill=C["gold_5"])
                rect(d, tx - 1, ty - 1, tx + tile_w + 1, ty + tile_h + 1, fill=C["white"])
                rect(d, tx, ty, tx + tile_w, ty + tile_h // 2, fill=C["gold_4"])
                rect(d, tx, ty + tile_h // 2 + 1, tx + tile_w, ty + tile_h, fill=C["gold_3"])
                draw_text(d, tx, ty + 3, row_data[c_idx], F_TINY5_8, C["ink_0"], align="center", w=tile_w)
                draw_text(d, tx, ty + 12, "10/10  CLAIM", F_TINY5_8, C["gold_0"], align="center", w=tile_w)
            else:
                if dim:
                    colors = {
                        0: (C["red_0"], C["ink_0"], C["ink_4"]),
                        1: (C["wood_0"], C["gold_0"], C["wood_2"]),
                        2: (C["gold_2"], C["gold_1"], C["gold_4"]),
                        3: (C["ink_2"], C["ink_1"], C["ink_4"]),
                    }
                else:
                    colors = {
                        0: (C["gold_0"], C["red_0"], C["wood_2"]),
                        1: (C["wood_1"], C["wood_0"], C["wood_4"]),
                        2: (C["gold_4"], C["gold_3"], C["ink_0"]),
                        3: (C["ink_3"], C["ink_2"], C["ink_5"]),
                    }
                top_c, bot_c, txt_c = colors[st]
                rect(d, tx, ty, tx + tile_w, ty + tile_h // 2, fill=top_c)
                rect(d, tx, ty + tile_h // 2 + 1, tx + tile_w, ty + tile_h, fill=bot_c)
                rect(d, tx, ty, tx + tile_w, ty + tile_h, outline=C["ink_0"])
                if st == 3:
                    draw_padlock(d, tx + tile_w // 2 - 3, ty + 6, C["ink_4"] if dim else C["ink_5"])
                else:
                    draw_text(d, tx + 2, ty + 3, row_data[c_idx], F_TINY5_8, txt_c, align="center", w=tile_w - 4)
                    cnt = "10/10" if st in (0, 2) else "4/10"
                    draw_text(d, tx + 2, ty + 12, cnt, F_TINY5_8, txt_c, align="center", w=tile_w - 4)


def draw_hero_card(
    img: Image.Image,
    d: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    card: dict,
    icon_64x42: Image.Image,
    style: str = "wood_brass",
    selected: bool = False,
):
    """Draw a rich pixel-art hero reward card (104..108 x 130..142)."""
    if style == "wood_brass":
        outer_c = C["gold_5"] if selected else C["ink_0"]
        frame_c = C["wood_0"]
        frame_hi = C["wood_1"]
        frame_lo = C["gold_0"]
        bevel_box(d, x, y, x + w, y + h, frame_c, frame_hi, frame_lo, outer=outer_c)
        # Inner colored group border
        rect(d, x + 2, y + 2, x + w - 2, y + h - 2, outline=card["color"])
        # Brass L-corners
        for cx0, cy0, dx, dy in [
            (x, y, 1, 1),
            (x + w, y, -1, 1),
            (x, y + h, 1, -1),
            (x + w, y + h, -1, -1),
        ]:
            for s in range(6):
                d.point((cx0 + dx * s, cy0), fill=C["gold_4"])
                d.point((cx0, cy0 + dy * s), fill=C["gold_4"])
            d.point((cx0 + dx, cy0 + dy), fill=C["gold_5"])
            d.point((cx0 + dx * 2, cy0 + dy * 2), fill=C["gold_2"])

        # Art window (recessed mat around 64x42 icon)
        ax = x + (w - 64) // 2
        ay = y + 9
        rect(d, ax - 3, ay - 3, ax + 66, ay + 44, fill=C["ink_0"], outline=C["gold_2"])
        rect(d, ax - 1, ay - 1, ax + 64, ay + 42, outline=card["dark"])
        img.paste(icon_64x42, (ax, ay), icon_64x42)

        # Mana coin (top-right corner overlapping art corner)
        mx, my = x + w - 19, y + 4
        bevel_box(d, mx, my, mx + 15, my + 16, C["blue_0"], C["gold_5"], C["gold_2"], outer=C["ink_0"])
        draw_text(d, mx, my + 3, card["mana"], F_ITHACA_16, C["blue_4"], shadow=C["ink_0"], align="center", w=16)

        # Brass name ribbon
        ny = ay + 49
        rect(d, x + 3, ny, x + w - 3, ny + 18, fill=C["gold_3"])
        d.line([(x + 3, ny), (x + w - 3, ny)], fill=C["gold_5"])
        d.line([(x + 3, ny + 1), (x + w - 3, ny + 1)], fill=C["gold_4"])
        d.line([(x + 3, ny + 17), (x + w - 3, ny + 17)], fill=C["gold_2"])
        d.line([(x + 3, ny + 18), (x + w - 3, ny + 18)], fill=C["ink_0"])
        draw_text(d, x + 4, ny + 4, card["name"], F_ITHACA_16, C["ink_0"], align="center", w=w - 8)

        # Description panel (dark mahogany recessed box with warm parchment text)
        dy0 = ny + 22
        dy1 = y + h - 6
        rect(d, x + 6, dy0, x + w - 6, dy1, fill=C["gold_0"], outline=C["wood_1"])
        rect(d, x + 7, dy0 + 1, x + w - 7, dy1 - 1, outline=C["ink_0"])
        draw_wrapped(d, x + 9, dy0 + 7, w - 18, card["desc"], F_M5X7_16, C["wood_5"], line_h=11, shadow=C["ink_0"])

    elif style == "obsidian_relic":
        # Dark obsidian + gold filigree + chromatic group glow border
        if selected:
            rect(d, x - 2, y - 2, x + w + 2, y + h + 2, outline=card["hi"])
            rect(d, x - 1, y - 1, x + w + 1, y + h + 1, outline=C["gold_5"])
        else:
            rect(d, x - 1, y - 1, x + w + 1, y + h + 1, outline=C["ink_0"])
        bevel_box(d, x, y, x + w, y + h, C["ink_1"], C["gold_4"] if selected else C["ink_4"], C["ink_0"])
        rect(d, x + 2, y + 2, x + w - 2, y + h - 2, outline=card["color"])

        # Top gem/ornament
        rect(d, x + w // 2 - 12, y - 1, x + w // 2 + 12, y + 3, fill=C["gold_4"])
        rect(d, x + w // 2 - 3, y, x + w // 2 + 3, y + 2, fill=card["hi"])

        # Art viewport
        ax = x + (w - 64) // 2
        ay = y + 10
        rect(d, ax - 2, ay - 2, ax + 65, ay + 43, fill=C["ink_0"], outline=C["gold_3"] if selected else C["ink_4"])
        img.paste(icon_64x42, (ax, ay), icon_64x42)

        # Floating mana diamond badge top-right
        mx, my = x + w - 18, y + 5
        bevel_box(d, mx, my, mx + 14, my + 15, C["blue_1"], C["blue_4"], C["blue_0"], outer=C["ink_0"])
        draw_text(d, mx, my + 2, card["mana"], F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=15)

        # Name banner (deep group tint + gold lines)
        ny = ay + 48
        rect(d, x + 4, ny, x + w - 4, ny + 17, fill=card["deep"])
        d.line([(x + 4, ny), (x + w - 4, ny)], fill=C["gold_4"] if selected else card["color"])
        d.line([(x + 4, ny + 17), (x + w - 4, ny + 17)], fill=C["gold_2"] if selected else card["dark"])
        draw_text(d, x + 4, ny + 3, card["name"], F_ITHACA_16, C["gold_5"] if selected else C["white"], shadow=C["ink_0"], align="center", w=w - 8)

        # Description
        dy0 = ny + 21
        dy1 = y + h - 6
        rect(d, x + 5, dy0, x + w - 5, dy1, fill=C["ink_0"], outline=C["ink_3"])
        draw_wrapped(d, x + 8, dy0 + 6, w - 16, card["desc"], F_M5X7_16, C["gray_2"], line_h=11)

    elif style == "ink_dossier":
        # Crisp dark-walnut card designed for maximum figure-ground pop on light parchment
        # Hard pixel drop shadow
        rect(d, x + 3, y + 3, x + w + 3, y + h + 3, fill=C["wood_2"])
        rect(d, x + 2, y + 2, x + w + 2, y + h + 2, fill=C["wood_1"])
        outer = C["red_3"] if selected else C["ink_0"]
        bevel_box(d, x, y, x + w, y + h, C["ink_1"], C["ink_4"], C["ink_0"], outer=outer)
        # Colored header cap strip
        rect(d, x + 2, y + 2, x + w - 2, y + 11, fill=card["color"])
        draw_text(d, x + 5, y + 3, card["group"], F_TINY5_8, C["white"], shadow=C["ink_0"])
        # Mana box tucked neatly inside top-right corner
        mx, my = x + w - 16, y + 1
        rect(d, mx, my, x + w - 2, my + 11, fill=C["blue_0"], outline=C["blue_4"])
        draw_text(d, mx, my + 2, card["mana"], F_TINY5_8, C["blue_5"], align="center", w=14)

        # Art window
        ax = x + (w - 64) // 2
        ay = y + 15
        rect(d, ax - 2, ay - 2, ax + 65, ay + 43, fill=C["ink_0"], outline=C["wood_3"])
        img.paste(icon_64x42, (ax, ay), icon_64x42)

        # Title band
        ny = ay + 46
        rect(d, x + 3, ny, x + w - 3, ny + 16, fill=C["gold_0"], outline=C["gold_2"])
        draw_text(d, x + 4, ny + 3, card["name"], F_ITHACA_16, C["gold_5"], shadow=C["ink_0"], align="center", w=w - 8)

        # Light parchment description inset inside dark card
        dy0 = ny + 18
        dy1 = y + h - 4
        rect(d, x + 4, dy0, x + w - 4, dy1, fill=C["wood_5"], outline=C["wood_2"])
        draw_wrapped(d, x + 7, dy0 + 4, w - 14, card["desc"], F_M5X7_16, C["gold_0"], line_h=10)


# ---------------------------------------------------------------------------
# VARIANT A — Tavern Draft (Oak & green felt tabletop fan + candlelight)
# ---------------------------------------------------------------------------

def build_variant_a(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    d = mk_draw(img)

    # Subtle dimmed Unlocks screen peeking around the edges
    draw_unlocks_bg_grid(img, d, 18, 6, dim=True)
    draw_top_nav(d, dimmed=True)

    # Tray geometry
    tx0, ty0, tx1, ty1 = 16, 26, W - 17, H - 12

    # Heavy cast shadow under tray
    dither_fill_rect(img, (tx0 + 4, ty0 + 4, tx1 + 6, ty1 + 6), C["ink_0"], C["ink_0"], 1.0)

    # Warm oak outer wooden frame (10px thick)
    bevel_box(d, tx0, ty0, tx1, ty1, C["wood_0"], C["wood_2"], C["gold_0"], outer=C["ink_0"])
    # Wood plank lines & grain pixels
    for y in [ty0 + 3, ty0 + 6, ty1 - 6, ty1 - 3]:
        d.line([(tx0 + 2, y), (tx1 - 2, y)], fill=C["gold_0"])
    for x in [tx0 + 3, tx0 + 6, tx1 - 6, tx1 - 3]:
        d.line([(x, ty0 + 2), (x, ty1 - 2)], fill=C["gold_0"])
    for gx in range(tx0 + 24, tx1 - 20, 37):
        d.line([(gx, ty0 + 2), (gx + 11, ty0 + 2)], fill=C["wood_1"])
        d.line([(gx + 8, ty1 - 2), (gx + 21, ty1 - 2)], fill=C["wood_1"])

    # Inner felt well
    fx0, fy0, fx1, fy1 = tx0 + 9, ty0 + 9, tx1 - 9, ty1 - 9
    # Warm candlelight-lit emerald tavern felt (radial dithered pool)
    dither_radial(
        img,
        (fx0, fy0, fx1 + 1, fy1 + 1),
        cx=W // 2,
        cy=120,
        rx=235,
        ry=145,
        stops=[C["green_1"], C["green_0"], C["green_0"], C["ink_1"]],
    )
    # Recessed inner bevel on felt well
    d.rectangle([fx0, fy0, fx1, fy1], outline=C["ink_0"])
    d.line([(fx0 + 1, fy0 + 1), (fx1 - 1, fy0 + 1)], fill=C["ink_0"])
    d.line([(fx0 + 1, fy0 + 1), (fx0 + 1, fy1 - 1)], fill=C["ink_0"])

    # Stitched brass inner decorative line on felt
    sx0, sy0, sx1, sy1 = fx0 + 6, fy0 + 6, fx1 - 6, fy1 - 6
    for sx in range(sx0 + 6, sx1 - 6, 4):
        d.line([(sx, sy0), (sx + 1, sy0)], fill=C["green_2"])
        d.line([(sx, sy1), (sx + 1, sy1)], fill=C["green_2"])
    for sy in range(sy0 + 6, sy1 - 6, 4):
        d.line([(sx0, sy), (sx0, sy + 1)], fill=C["green_2"])
        d.line([(sx1, sy), (sx1, sy + 1)], fill=C["green_2"])

    # Ornate brass corner brackets on wooden frame
    for bx, by, dx, dy in [
        (tx0, ty0, 1, 1),
        (tx1, ty0, -1, 1),
        (tx0, ty1, 1, -1),
        (tx1, ty1, -1, -1),
    ]:
        for t in range(14):
            for k in range(4):
                col = C["gold_5"] if k == 0 else (C["gold_4"] if k == 1 else (C["gold_3"] if k == 2 else C["gold_1"]))
                d.point((bx + dx * t, by + dy * k), fill=col)
                d.point((bx + dx * k, by + dy * t), fill=col)
        draw_rivet(d, bx + dx * 5 - (1 if dx < 0 else 0), by + dy * 5 - (1 if dy < 0 else 0))

    # Top Header Plaque (wood + brass straddling top rail)
    px0, py0, px1, py1 = 104, 10, W - 105, 41
    rect(d, px0 + 2, py0 + 2, px1 + 2, py1 + 2, fill=C["ink_0"])
    bevel_box(d, px0, py0, px1, py1, C["gold_0"], C["gold_4"], C["wood_0"], outer=C["ink_0"])
    rect(d, px0 + 2, py0 + 2, px1 - 2, py1 - 2, outline=C["gold_3"])
    # Red wax seal on left of plaque
    wx, wy = px0 + 18, (py0 + py1) // 2
    for dy in range(-7, 8):
        for dx in range(-7, 8):
            if dx * dx + dy * dy <= 49:
                col = C["red_4"] if dx + dy < -2 else (C["red_3"] if dx * dx + dy * dy < 32 else C["red_2"])
                d.point((wx + dx, wy + dy), fill=col)
    draw_mine_emblem(d, wx, wy, C["gold_3"], C["gold_5"], C["gold_4"])
    # Wax ribbon tails
    d.polygon([(wx - 4, wy + 7), (wx - 7, wy + 14), (wx - 1, wy + 12)], fill=C["red_2"])
    d.polygon([(wx + 4, wy + 7), (wx + 7, wy + 14), (wx + 1, wy + 12)], fill=C["red_3"])

    draw_text(d, px0 + 34, py0 + 5, "CHAMPION II  ·  WIN 10 MATCHES", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    draw_text(d, px0 + 34, py0 + 20, "PICK ONE CARD FOR YOUR COLLECTION", F_TINY5_8, C["wood_4"])

    # Warm golden spotlight behind the elevated center card
    dither_radial(
        img,
        (170, 48, 342, 232),
        cx=256,
        cy=130,
        rx=82,
        ry=84,
        stops=[C["green_2"], C["green_1"], C["green_0"]],
    )

    # 3 Cards arranged in a gentle tabletop arch (center elevated & focused)
    cw, ch = 108, 136
    positions = [
        (48, 76, False),
        (202, 62, True),
        (356, 76, False),
    ]
    for i, (cx, cy, sel) in enumerate(positions):
        card = CARDS[i]
        # Card cast shadow on felt
        sh_off = 6 if sel else 3
        dither_fill_rect(img, (cx + sh_off, cy + sh_off, cx + cw + sh_off, cy + ch + sh_off), C["ink_0"], C["ink_1"], 0.65)
        # Small group ribbon tab above each card
        tw = 52
        tx = cx + (cw - tw) // 2
        ty = cy - 12
        bevel_box(d, tx, ty, tx + tw, ty + 10, card["dark"], card["color"], C["ink_0"], outer=C["ink_0"])
        draw_text(d, tx, ty + 2, card["group"], F_TINY5_8, card["hi"], align="center", w=tw)

        # Draw card
        draw_hero_card(img, d, cx, cy, cw, ch, card, icons[card["id"]], style="wood_brass", selected=sel)

        # Focused brass hover brackets around center card
        if sel:
            for bx, by, dx, dy in [
                (cx - 5, cy - 5, 1, 1),
                (cx + cw + 5, cy - 5, -1, 1),
                (cx - 5, cy + ch + 5, 1, -1),
                (cx + cw + 5, cy + ch + 5, -1, -1),
            ]:
                d.line([(bx, by), (bx + dx * 8, by)], fill=C["gold_5"])
                d.line([(bx, by), (bx, by + dy * 8)], fill=C["gold_5"])
                d.point((bx + dx, by + dy), fill=C["white"])

    # Bottom tactile CLAIM button under focused card
    bx0, by0, bx1, by1 = 178, 224, 334, 252
    rect(d, bx0 + 2, by0 + 2, bx1 + 2, by1 + 2, fill=C["ink_0"])
    bevel_box(d, bx0, by0, bx1, by1, C["red_3"], C["red_5"], C["red_1"], outer=C["gold_4"])
    rect(d, bx0 + 2, by0 + 2, bx1 - 2, by1 - 2, outline=C["gold_5"])
    draw_rivet(d, bx0 + 5, by0 + 13)
    draw_rivet(d, bx1 - 6, by0 + 13)
    draw_text(d, bx0, by0 + 8, "CLAIM CHAIN REACTION", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=bx1 - bx0)

    # Subtle bottom-corner meta info on felt
    draw_text(d, fx0 + 10, fy1 - 14, "COLLECTION 14/48", F_TINY5_8, C["green_3"])
    draw_text(d, fx1 - 110, fy1 - 14, "CLICK CARD TO PREVIEW", F_TINY5_8, C["green_3"], align="right", w=100)

    verify_apollo(img, "A_tavern_draft")
    return img


# ---------------------------------------------------------------------------
# VARIANT B — Arsenal Crate (Tactical steel master-detail inspector)
# ---------------------------------------------------------------------------

def build_variant_b(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    d = mk_draw(img)

    # Subtle dimmed backdrop + top bar
    draw_unlocks_bg_grid(img, d, 18, 6, dim=True)
    draw_top_nav(d, dimmed=True)

    # Main heavy riveted steel case
    cx0, cy0, cx1, cy1 = 12, 22, W - 13, H - 10
    rect(d, cx0 + 3, cy0 + 3, cx1 + 3, cy1 + 3, fill=C["ink_0"])
    bevel_box(d, cx0, cy0, cx1, cy1, C["ink_3"], C["ink_5"], C["ink_1"], outer=C["ink_0"])
    rect(d, cx0 + 2, cy0 + 2, cx1 - 2, cy1 - 2, outline=C["ink_2"])

    # Corner steel hex bolts
    for bx, by in [(cx0 + 5, cy0 + 5), (cx1 - 7, cy0 + 5), (cx0 + 5, cy1 - 7), (cx1 - 7, cy1 - 7)]:
        draw_steel_bolt(d, bx, by)

    # Top industrial header bar (y=28..50)
    hx0, hy0, hx1, hy1 = cx0 + 12, cy0 + 5, cx1 - 12, cy0 + 27
    rect(d, hx0, hy0, hx1, hy1, fill=C["ink_1"], outline=C["ink_0"])
    d.line([(hx0, hy1), (hx1, hy1)], fill=C["gold_3"])

    # Hazard stripe accent block on top-left
    for sx in range(hx0 + 2, hx0 + 20):
        for sy in range(hy0 + 2, hy1 - 1):
            col = C["gold_4"] if ((sx + sy) // 4) % 2 == 0 else C["ink_0"]
            d.point((sx, sy), fill=col)

    draw_text(d, hx0 + 26, hy0 + 5, "SUPPLY DROP", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    # Achievement badge pill
    bevel_box(d, hx0 + 124, hy0 + 4, hx0 + 242, hy0 + 18, C["blue_0"], C["blue_2"], C["ink_0"])
    draw_text(d, hx0 + 126, hy0 + 7, "CHAMPION II · WIN 10", F_TINY5_8, C["blue_5"], align="center", w=114)

    # Right header status: 3 LED pips
    draw_text(d, hx1 - 122, hy0 + 7, "REQUISITION 1 OF 3", F_TINY5_8, C["gray_0"])
    for idx in range(3):
        lx = hx1 - 28 + idx * 8
        ly = hy0 + 8
        col = C["gold_5"] if idx == 1 else C["ink_4"]
        rect(d, lx, ly, lx + 4, ly + 5, fill=col, outline=C["ink_0"])

    # --- LEFT COLUMN: 3 Tactical Option Slots (x=22..204) ---
    lx0, lx1 = 22, 204
    draw_text(d, lx0 + 2, 55, "AVAILABLE CARDS", F_TINY5_8, C["gray_0"])

    slot_h = 56
    slot_gap = 6
    slot_y0 = 67
    selected_idx = 1  # Chain Reaction

    for i, card in enumerate(CARDS):
        sy0 = slot_y0 + i * (slot_h + slot_gap)
        sy1 = sy0 + slot_h
        sel = i == selected_idx

        if sel:
            # Active slot connects rightwards into inspector bay!
            bevel_box(d, lx0, sy0, lx1 + 12, sy1, C["red_0"], C["gold_4"], C["gold_2"], outer=C["ink_0"])
            rect(d, lx0 + 1, sy0 + 1, lx1 + 11, sy1 - 1, outline=C["gold_5"])
            # Brass lock-on arrow on right edge
            mid = (sy0 + sy1) // 2
            d.polygon([(lx1 + 3, mid - 5), (lx1 + 9, mid), (lx1 + 3, mid + 5)], fill=C["gold_5"])
        else:
            bevel_box(d, lx0, sy0, lx1, sy1, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])

        # Vertical group color bar
        rect(d, lx0 + 3, sy0 + 3, lx0 + 7, sy1 - 3, fill=card["color"])
        d.line([(lx0 + 3, sy0 + 3), (lx0 + 3, sy1 - 3)], fill=card["hi"])

        # Crisp miniature icon thumbnail (scaled 1x for 32x21, or 0.5x nearest for 64x42 -> 32x21? Let's use 48x32 crop/nearest!)
        # Actually 64x42 downsampled by 2 -> exact 32x21! Zero distortion!
        ic = icons[card["id"]]
        ic_small = ic.resize((32, 21), Image.NEAREST)
        # Draw at 1x inside a 36x25 tactical bezel (or 48x32? 32x21 is exact integer /2!)
        ix, iy = lx0 + 13, sy0 + 17
        rect(d, ix - 2, iy - 2, ix + 33, iy + 22, fill=C["ink_0"], outline=card["color"] if sel else C["ink_4"])
        img.paste(ic_small, (ix, iy), ic_small)

        # Text info in slot
        tx = ix + 39
        draw_text(d, tx, sy0 + 8, card["name"], F_ITHACA_16, C["gold_5"] if sel else C["gray_2"], shadow=C["ink_0"])
        # Group pill
        pw = 44
        rect(d, tx, sy0 + 25, tx + pw, sy0 + 35, fill=card["dark"], outline=card["color"])
        draw_text(d, tx, sy0 + 27, card["group"], F_TINY5_8, card["hi"], align="center", w=pw)
        # Mana cost badge
        mx = tx + pw + 6
        rect(d, mx, sy0 + 25, mx + 36, sy0 + 35, fill=C["blue_0"], outline=C["blue_3"])
        draw_text(d, mx, sy0 + 27, f"MANA {card['mana']}", F_TINY5_8, C["blue_5"], align="center", w=36)
        # Mini one-line hint
        short_hint = card["tag"]
        draw_text(d, tx, sy0 + 41, short_hint, F_TINY5_8, C["wood_4"] if sel else C["ink_5"])

    # Footer caption under left column
    draw_text(d, lx0 + 2, 255, "SELECT A SLOT TO INSPECT SPECS", F_TINY5_8, C["ink_5"])

    # --- RIGHT COLUMN: Blueprint Hero Inspection Bay (x=216..488) ---
    rx0, ry0, rx1, ry1 = 216, 56, 488, 266
    bevel_box(d, rx0, ry0, rx1, ry1, C["ink_0"], C["ink_2"], C["ink_4"], outer=C["ink_1"])
    rect(d, rx0 + 1, ry0 + 1, rx1 - 1, ry1 - 1, outline=C["gold_3"])

    # Subtle 12x12 engineering blueprint grid inside bay
    for gx in range(rx0 + 12, rx1, 12):
        d.line([(gx, ry0 + 2), (gx, ry1 - 2)], fill=C["ink_1"])
    for gy in range(ry0 + 12, ry1, 12):
        d.line([(rx0 + 2, gy), (rx1 - 2, gy)], fill=C["ink_1"])

    sel_card = CARDS[selected_idx]

    # Enlarged 2x pixel-perfect artwork (128x84!)
    art_w, art_h = 128, 84
    ax, ay = rx0 + 12, ry0 + 12
    # Crimson tactical frame around big art
    bevel_box(d, ax - 3, ay - 3, ax + art_w + 2, ay + art_h + 2, C["ink_0"], sel_card["hi"], sel_card["dark"], outer=C["gold_4"])
    big_icon = icons[sel_card["id"]].resize((art_w, art_h), Image.NEAREST)
    img.paste(big_icon, (ax, ay), big_icon)
    # Corner viewfinder ticks over art
    for vx, vy, dx, dy in [(ax + 2, ay + 2, 1, 1), (ax + art_w - 3, ay + 2, -1, 1), (ax + 2, ay + art_h - 3, 1, -1), (ax + art_w - 3, ay + art_h - 3, -1, -1)]:
        d.line([(vx, vy), (vx + dx * 4, vy)], fill=C["gold_5"])
        d.line([(vx, vy), (vx, vy + dy * 4)], fill=C["gold_5"])

    # Right-side tactical spec readout next to big artwork (x=366..480)
    sx = ax + art_w + 12
    sw = rx1 - sx - 10
    # Big Mana Cube
    bevel_box(d, sx, ay - 2, sx + sw, ay + 24, C["blue_0"], C["blue_3"], C["ink_0"], outer=C["ink_1"])
    draw_text(d, sx + 7, ay + 7, "MANA COST", F_TINY5_8, C["blue_4"])
    draw_text(d, sx + sw - 22, ay + 3, sel_card["mana"], F_ITHACA_24, C["blue_5"], shadow=C["ink_0"])

    # Spec rows
    specs = [
        ("CLASS", sel_card["group"], sel_card["color"], sel_card["hi"]),
        ("SCOPE", sel_card["target"], C["gold_1"], C["gold_5"]),
        ("POWER", sel_card["tag"], C["red_1"], C["red_5"]),
    ]
    for si, (k, v, bg_c, fg_c) in enumerate(specs):
        sy = ay + 30 + si * 19
        rect(d, sx, sy, sx + sw, sy + 16, fill=C["ink_1"], outline=C["ink_3"])
        rect(d, sx + 2, sy + 2, sx + 5, sy + 14, fill=bg_c)
        draw_text(d, sx + 9, sy + 5, k, F_TINY5_8, C["ink_5"])
        draw_text(d, sx + sw - 4, sy + 5, v, F_TINY5_8, fg_c, align="right")

    # Card title & full readable description panel (y=158..214)
    dy0 = ay + art_h + 10
    rect(d, rx0 + 10, dy0, rx1 - 10, dy0 + 54, fill=C["ink_1"], outline=C["ink_3"])
    d.line([(rx0 + 10, dy0), (rx1 - 10, dy0)], fill=sel_card["color"])
    draw_text(d, rx0 + 18, dy0 + 6, sel_card["name"].upper(), F_ITHACA_24, C["white"], shadow=C["ink_0"])
    draw_wrapped(
        d,
        rx0 + 18,
        dy0 + 28,
        rx1 - rx0 - 36,
        "Chains through 3 mines, planting extra mines along the blast path.",
        F_M5X7_16,
        C["gray_2"],
        line_h=11,
        align="left",
    )

    # Bottom heavy emerald CLAIM lever/button (y=226..256)
    by0, by1 = 226, 256
    # Left status readout
    rect(d, rx0 + 10, by0 + 2, rx0 + 106, by1 - 2, fill=C["ink_1"], outline=C["ink_3"])
    rect(d, rx0 + 16, by0 + 11, rx0 + 21, by0 + 16, fill=C["green_4"])
    draw_text(d, rx0 + 26, by0 + 11, "READY TO CLAIM", F_TINY5_8, C["green_4"])

    # Main button
    bx0, bx1 = rx0 + 114, rx1 - 10
    rect(d, bx0 + 2, by0 + 2, bx1 + 2, by1 + 2, fill=C["ink_0"])
    bevel_box(d, bx0, by0, bx1, by1, C["green_2"], C["green_4"], C["green_0"], outer=C["green_5"])
    draw_rivet(d, bx0 + 5, by0 + 14, hi=C["green_5"], lo=C["green_0"])
    draw_rivet(d, bx1 - 6, by0 + 14, hi=C["green_5"], lo=C["green_0"])
    draw_text(d, bx0, by0 + 9, "CLAIM CARD", F_ITHACA_16, C["white"], shadow=C["green_0"], align="center", w=bx1 - bx0)

    verify_apollo(img, "B_arsenal_crate")
    return img


# ---------------------------------------------------------------------------
# VARIANT C — Gilded Altar (Ceremonial shrine with chromatic light shafts)
# ---------------------------------------------------------------------------

def build_variant_c(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    d = mk_draw(img)

    # Deep ceremonial obsidian-midnight vertical gradient
    dither_vgrad(img, (0, 0, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])

    # Delicate gold corner filigree frames
    for fx, fy, dx, dy in [(6, 6, 1, 1), (W - 7, 6, -1, 1), (6, H - 7, 1, -1), (W - 7, H - 7, -1, -1)]:
        d.line([(fx, fy), (fx + dx * 22, fy)], fill=C["gold_3"])
        d.line([(fx, fy), (fx, fy + dy * 18)], fill=C["gold_3"])
        d.line([(fx + dx * 3, fy + dy * 3), (fx + dx * 14, fy + dy * 3)], fill=C["gold_2"])
        d.line([(fx + dx * 3, fy + dy * 3), (fx + dx * 3, fy + dy * 10)], fill=C["gold_2"])
        d.point((fx, fy), fill=C["gold_5"])

    # Three vertical chromatic light shafts descending from top onto pedestals
    shrines = [
        (96, 0, False),
        (256, 1, True),
        (416, 2, False),
    ]
    arr = np.array(img)
    for cx, idx, sel in shrines:
        base_w = 48 if sel else 38
        for y in range(0, 268):
            spread = base_w + int(y * 0.14)
            rx0 = max(0, cx - spread)
            rx1 = min(W - 1, cx + spread)
            xs = np.arange(rx0, rx1 + 1)
            nx = np.abs(xs - cx) / max(1, spread)
            # Visible cathedral beam from top fading cleanly below pedestal
            vy = (0.45 + 0.55 * min(1.0, y / 110.0)) * (1.0 - max(0.0, (y - 235) / 34.0))
            strength = np.clip((1.0 - nx ** 1.7) * vy, 0.0, 1.0)
            thresh = BAYER4[y % 4, xs % 4]
            if sel:
                m3 = strength > (0.72 + thresh * 0.25)
                m2 = (strength > (0.42 + thresh * 0.30)) & ~m3
                m1 = (strength > (0.14 + thresh * 0.30)) & ~m2 & ~m3
                arr[y, xs[m3]] = C["red_3"]
                arr[y, xs[m2]] = C["red_2"]
                arr[y, xs[m1]] = C["red_1"]
            else:
                hi_col = C["gold_2"] if idx == 0 else C["blue_2"]
                mid_col = C["gold_1"] if idx == 0 else C["blue_1"]
                lo_col = C["gold_0"] if idx == 0 else C["blue_0"]
                m3 = strength > (0.78 + thresh * 0.22)
                m2 = (strength > (0.48 + thresh * 0.30)) & ~m3
                m1 = (strength > (0.18 + thresh * 0.30)) & ~m2 & ~m3
                arr[y, xs[m3]] = hi_col
                arr[y, xs[m2]] = mid_col
                arr[y, xs[m1]] = lo_col
    img = Image.fromarray(arr, "RGB")
    d = mk_draw(img)

    # Floating pixel sparks/motes inside beams
    sparks = [
        (70, 92, C["gold_4"]), (122, 165, C["gold_5"]), (85, 208, C["gold_3"]),
        (206, 78, C["gold_5"]), (308, 92, C["red_5"]), (214, 152, C["red_4"]),
        (298, 178, C["gold_5"]), (232, 214, C["gold_4"]), (280, 118, C["white"]),
        (388, 102, C["blue_4"]), (444, 150, C["blue_5"]), (402, 204, C["blue_3"]),
    ]
    for sx, sy, col in sparks:
        d.point((sx, sy), fill=col)
        if col in (C["gold_5"], C["white"]):
            d.point((sx - 1, sy), fill=C["gold_3"])
            d.point((sx + 1, sy), fill=C["gold_3"])
            d.point((sx, sy - 1), fill=C["gold_3"])
            d.point((sx, sy + 1), fill=C["gold_3"])

    # Top Ceremonial Achievement Crest
    # Golden ornamental wings
    d.line([(108, 22), (222, 22)], fill=C["gold_3"])
    d.line([(128, 24), (218, 24)], fill=C["gold_2"])
    d.line([(290, 22), (404, 22)], fill=C["gold_3"])
    d.line([(294, 24), (384, 24)], fill=C["gold_2"])
    for dx in [-148, 148, -110, 110]:
        d.rectangle([256 + dx - 1, 21, 256 + dx + 1, 23], fill=C["gold_5"])

    # Central Mine-Star Trophy Medallion
    mcx, mcy = 256, 22
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            r2 = dx * dx + dy * dy
            if r2 <= 144:
                if r2 >= 100:
                    col = C["gold_5"] if dy < 0 else C["gold_3"]
                elif r2 >= 80:
                    col = C["gold_1"]
                else:
                    col = C["ink_1"]
                d.point((mcx + dx, mcy + dy), fill=col)
    draw_mine_emblem(d, mcx, mcy, C["gold_3"], C["gold_5"], C["white"])

    # Title & Achievement subtitle
    draw_text(d, 0, 38, "REWARD UNLOCKED", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"], align="center", w=W)
    draw_text(d, 0, 52, "CHAMPION II  ·  WIN 10 MATCHES", F_TINY5_8, C["gray_1"], align="center", w=W)

    # 3 Pedestals + Floating Relic Cards
    cw, ch = 104, 130
    for cx, idx, sel in shrines:
        card = CARDS[idx]
        card_x = cx - cw // 2
        card_y = 68 if sel else 84

        # Carved Stone & Gold Pedestal below card (y=230..261)
        py = 230
        pw = 112 if sel else 102
        px0, px1 = cx - pw // 2, cx + pw // 2

        # Glow pool on pedestal top surface
        rect(d, px0 + 6, py - 2, px1 - 6, py + 2, fill=card["color"])
        rect(d, px0 + 18, py - 1, px1 - 18, py + 1, fill=card["hi"])
        # Stepped stone plinth
        bevel_box(d, px0, py + 2, px1, py + 8, C["ink_3"], C["gold_4"] if sel else C["ink_5"], C["ink_1"], outer=C["ink_0"])
        bevel_box(d, px0 + 6, py + 9, px1 - 6, py + 24, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
        bevel_box(d, px0 - 4, py + 25, px1 + 4, py + 31, C["ink_3"], C["gold_3"] if sel else C["ink_4"], C["ink_0"], outer=C["ink_0"])
        # Engraved category plate on pedestal front
        rect(d, cx - 28, py + 12, cx + 28, py + 22, fill=card["deep"], outline=C["gold_4"] if sel else card["color"])
        draw_text(d, cx - 28, py + 14, card["group"], F_TINY5_8, card["hi"], align="center", w=56)

        # Hovering chevron above selected center relic
        if sel:
            d.polygon([(cx - 6, card_y - 10), (cx + 6, card_y - 10), (cx, card_y - 4)], fill=C["gold_5"])
            d.line([(cx - 5, card_y - 11), (cx + 5, card_y - 11)], fill=C["white"])

        # Floating card
        draw_hero_card(img, d, card_x, card_y, cw, ch, card, icons[card["id"]], style="obsidian_relic", selected=sel)

        # Floating "CLAIM" badge right below hovered relic above pedestal
        if sel:
            by0 = card_y + ch + 7
            bevel_box(d, cx - 36, by0, cx + 36, by0 + 14, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
            draw_text(d, cx - 36, by0 + 4, "CLICK TO CLAIM", F_TINY5_8, C["white"], shadow=C["ink_0"], align="center", w=72)

    # Bottom ceremonial prompt
    d.line([(126, 274), (176, 274)], fill=C["gold_2"])
    d.line([(336, 274), (386, 274)], fill=C["gold_2"])
    draw_text(d, 0, 270, "CHOOSE ONE RELIC TO KEEP", F_TINY5_8, C["gold_4"], align="center", w=W)

    verify_apollo(img, "C_gilded_altar")
    return img


# ---------------------------------------------------------------------------
# VARIANT D — Dossier Drawer (Light parchment bottom drawer linked to Unlocks)
# ---------------------------------------------------------------------------

def build_variant_d(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_1"])
    d = mk_draw(img)

    # Top ~28% keeps the REAL Unlocks tab visible & anchored!
    draw_unlocks_bg_grid(img, d, 18, 3, highlight_cell=(0, 1), dim=False)
    draw_top_nav(d, dimmed=False)

    # Gently darken the second row behind the drawer lip (preserves visible tiles!)
    arr_d = np.array(img)
    yy_d, xx_d = np.mgrid[50:82, 0:W]
    scrim_m = BAYER4[yy_d % 4, xx_d % 4] < 0.45
    sub = arr_d[50:82, 0:W]
    sub[scrim_m] = C["ink_0"]
    img.paste(Image.fromarray(sub, "RGB"), (0, 50))
    d = mk_draw(img)

    # Slide-up Parchment Dossier Drawer (y=82..287)
    dy0 = 82
    # Shadow above drawer lip
    d.line([(0, dy0 - 2), (W - 1, dy0 - 2)], fill=C["ink_0"])
    d.line([(0, dy0 - 1), (W - 1, dy0 - 1)], fill=C["ink_0"])

    # Walnut leather binder top rail (6px)
    rect(d, 0, dy0, W - 1, dy0 + 5, fill=C["wood_0"])
    d.line([(0, dy0), (W - 1, dy0)], fill=C["gold_4"])
    d.line([(0, dy0 + 1), (W - 1, dy0 + 1)], fill=C["wood_2"])
    d.line([(0, dy0 + 5), (W - 1, dy0 + 5)], fill=C["ink_0"])

    # Upward connector tab pointing directly to highlighted tile (row 0, col 1 -> cx=176!)
    # Tile col 1 x = (512 - (5*84+4*8))//2 + 1*(84+8) = 30 + 92 = 122..206 -> cx = 164
    tab_cx = 164
    d.polygon([(tab_cx - 12, dy0 + 6), (tab_cx, dy0 - 7), (tab_cx + 12, dy0 + 6)], fill=C["wood_5"])
    d.line([(tab_cx - 12, dy0 + 5), (tab_cx, dy0 - 7)], fill=C["gold_4"])
    d.line([(tab_cx, dy0 - 7), (tab_cx + 12, dy0 + 5)], fill=C["gold_4"])
    d.line([(tab_cx - 11, dy0 + 5), (tab_cx, dy0 - 6)], fill=C["wood_0"])
    d.line([(tab_cx, dy0 - 6), (tab_cx + 11, dy0 + 5)], fill=C["wood_0"])

    # Light Parchment Dossier Body (y=88..287) — INVERTED LIGHT SURFACE!
    rect(d, 0, dy0 + 6, W - 1, H - 1, fill=C["wood_5"])
    # Subtle warm margin shading at bottom & edges
    rect(d, 0, H - 6, W - 1, H - 1, fill=C["wood_4"])
    rect(d, 0, dy0 + 6, 7, H - 1, fill=C["wood_4"])
    rect(d, W - 8, dy0 + 6, W - 1, H - 1, fill=C["wood_4"])

    # Subtle drafting paper dotted grid on parchment
    for gy in range(dy0 + 16, H - 8, 12):
        for gx in range(16, W - 12, 12):
            d.point((gx, gy), fill=C["wood_4"])

    # Brass corner clips on binder top
    for bx in [10, W - 24]:
        bevel_box(d, bx, dy0 + 1, bx + 14, dy0 + 11, C["gold_4"], C["gold_5"], C["gold_2"], outer=C["ink_0"])
        draw_rivet(d, bx + 6, dy0 + 5)

    # Dossier Header Row (y=93..111)
    draw_text(d, 34, 94, "REWARD DOSSIER  ·  CHAMPION II", F_ITHACA_16, C["gold_0"])
    # Subtitle ink tag
    rect(d, 250, 94, 344, 106, fill=C["wood_1"], outline=C["gold_0"])
    draw_text(d, 250, 97, "WIN 10 MATCHES", F_TINY5_8, C["wood_5"], align="center", w=94)

    # Crimson rubber stamp on top right: "PICK 1 OF 3"
    sx0, sy0, sx1, sy1 = W - 116, 92, W - 32, 108
    rect(d, sx0, sy0, sx1, sy1, outline=C["red_3"])
    rect(d, sx0 + 2, sy0 + 2, sx1 - 2, sy1 - 2, outline=C["red_3"])
    draw_text(d, sx0, sy0 + 5, "PICK 1 OF 3", F_TINY5_8, C["red_3"], align="center", w=sx1 - sx0)

    # Crisp double ink divider line
    d.line([(20, 112), (W - 21, 112)], fill=C["wood_2"])
    d.line([(20, 114), (W - 21, 114)], fill=C["wood_3"])

    # 3 Recessed Parchment Slots with dark-ink cards + individual 1-click CLAIM buttons
    slot_w = 144
    slot_gap = 18
    total_w = 3 * slot_w + 2 * slot_gap
    start_x = (W - total_w) // 2

    cw, ch = 108, 120
    for i, card in enumerate(CARDS):
        sel = i == 1  # Center hovered
        bx0 = start_x + i * (slot_w + slot_gap)
        bx1 = bx0 + slot_w
        by0, by1 = 119, 279

        # Recessed tan slot well on parchment
        slot_fill = C["wood_5"] if sel else C["wood_4"]
        slot_out = C["red_3"] if sel else C["wood_2"]
        rect(d, bx0, by0, bx1, by1, fill=slot_fill, outline=slot_out)
        if sel:
            rect(d, bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, outline=C["gold_3"])
        # Corner photo-mount ticks inside slot
        for cx0, cy0, dx, dy in [(bx0 + 3, by0 + 3, 1, 1), (bx1 - 3, by0 + 3, -1, 1)]:
            d.line([(cx0, cy0), (cx0 + dx * 5, cy0)], fill=C["wood_1"])
            d.line([(cx0, cy0), (cx0, cy0 + dy * 5)], fill=C["wood_1"])

        # Card centered inside slot (hovered card lifted 2px with generous padding)
        card_x = bx0 + (slot_w - cw) // 2
        card_y = by0 + (6 if sel else 9)
        draw_hero_card(img, d, card_x, card_y, cw, ch, card, icons[card["id"]], style="ink_dossier", selected=sel)

        # Individual 1-click button directly under EVERY card (y=252..273)
        bt_x0, bt_x1 = bx0 + 14, bx1 - 14
        bt_y0, bt_y1 = 252, 273
        if sel:
            bevel_box(d, bt_x0, bt_y0, bt_x1, bt_y1, C["red_3"], C["red_5"], C["red_1"], outer=C["gold_0"])
            draw_text(d, bt_x0, bt_y0 + 5, "CLAIM CARD", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=bt_x1 - bt_x0)
        else:
            bevel_box(d, bt_x0, bt_y0, bt_x1, bt_y1, C["wood_1"], C["wood_2"], C["gold_0"], outer=C["ink_0"])
            draw_text(d, bt_x0, bt_y0 + 6, "SELECT", F_TINY5_8, C["wood_5"], shadow=C["ink_0"], align="center", w=bt_x1 - bt_x0)

    verify_apollo(img, "D_dossier_drawer")
    return img


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    icons = {c["id"]: get_card_icon_64x42(c["id"]) for c in CARDS}

    variants = [
        ("A_tavern_draft.png", build_variant_a),
        ("B_arsenal_crate.png", build_variant_b),
        ("C_gilded_altar.png", build_variant_c),
        ("D_dossier_drawer.png", build_variant_d),
    ]
    for fname, fn in variants:
        im = fn(icons)
        out_path = OUT_DIR / fname
        im.save(out_path)
        print(f"Saved {out_path} ({im.size}, Apollo verified)")


if __name__ == "__main__":
    main()
