#!/usr/bin/env python3
"""Generate 4 distinct 512x288 Apollo-palette pixel-art variants (v2) for the main menu
Play screen mode tiles and icons, strictly preserving the authentic weathered chipped
stone slab style from Menu_Play.aseprite.

Outputs in docs/media/research/menu_play_tiles_v2/:
  A_classic_stone_chiseled.png    - Authentic chipped stone slab + colorful pixel icons
  B_monochrome_carved_relief.png  - Carved stone relief icons (gold when selected) on raw slab
  C_tinted_stone_veins.png        - Mode-tinted mineral stone lip & divider + item icons
  D_cracked_altar_stone.png       - Ancient cracked slate slab + rune divider + glowing emblems
"""

import math
import struct
import zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"
FONT_DIR = REPO / "client/Assets/Art/Fonts"
OUT_DIR = REPO / "docs/media/research/menu_play_tiles_v2"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 512, 288

HEX_PALETTE = [line.strip() for line in APOLLO_TXT.read_text().splitlines() if line.strip()]


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGB = [hex_rgb(h) for h in HEX_PALETTE]
PALETTE_SET = set(PALETTE_RGB)

C = {
    "blue_0": hex_rgb("#172038"),
    "blue_1": hex_rgb("#253a5e"),
    "blue_2": hex_rgb("#3c5e8b"),
    "blue_3": hex_rgb("#4f8fba"),
    "blue_4": hex_rgb("#73bed3"),
    "blue_5": hex_rgb("#a4dddb"),
    "green_0": hex_rgb("#19332d"),
    "green_1": hex_rgb("#25562e"),
    "green_2": hex_rgb("#468232"),
    "green_3": hex_rgb("#75a743"),
    "green_4": hex_rgb("#a8ca58"),
    "green_5": hex_rgb("#d0da91"),
    "wood_0": hex_rgb("#4d2b32"),
    "wood_1": hex_rgb("#7a4841"),
    "wood_2": hex_rgb("#ad7757"),
    "wood_3": hex_rgb("#c09473"),
    "wood_4": hex_rgb("#d7b594"),
    "wood_5": hex_rgb("#e7d5b3"),
    "gold_0": hex_rgb("#341c27"),
    "gold_1": hex_rgb("#602c2c"),
    "gold_2": hex_rgb("#884b2b"),
    "gold_3": hex_rgb("#be772b"),
    "gold_4": hex_rgb("#de9e41"),
    "gold_5": hex_rgb("#e8c170"),
    "red_0": hex_rgb("#241527"),
    "red_1": hex_rgb("#411d31"),
    "red_2": hex_rgb("#752438"),
    "red_3": hex_rgb("#a53030"),
    "red_4": hex_rgb("#cf573c"),
    "red_5": hex_rgb("#da863e"),
    "purp_0": hex_rgb("#1e1d39"),
    "purp_1": hex_rgb("#402751"),
    "purp_2": hex_rgb("#7a367b"),
    "purp_3": hex_rgb("#a23e8c"),
    "purp_4": hex_rgb("#c65197"),
    "purp_5": hex_rgb("#df84a5"),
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

BAYER4 = (
    np.array(
        [
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ],
        dtype=np.float32,
    )
    / 16.0
)

F_ITHACA_24 = ImageFont.truetype(str(FONT_DIR / "Ithaca-LVB75.ttf"), 24)
F_ITHACA_16 = ImageFont.truetype(str(FONT_DIR / "Ithaca-LVB75.ttf"), 16)
F_TINY5_8 = ImageFont.truetype(str(FONT_DIR / "Tiny5-Regular.ttf"), 8)

MODES = [
    {
        "id": "campaign",
        "title": "Campaign",
        "lines": ["0/15 freed", "Next: Keeper", "Story & cards"],
        "selected": False,
    },
    {
        "id": "time_limited",
        "title": "Time Limited",
        "lines": ["No turn limit", "Player timer", "Flag all mines"],
        "selected": False,
    },
    {
        "id": "classic",
        "title": "Classic",
        "lines": ["30s per turn", "Infinite turns", "First to flag"],
        "selected": True,
    },
    {
        "id": "tutorial",
        "title": "Tutorial",
        "lines": ["Learn rules,", "cards & basics", "on practice"],
        "selected": False,
    },
]


# ---------------------------------------------------------------------------
# Strict Apollo pixel helpers
# ---------------------------------------------------------------------------

def verify_apollo(img: Image.Image, name: str) -> None:
    arr = np.array(img.convert("RGB"))
    uniq = set(map(tuple, arr.reshape(-1, 3).tolist()))
    bad = uniq - PALETTE_SET
    if bad:
        raise AssertionError(f"{name}: {len(bad)} colors outside Apollo palette: {list(bad)[:5]}")


def crisp_draw(img: Image.Image) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    return d


def draw_text_centered(
    d: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    txt: str,
    font,
    color: tuple[int, int, int],
    shadow: tuple[int, int, int] | None = None,
) -> None:
    bbox = d.textbbox((0, 0), txt, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = int(round(cx - tw / 2 - bbox[0]))
    y = int(round(cy - th / 2 - bbox[1]))
    if shadow is not None:
        d.text((x, y + 1), txt, font=font, fill=shadow)
    d.text((x, y), txt, font=font, fill=color)


def draw_multiline_centered(
    d: ImageDraw.ImageDraw,
    cx: int,
    y_start: int,
    lines: list[str],
    font,
    color: tuple[int, int, int],
    line_h: int = 11,
    shadow: tuple[int, int, int] | None = None,
) -> None:
    for i, line in enumerate(lines):
        draw_text_centered(d, cx, y_start + i * line_h, line, font, color, shadow=shadow)


def fill_dither_v(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c_top: tuple[int, int, int],
    c_bot: tuple[int, int, int],
) -> None:
    arr = np.array(img)
    h = max(1, y1 - y0)
    for y in range(max(0, y0), min(img.height, y1)):
        t = (y - y0) / float(max(1, h - 1))
        row_b = BAYER4[y & 3]
        for x in range(max(0, x0), min(img.width, x1)):
            arr[y, x, :3] = c_bot if t > row_b[x & 3] else c_top
    img.paste(Image.fromarray(arr))


def add_dither_radial_glow(
    img: Image.Image,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    color: tuple[int, int, int],
    strength: float = 0.6,
    clip_rect: tuple[int, int, int, int] | None = None,
) -> None:
    arr = np.array(img)
    x0 = max(0, cx - rx)
    y0 = max(0, cy - ry)
    x1 = min(img.width, cx + rx + 1)
    y1 = min(img.height, cy + ry + 1)
    if clip_rect is not None:
        cx0, cy0, cx1, cy1 = clip_rect
        x0, y0 = max(x0, cx0), max(y0, cy0)
        x1, y1 = min(x1, cx1), min(y1, cy1)
    for y in range(y0, y1):
        dy = (y - cy) / float(max(1, ry))
        row_b = BAYER4[y & 3]
        for x in range(x0, x1):
            dx = (x - cx) / float(max(1, rx))
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 1.0:
                val = (1.0 - dist) * strength
                if val > row_b[x & 3]:
                    arr[y, x, :3] = color
    img.paste(Image.fromarray(arr))


def draw_centered_map(
    img: Image.Image,
    cx: int,
    cy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int]],
    scale: int = 1,
) -> None:
    d = crisp_draw(img)
    mh = len(rows) * scale
    mw = max(len(r) for r in rows) * scale
    ox = cx - mw // 2
    oy = cy - mh // 2
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in cmap:
                col = cmap[ch]
                if scale == 1:
                    d.point((ox + rx, oy + ry), fill=col)
                else:
                    d.rectangle(
                        [ox + rx * scale, oy + ry * scale, ox + (rx + 1) * scale - 1, oy + (ry + 1) * scale - 1],
                        fill=col,
                    )


# ---------------------------------------------------------------------------
# Shared Menu Chrome (Background, Top Nav, Bottom Buttons)
# ---------------------------------------------------------------------------

def make_menu_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_1"])
    arr = np.array(img)
    for y in range(H):
        for x in range(W):
            a = (x + y) % 18
            b = (x - y) % 18
            if a == 0 or b == 0:
                if (x + y) % 36 == 0 or (x - y) % 36 == 0:
                    arr[y, x] = C["red_1"]
                else:
                    arr[y, x] = C["purp_0"]
            elif a == 9 and b == 9:
                arr[y, x] = C["ink_3"]
    return Image.fromarray(arr)


def draw_top_nav(img: Image.Image) -> None:
    d = crisp_draw(img)
    d.rectangle([0, 0, W - 1, 22], fill=C["ink_1"])
    d.line([0, 22, W - 1, 22], fill=C["ink_4"])
    d.line([0, 23, W - 1, 23], fill=C["ink_0"])

    tabs = ["UNLOCKS", "DECK", "PLAY", "PROFILE", "SETTINGS"]
    tab_w = 72
    total_w = tab_w * len(tabs) + 4 * (len(tabs) - 1)
    sx = (W - total_w) // 2
    for i, label in enumerate(tabs):
        x0 = sx + i * (tab_w + 4)
        x1 = x0 + tab_w - 1
        active = label == "PLAY"
        if active:
            d.rectangle([x0, 2, x1, 21], fill=C["ink_2"])
            d.line([x0, 2, x1, 2], fill=C["gold_4"])
            d.line([x0, 3, x1, 3], fill=C["gold_3"])
            d.line([x0, 2, x0, 21], fill=C["gold_3"])
            d.line([x1, 2, x1, 21], fill=C["gold_3"])
            draw_text_centered(d, (x0 + x1) // 2, 12, label, F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
        else:
            d.rectangle([x0, 3, x1, 21], fill=C["ink_1"])
            d.line([x0, 3, x0, 21], fill=C["ink_3"])
            d.line([x1, 3, x1, 21], fill=C["ink_3"])
            draw_text_centered(d, (x0 + x1) // 2, 12, label, F_ITHACA_16, C["gray_0"], shadow=C["ink_0"])


def draw_bottom_controls(img: Image.Image) -> None:
    def stone_btn(x0: int, y0: int, x1: int, y1: int, label: str, font, gold: bool = False):
        d = crisp_draw(img)
        d.rectangle([x0 + 1, y0 + 2, x1 + 1, y1 + 2], fill=C["ink_0"])
        d.rectangle([x0, y0, x1, y1], fill=C["ink_3"])
        fill_dither_v(img, x0 + 2, y0 + 2, x1 - 1, y1 - 1, C["ink_3"], C["ink_2"])
        d = crisp_draw(img)
        if gold:
            d.rectangle([x0, y0, x1, y1], outline=C["gold_4"])
            d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=C["gold_5"])
            d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=C["gold_2"])
            draw_text_centered(d, (x0 + x1) // 2, (y0 + y1) // 2, label, font, C["gold_5"], shadow=C["ink_0"])
        else:
            d.rectangle([x0, y0, x1, y1], outline=C["ink_5"])
            d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=C["gray_0"])
            d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=C["ink_1"])
            draw_text_centered(d, (x0 + x1) // 2, (y0 + y1) // 2, label, font, C["white"], shadow=C["ink_0"])

    stone_btn(88, 232, 186, 254, "CREATE LOBBY", F_ITHACA_16, gold=True)
    stone_btn(198, 228, 314, 258, "SEARCH", F_ITHACA_24, gold=False)
    stone_btn(326, 232, 416, 254, "JOIN", F_ITHACA_16, gold=False)


# ---------------------------------------------------------------------------
# Authentic Weathered Stone Slab Renderer (faithful to Menu_Play.aseprite!)
# ---------------------------------------------------------------------------

# Organic jagged top-lip height profile (like the original Menu_Play.aseprite slab!)
TOP_LIP_PROFILE = [
    3, 4, 5, 5, 4, 4, 3, 3, 4, 5, 6, 6, 5, 4, 4, 3, 3, 4, 5, 6, 7, 7, 6, 5, 4, 4, 3, 3, 4, 5,
    5, 6, 6, 5, 5, 4, 3, 3, 4, 5, 6, 6, 5, 4, 4, 3, 4, 5, 5, 4, 4, 3, 3, 4, 5, 6, 5, 5, 4, 4,
    3, 3, 4, 5, 6, 6, 5, 4, 4, 3, 4, 5, 5, 4, 4, 3, 3, 4, 5, 5, 4, 4, 3, 3, 4, 4,
]

# Organic layered rock contour at bottom of slab (curves up from bottom-left & bottom-right)
def draw_authentic_stone_slab(
    img: Image.Image,
    x0: int,
    y0: int,
    w: int,
    h: int,
    div_offset: int,
    lip_hi: tuple[int, int, int],
    lip_mid: tuple[int, int, int],
    lip_lo: tuple[int, int, int],
    body_top: tuple[int, int, int],
    body_mid: tuple[int, int, int],
    body_dark: tuple[int, int, int],
    body_deep: tuple[int, int, int],
    right_edge_col: tuple[int, int, int] | None,
    right_edge_hi: tuple[int, int, int] | None,
    div_col: tuple[int, int, int],
    div_hi: tuple[int, int, int],
    seed: int = 0,
    cracks: bool = True,
    heavy_cracks: bool = False,
) -> None:
    """Draw the authentic Menu_Play.aseprite weathered stone slab with chipped top lip,
    layered organic rock contours at the bottom, horizontal divider, and asymmetric
    right-edge highlight when selected."""
    d = crisp_draw(img)
    x1 = x0 + w - 1
    y1 = y0 + h - 1

    # Soft cast shadow behind slab
    d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

    # Base slab fill
    d.rectangle([x0, y0, x1, y1], fill=body_mid)
    # Upper icon zone slightly darker/recessed like original
    d.rectangle([x0, y0, x1, y0 + div_offset], fill=body_top)

    # Organic layered stone erosion bands at bottom (signature of Menu_Play.aseprite!)
    arr = np.array(img)
    for dy in range(h):
        py = y0 + dy
        for dx in range(w):
            px = x0 + dx
            # Smooth wave curves rising near bottom-left and bottom-right
            t_x = dx / float(max(1, w - 1))
            wave1 = math.sin(t_x * 4.8 + seed * 1.1) * 4.0 + math.cos(t_x * 9.0 + seed) * 2.0
            edge_rise = (1.0 - min(t_x, 1.0 - t_x) * 2.0) ** 2 * 18.0
            dist_bot = (h - 1) - dy
            if dist_bot < 9 + wave1 + edge_rise * 0.45:
                arr[py, px] = body_deep
            elif dist_bot < 18 + wave1 * 1.1 + edge_rise * 0.85:
                arr[py, px] = body_dark
            # Subtle upper-left weathered shadow patch
            if dy > div_offset + 2 and dy < div_offset + 14:
                if dy < div_offset + 6 + int(math.sin(t_x * 6.0 + seed) * 1.5):
                    arr[py, px] = body_dark
    img.paste(Image.fromarray(arr))
    d = crisp_draw(img)

    # Left dark edge & subtle bottom edge
    d.line([x0, y0, x0, y1], fill=C["ink_0"])
    d.line([x0 + 1, y0 + 4, x0 + 1, y1 - 1], fill=body_deep)
    d.line([x0, y1, x1, y1], fill=C["ink_0"])

    # Chipped jagged top overhang lip (the exact Menu_Play.aseprite signature!)
    for dx in range(w):
        prof = TOP_LIP_PROFILE[(dx + seed * 13) % len(TOP_LIP_PROFILE)]
        px = x0 + dx
        # Topmost highlight pixel
        d.point((px, y0), fill=lip_hi)
        for k in range(1, prof):
            col = lip_mid if k < prof - 1 else lip_lo
            d.point((px, y0 + k), fill=col)
        # Deep overhang shadow directly beneath the chipped lip
        d.point((px, y0 + prof), fill=C["ink_0"])
        if prof >= 4:
            d.point((px, y0 + prof + 1), fill=body_deep)

    # Optional stone surface cracks & edge chips
    if cracks:
        # Subtle stone chips along left/right edges
        chip_ys = [y0 + 18 + (seed * 7) % 10, y0 + div_offset + 22 + (seed * 5) % 12, y1 - 24 - (seed * 3) % 8]
        for cy in chip_ys:
            d.point((x0 + 1, cy), fill=C["ink_0"])
            d.point((x0 + 2, cy + 1), fill=body_deep)
        # Small hairline stone crack near lower right or upper left
        cx_c = x0 + 12 + (seed * 11) % 14
        cy_c = y0 + div_offset + 10
        d.line([cx_c, cy_c, cx_c + 3, cy_c + 3], fill=body_deep)
        d.line([cx_c + 3, cy_c + 3, cx_c + 5, cy_c + 8], fill=body_deep)

    if heavy_cracks:
        # Deeper ancient slate fissures
        fx = x1 - 18 - (seed * 5) % 8
        fy = y0 + 10
        d.line([fx, fy, fx - 4, fy + 6], fill=C["ink_0"])
        d.line([fx - 4, fy + 6, fx - 2, fy + 11], fill=C["ink_0"])
        d.line([fx + 1, fy, fx - 3, fy + 6], fill=body_dark)

        fx2 = x0 + 10 + (seed * 7) % 10
        fy2 = y1 - 22
        d.line([fx2, fy2, fx2 + 5, fy2 + 5], fill=C["ink_0"])
        d.line([fx2 + 5, fy2 + 5, fx2 + 9, fy2 + 12], fill=C["ink_0"])
        d.line([fx2 + 5, fy2 + 5, fx2 + 3, fy2 + 10], fill=body_deep)

    # Right vertical bevel (gold when selected, dark slate when idle — exact original hallmark!)
    if right_edge_col is not None:
        d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=right_edge_col)
        d.line([x1, y0, x1, y1], fill=right_edge_hi or right_edge_col)
        # Subtle inner shadow next to gold right rim
        d.line([x1 - 2, y0 + 5, x1 - 2, y1 - 2], fill=body_deep)
    else:
        d.line([x1, y0 + 2, x1, y1], fill=C["ink_0"])
        d.line([x1 - 1, y0 + 4, x1 - 1, y1 - 1], fill=body_dark)

    # Signature flat horizontal divider bar separating icon zone & text zone
    div_y = y0 + div_offset
    d.line([x0 + 1, div_y, x1 - 1, div_y], fill=div_hi)
    d.line([x0 + 1, div_y + 1, x1 - 1, div_y + 1], fill=div_col)
    d.line([x0 + 1, div_y + 2, x1 - 1, div_y + 2], fill=C["ink_0"])


# ---------------------------------------------------------------------------
# PIXEL ART ICONS (Crisp native pixel art)
# ---------------------------------------------------------------------------

# Set A — Rich colorful pixel-art icons (no container box, sit directly on stone)
ICON_A_CAMPAIGN = [
    ".....oooooooooo.......",
    "....oGGGGGGGGGGoo.....",
    "...oGyyyyyyyyyyGGo....",
    "...oGyyPPPPPyyyGGo....",
    "..oGGyPppppPPyyGGoo...",
    "..oGyyPppRRpPyyyGoo...",
    "..oGyyPppRRpPyyGGoo...",
    "..oGyyPPppppPyyyGoo...",
    "..oGyyyyPPPPPyyGGoo...",
    ".oGGyyddyyddyyyyGoo...",
    ".oGyyydyRRydyyyyGoo...",
    ".oGyyyyRRRRyyyyGGoo...",
    ".oGyyyyyRRyyyyyyGoo...",
    ".oGyyyyRRRRyyyyGGoo...",
    ".oGyyyRRyyRRyyyyGoo...",
    ".oGyyyyyyyyyyyyGGoo...",
    ".oGyyydydydydyyyGoo...",
    ".oGyyyyyyyyyyyyyGoo...",
    ".oGGGGGGGGGGGGGGGoo...",
    "..oooooooooooooooo....",
]

ICON_A_TIME = [
    "...oooooooooooooooo...",
    "..oGGGGGGGGGGGGGGGGo..",
    "..oGyyyyyyyyyyyyyyGo..",
    "...oGGggggggggggGGo...",
    "....oGbbBBBBBBbbGo....",
    "....oGbBBccccBBbGo....",
    ".....oGbBccccBbGo.....",
    ".....oGbbBccBbbGo.....",
    "......oGbbccbbGo......",
    ".......oGbccbGo.......",
    "........oGccGo........",
    "........oGccGo........",
    ".......oGbccbbGo......",
    "......oGbbccbbbGo.....",
    ".....oGbbBccBBbbGo....",
    ".....oGbBccccBBbGo....",
    "....oGbBccccccBBbGo...",
    "....oGbccccccccBbGo...",
    "...oGGggggggggggGGo...",
    "..oGyyyyyyyyyyyyyyGo..",
    "..oGGGGGGGGGGGGGGGGo..",
    "...oooooooooooooooo...",
]

ICON_A_CLASSIC = [
    ".....oo...............",
    "....oGGo..............",
    "....oGGoooooooo.......",
    "....oGGoRRRRRRRo......",
    "....oGGoRrrrrRRRoo....",
    "....oGGoRrrrrRRRRRo...",
    "....oGGoRRRRRRRRRRo...",
    "....oGGoRRddRRRRRo....",
    "....oGGoRddddRRRo.....",
    "....oGGooooooooo......",
    "....oGGo..............",
    "....oGGo....oo........",
    "....oGGo..ooSSoo......",
    "....oGGo.oSSssSSo..o..",
    "....oGGooSSswwsSSooSo.",
    "....oGGoSSswwssSSSo...",
    "...ooGGooSSssssSSSo...",
    "..oSSGGSoSSsssSSSSo...",
    "..oSSGGSSoSSSSSSSo....",
    "...ooGGoo.ooSSSSoo....",
    ".....oo.....oooo......",
]

ICON_A_TUTORIAL = [
    "..oooooooooooooooooo..",
    ".oGGGGGGGGGGGGGGGGGGo.",
    ".oGyyGGGGGGGGGGGGyyGo.",
    "..ooGggggggggggggGoo..",
    "...oGppppppppppppGo...",
    "...oGpPPPPPpPPPPpGo...",
    "...oGppppppppppppGo...",
    "...oGpEEEEEEEEEEpGo...",
    "...oGppppppppppppGo...",
    "...oGpPPPPPPpPPppGo...",
    "...oGppppppppppppGo...",
    "...oGpPPPPpPPPPppGo...",
    "...oGppppppppppppGo...",
    "...oGpPPPPPppEEepGo...",
    "...oGpppppppeEEepGo...",
    "...oGpppppppeEEppGo...",
    "...oGppppppppppppGo...",
    "..ooGggggggggggggGoo..",
    ".oGyyGGGGGGGGGGGGyyGo.",
    ".oGGGGGGGGGGGGGGGGGGo.",
    "..oooooooooooooooooo..",
]


# Set B — Bold Carved Stone Relief Icons (monochrome light stone -> turns gold when selected!)
ICON_B_CAMPAIGN = [
    ".........oo.........",
    "........oHHo........",
    ".......oHwwHo.......",
    "....oo.oHLLHo.oo....",
    "...oHHooHLLHooHHo...",
    "....oHLLHwwHLLHo....",
    "..ooHLLwwHHwwLLHoo..",
    ".oHHwwLLHwwHLLwwHHo.",
    "..ooHLLwwHHwwLLHoo..",
    "....oHLLHwwHLLHo....",
    "...oHHooHLLHooHHo...",
    "....oo.oHLLHo.oo....",
    ".......oHLLHo.......",
    "........oHHo........",
    ".........oo.........",
    "...oooooooooooooo...",
    "..oHHHHHHHHHHHHHHo..",
    "..oLLLLLLLLLLLLLLo..",
    "...oooooooooooooo...",
]

ICON_B_TIME = [
    "..oooooooooooooooo..",
    ".oHHHHHHHHHHHHHHHHo.",
    ".oLLLLLLLLLLLLLLLLo.",
    "..ooLLooooooooLLoo..",
    "...oLLo..ww..oLLo...",
    "....oLLowwwwLLo.....",
    ".....oLLowwoLLo.....",
    "......oLLooLLo......",
    ".......oLwwLo.......",
    "........oHwo........",
    "........oHwo........",
    ".......oLwwLo.......",
    "......oLLwwLLo......",
    ".....oLLwwwwLLo.....",
    "....oLLwwwwwwLLo....",
    "...oLLwwwwwwwwLLo...",
    "..ooLLooooooooLLoo..",
    ".oHHHHHHHHHHHHHHHHo.",
    ".oLLLLLLLLLLLLLLLLo.",
    "..oooooooooooooooo..",
]

ICON_B_CLASSIC = [
    "....oo..............",
    "...oHHo.............",
    "...oHHooooooooo.....",
    "...oHHoHHHHHHHHo....",
    "...oHHoHwwwwHHHo....",
    "...oHHoHwwwHHHHHo...",
    "...oHHoHHHHHHHHHo...",
    "...oHHoHHLLLLHHo....",
    "...oHHooooooooo.....",
    "...oHHo.............",
    "...oHHo.....oo......",
    "...oHHo...ooLLoo....",
    "...oHHo..oLLwwLLo...",
    "...oHHo.oLLwwLLLLo..",
    "...oHHo.oLLLLLLLLo..",
    "..ooHHoo.oLLLLLLo...",
    ".oHHHHHHo.ooLLoo....",
    ".oLLLLLLo...oo......",
    "..oooooo............",
]

ICON_B_TUTORIAL = [
    "..ooooooo..ooooooo..",
    ".oHHHHHHHoOHHHHHHHo.",
    ".oHwwwwwHoOHwwwwwHo.",
    ".oHwLLLwHoOHwLLLwHo.",
    ".oHwwwwwHoOHwwwwwHo.",
    ".oHwLLLwHoOHwLLLwHo.",
    ".oHwwwwwHoOHwwwwwHo.",
    ".oHwLLwwHoOHwwLLwHo.",
    ".oHwwwwwHoOHwwwwwHo.",
    ".oHHHHHHHoOHHHHHHHo.",
    "..oooooooOOooooooo..",
    "....oHHHHHHHHHHo....",
    "....oLLLLLLLLLLo....",
    ".....oooooooooo.....",
]


# Set C — Tactile Item Icons (Lantern, Stopwatch, Sparking Mine+Flag, 2x2 Minesweeper Grid)
ICON_C_CAMPAIGN = [
    ".......oooooo.......",
    "......oGGGGGGoo.....",
    ".....oGyyyyyyGGo....",
    "......ooGGGGoo......",
    ".......oGbbGo.......",
    ".....ooGbbbbGoo.....",
    "....oGGbYYYYbGGo....",
    "....oGbYYwwYYbGo....",
    "....oGbYwwwwYbGo....",
    "....oGbYwwwwYbGo....",
    "....oGbYYwwYYbGo....",
    "....oGGbYYYYbGGo....",
    ".....ooGbbbbGoo.....",
    "....oGGGGGGGGGGoo...",
    "...oGyyGGGGGGyyGGo..",
    "...oGGGGGGGGGGGGGo..",
    "....ooooooooooooo...",
]

ICON_C_TIME = [
    "......oooooo......",
    ".....oGGGGGGoo....",
    ".......oGGo.......",
    "....ooooGGoooo....",
    "..ooGGGGGGGGGGoo..",
    ".oGGyyyyyyyyyyGGo.",
    "oGGyppppppppppyGGo",
    "oGypppppRRpppppyGo",
    "oGypppppRRpppppyGo",
    "oGypppppRRpppppyGo",
    "oGypppppGGggggpyGo",
    "oGyppppppppppppyGo",
    "oGGyppppppppppyGGo",
    ".oGGyyyyyyyyyyGGo.",
    "..ooGGGGGGGGGGoo..",
    "....oooooooooo....",
]

ICON_C_CLASSIC = [
    "........oYoo........",
    ".......oYwwYo.......",
    "........oRRo........",
    "......ooGGo.........",
    ".....oGGo...........",
    ".....oGGooooooo.....",
    ".....oGGoRRRRRRo....",
    ".....oGGoRrrrrRRo...",
    ".....oGGoRRRRRRRo...",
    ".....oGGoooooooo....",
    "...o.oGGo.....o.....",
    "..oSooSSoooo.oSo....",
    "...ooSSssssSSoo.....",
    ".ooSSsswwssssSSoo...",
    "oSSSswwssssssSSSo...",
    ".ooSSssssssssSSoo...",
    "...oSSssssssSSSo....",
    "..oSooSSSSSSooSo....",
    "...o...oooo...o.....",
]

ICON_C_TUTORIAL = [
    ".oooooooooooooooo.",
    "oSSSSSSSSSSSSSSSSo",
    "oSppppppSSppppppSo",
    "oSppBBppSSppRRppSo",
    "oSppBBppSSppRRRpSo",
    "oSppBBppSSppRpppSo",
    "oSppppppSSppRpppSo",
    "oSSSSSSSSSSSSSSSSo",
    "oSppppppSSppppppSo",
    "oSppGGppSSppYYppSo",
    "oSppGGppSSppYYppSo",
    "oSppGGppSSppppppSo",
    "oSppppppSSppppppSo",
    "oSSSSSSSSSSSSSSSSo",
    ".oooooooooooooooo.",
]


# Set D — Glowing Rune Emblems (Crown-Shield, Crystal Hourglass, Blazing Flag+Mine, Rune Scroll)
ICON_D_CAMPAIGN = [
    "...o....oo....o...",
    "..oYo..oYYo..oYo..",
    "..oYooooYYooooYo..",
    ".oYYGYYGwwGYYGYYo.",
    ".oYGRGYYYYYYGRGYo.",
    ".oYYYYYYYYYYYYYYo.",
    "..oGGGGGGGGGGGGo..",
    "..oGyyyyyyyyyyGo..",
    "...oooooooooooo...",
    "....oPPppppPPo....",
    ".....oPppppPo.....",
    "......oPppPo......",
    ".......oPPo.......",
    "........oo........",
]

ICON_D_TIME = [
    "...oooooooooooo...",
    "..oYYYYYYYYYYYYo..",
    "...ooGGGGGGGGoo...",
    "....oGccCCccGo....",
    "....oGcCwwCcGo....",
    ".....oGcwwcGo.....",
    "......oGccGo......",
    ".......oGwo.......",
    ".......oGwo.......",
    "......oGccGo......",
    ".....oGcwwcGo.....",
    "....oGcCwwCcGo....",
    "....oGcCCCCcGo....",
    "...ooGGGGGGGGoo...",
    "..oYYYYYYYYYYYYo..",
    "...oooooooooooo...",
]

ICON_D_CLASSIC = [
    ".....oo...........",
    "....oYYo..........",
    "....oYYoooooooo...",
    "....oYYoRRRRRRRo..",
    "....oYYoRYYRRRRRo.",
    "....oYYoRwwYRRRRo.",
    "....oYYoRYYRRRRo..",
    "....oYYoRRRRRRo...",
    "....oYYoooooooo...",
    "....oYYo..........",
    "....oYYo...oooo...",
    "....oYYo..oSSSSo..",
    "....oYYo.oSSwwSSo.",
    "....oYYo.oSssssSo.",
    "...ooYYoooSSssSSo.",
    "..oYYYYYYoSSSSSSo.",
    "...oooooo..oooo...",
]

ICON_D_TUTORIAL = [
    "....oooooooooo....",
    "..ooEEEEEEEEEEoo..",
    ".oEEeewwwwwwEEeeo.",
    ".oEeEEeeeeeeEEeeo.",
    ".oEeeEewEEweEeeeo.",
    ".oEeeEeEEEEeEeeeo.",
    ".oEeeEewEEweEeeeo.",
    ".oEeEEeeeeeeEEeeo.",
    ".oEEeewwwwwwEEeeo.",
    "..ooEEEEEEEEEEoo..",
    "...oGGGGGGGGGGoo..",
    "..oGyyyyyyyyyyGGo.",
    "...ooooooooooooo..",
]


# ---------------------------------------------------------------------------
# VARIANT A — Classic Chipped Stone + Colorful Pixel Icons
# ---------------------------------------------------------------------------

def render_variant_a() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 84, 138
    gap = 14
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 48
    div_off = 46

    cmap_a = {
        "o": C["ink_0"],
        "G": C["gold_3"],
        "g": C["gold_2"],
        "y": C["gold_5"],
        "P": C["wood_4"],
        "p": C["wood_5"],
        "d": C["wood_2"],
        "R": C["red_4"],
        "r": C["red_5"],
        "b": C["blue_2"],
        "B": C["blue_3"],
        "c": C["blue_5"],
        "S": C["ink_4"],
        "s": C["ink_5"],
        "w": C["white"],
        "E": C["green_4"],
        "e": C["green_3"],
    }

    icons = {
        "campaign": ICON_A_CAMPAIGN,
        "time_limited": ICON_A_TIME,
        "classic": ICON_A_CLASSIC,
        "tutorial": ICON_A_TUTORIAL,
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2

        draw_authentic_stone_slab(
            img,
            x0,
            y0,
            tw,
            th,
            div_off,
            lip_hi=C["gold_5"] if sel else C["gray_1"],
            lip_mid=C["gold_4"] if sel else C["gray_0"],
            lip_lo=C["gold_3"] if sel else C["ink_5"],
            body_top=C["ink_2"],
            body_mid=C["ink_3"],
            body_dark=C["ink_2"],
            body_deep=C["ink_1"],
            right_edge_col=C["gold_3"] if sel else None,
            right_edge_hi=C["gold_4"] if sel else None,
            div_col=C["gold_3"] if sel else C["ink_5"],
            div_hi=C["gold_5"] if sel else C["gray_0"],
            seed=i + 1,
            cracks=True,
        )

        # Subtle warm glow behind icon only on selected slab
        if sel:
            add_dither_radial_glow(
                img,
                cx,
                y0 + 25,
                22,
                16,
                C["gold_2"],
                strength=0.65,
                clip_rect=(x0 + 3, y0 + 7, x0 + tw - 4, y0 + div_off - 1),
            )

        draw_centered_map(img, cx, y0 + 26, icons[m["id"]], cmap_a, scale=1)

        d = crisp_draw(img)
        draw_text_centered(d, cx, y0 + div_off + 14, m["title"], F_ITHACA_16, C["gold_5"] if sel else C["white"], shadow=C["ink_0"])
        draw_multiline_centered(d, cx, y0 + div_off + 36, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "A_classic_stone_chiseled")
    return img


# ---------------------------------------------------------------------------
# VARIANT B — Raw Stone Slab + Carved Relief Icons (Monochrome -> Gold on Selected)
# ---------------------------------------------------------------------------

def render_variant_b() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 84, 138
    gap = 14
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 48
    div_off = 46

    cmap_idle = {
        "o": C["ink_0"],
        "O": C["ink_1"],
        "w": C["white"],
        "H": C["gray_2"],
        "L": C["gray_0"],
    }
    cmap_sel = {
        "o": C["ink_0"],
        "O": C["gold_1"],
        "w": C["white"],
        "H": C["gold_5"],
        "L": C["gold_3"],
    }

    icons = {
        "campaign": ICON_B_CAMPAIGN,
        "time_limited": ICON_B_TIME,
        "classic": ICON_B_CLASSIC,
        "tutorial": ICON_B_TUTORIAL,
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2

        draw_authentic_stone_slab(
            img,
            x0,
            y0,
            tw,
            th,
            div_off,
            lip_hi=C["gold_5"] if sel else C["gray_1"],
            lip_mid=C["gold_4"] if sel else C["gray_0"],
            lip_lo=C["gold_3"] if sel else C["ink_5"],
            body_top=C["ink_2"],
            body_mid=C["ink_3"],
            body_dark=C["ink_2"],
            body_deep=C["ink_1"],
            right_edge_col=C["gold_3"] if sel else None,
            right_edge_hi=C["gold_4"] if sel else None,
            div_col=C["gold_3"] if sel else C["ink_5"],
            div_hi=C["gold_5"] if sel else C["gray_0"],
            seed=i + 5,
            cracks=True,
        )

        # Subtle carved stone recess lines on left/right of icon zone
        d = crisp_draw(img)
        d.line([x0 + 6, y0 + 10, x0 + 6, y0 + div_off - 4], fill=C["ink_1"])
        d.line([x0 + tw - 7, y0 + 10, x0 + tw - 7, y0 + div_off - 4], fill=C["ink_4"] if not sel else C["gold_2"])

        if sel:
            add_dither_radial_glow(
                img,
                cx,
                y0 + 26,
                20,
                14,
                C["gold_2"],
                strength=0.55,
                clip_rect=(x0 + 7, y0 + 8, x0 + tw - 8, y0 + div_off - 2),
            )

        draw_centered_map(img, cx, y0 + 26, icons[m["id"]], cmap_sel if sel else cmap_idle, scale=1)

        d = crisp_draw(img)
        draw_text_centered(d, cx, y0 + div_off + 14, m["title"], F_ITHACA_16, C["gold_5"] if sel else C["gray_2"], shadow=C["ink_0"])
        draw_multiline_centered(d, cx, y0 + div_off + 36, m["lines"], F_TINY5_8, C["gold_4"] if sel else C["gray_0"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "B_monochrome_carved_relief")
    return img


# ---------------------------------------------------------------------------
# VARIANT C — Mode-Tinted Stone Veins + Tactile Item Icons
# ---------------------------------------------------------------------------

def render_variant_c() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 84, 138
    gap = 14
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 48
    div_off = 46

    cmap_c = {
        "o": C["ink_0"],
        "G": C["gold_3"],
        "g": C["gold_2"],
        "y": C["gold_5"],
        "Y": C["gold_4"],
        "b": C["blue_3"],
        "B": C["blue_4"],
        "w": C["white"],
        "p": C["wood_5"],
        "R": C["red_4"],
        "r": C["red_5"],
        "S": C["ink_5"],
        "s": C["ink_4"],
    }

    # Each mode has its own subtle mineral vein tint on the stone lip & divider (gold overrides when selected)
    mode_cfg = {
        "campaign": (ICON_C_CAMPAIGN, C["purp_5"], C["purp_3"], C["purp_2"], C["purp_1"]),
        "time_limited": (ICON_C_TIME, C["blue_5"], C["blue_4"], C["blue_2"], C["blue_1"]),
        "classic": (ICON_C_CLASSIC, C["red_5"], C["red_4"], C["red_2"], C["red_1"]),
        "tutorial": (ICON_C_TUTORIAL, C["green_5"], C["green_3"], C["green_2"], C["green_1"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2
        icon_rows, m_hi, m_mid, m_lo, m_glow = mode_cfg[m["id"]]

        draw_authentic_stone_slab(
            img,
            x0,
            y0,
            tw,
            th,
            div_off,
            lip_hi=C["gold_5"] if sel else m_hi,
            lip_mid=C["gold_4"] if sel else m_mid,
            lip_lo=C["gold_3"] if sel else m_lo,
            body_top=C["ink_2"],
            body_mid=C["ink_3"],
            body_dark=C["ink_2"],
            body_deep=C["ink_1"],
            right_edge_col=C["gold_3"] if sel else None,
            right_edge_hi=C["gold_4"] if sel else None,
            div_col=C["gold_3"] if sel else m_lo,
            div_hi=C["gold_5"] if sel else m_mid,
            seed=i + 9,
            cracks=True,
        )

        # Subtle mode-tinted glow behind each item icon
        add_dither_radial_glow(
            img,
            cx,
            y0 + 26,
            20,
            15,
            C["gold_2"] if sel else m_glow,
            strength=0.7 if sel else 0.5,
            clip_rect=(x0 + 3, y0 + 7, x0 + tw - 4, y0 + div_off - 1),
        )

        draw_centered_map(img, cx, y0 + 26, icon_rows, cmap_c, scale=1)

        d = crisp_draw(img)
        draw_text_centered(d, cx, y0 + div_off + 14, m["title"], F_ITHACA_16, C["gold_5"] if sel else C["white"], shadow=C["ink_0"])
        draw_multiline_centered(d, cx, y0 + div_off + 36, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "C_tinted_stone_veins")
    return img


# ---------------------------------------------------------------------------
# VARIANT D — Ancient Cracked Slate + Rune Divider + Glowing Emblems
# ---------------------------------------------------------------------------

def render_variant_d() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 84, 138
    gap = 14
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 48
    div_off = 48

    cmap_d = {
        "o": C["ink_0"],
        "Y": C["gold_5"],
        "G": C["gold_4"],
        "y": C["gold_3"],
        "w": C["white"],
        "R": C["red_4"],
        "c": C["blue_4"],
        "C": C["blue_5"],
        "P": C["purp_2"],
        "p": C["purp_4"],
        "S": C["ink_5"],
        "s": C["ink_4"],
        "E": C["green_4"],
        "e": C["green_3"],
    }

    emblems = {
        "campaign": (ICON_D_CAMPAIGN, C["gold_2"], C["gold_4"]),
        "time_limited": (ICON_D_TIME, C["blue_1"], C["blue_4"]),
        "classic": (ICON_D_CLASSIC, C["red_2"], C["red_4"]),
        "tutorial": (ICON_D_TUTORIAL, C["green_1"], C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        cx = x0 + tw // 2
        icon_rows, aura_lo, aura_hi = emblems[m["id"]]

        draw_authentic_stone_slab(
            img,
            x0,
            y0,
            tw,
            th,
            div_off,
            lip_hi=C["gold_5"] if sel else C["gray_0"],
            lip_mid=C["gold_4"] if sel else C["ink_5"],
            lip_lo=C["gold_2"] if sel else C["ink_4"],
            body_top=C["ink_1"],
            body_mid=C["ink_2"],
            body_dark=C["ink_1"],
            body_deep=C["ink_0"],
            right_edge_col=C["gold_3"] if sel else None,
            right_edge_hi=C["gold_5"] if sel else None,
            div_col=C["gold_2"] if sel else C["ink_4"],
            div_hi=C["gold_5"] if sel else C["ink_5"],
            seed=i + 17,
            cracks=True,
            heavy_cracks=True,
        )

        # Glowing aura behind emblem
        add_dither_radial_glow(
            img,
            cx,
            y0 + 27,
            24 if sel else 18,
            17 if sel else 14,
            C["gold_2"] if sel else aura_lo,
            strength=0.8 if sel else 0.55,
            clip_rect=(x0 + 3, y0 + 7, x0 + tw - 4, y0 + div_off - 1),
        )
        if sel:
            # Golden glowing vein cracking down from top lip
            d = crisp_draw(img)
            d.line([cx - 16, y0 + 5, cx - 12, y0 + 11], fill=C["gold_4"])
            d.line([cx - 12, y0 + 11, cx - 14, y0 + 16], fill=C["gold_3"])

        draw_centered_map(img, cx, y0 + 27, icon_rows, cmap_d, scale=1)

        d = crisp_draw(img)
        # Small rune diamond notched into the stone divider
        div_y = y0 + div_off
        d.polygon(
            [(cx, div_y - 3), (cx + 4, div_y), (cx, div_y + 3), (cx - 4, div_y)],
            fill=C["gold_5"] if sel else aura_hi,
            outline=C["ink_0"],
        )

        draw_text_centered(d, cx, y0 + div_off + 15, m["title"], F_ITHACA_16, C["gold_5"] if sel else C["white"], shadow=C["ink_0"])
        draw_multiline_centered(d, cx, y0 + div_off + 37, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_0"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "D_cracked_altar_stone")
    return img


def main() -> None:
    variants = [
        ("A_classic_stone_chiseled.png", render_variant_a),
        ("B_monochrome_carved_relief.png", render_variant_b),
        ("C_tinted_stone_veins.png", render_variant_c),
        ("D_cracked_altar_stone.png", render_variant_d),
    ]
    for fname, fn in variants:
        out = OUT_DIR / fname
        img = fn()
        img.save(out)
        print(f"Saved {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
