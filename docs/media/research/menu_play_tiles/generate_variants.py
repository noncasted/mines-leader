#!/usr/bin/env python3
"""Generate 4 distinct 512x288 Apollo-palette pixel-art variants for the main menu
Play screen mode tiles and icons (Campaign, Time Limited, Classic, Tutorial).

Outputs in docs/media/research/menu_play_tiles/:
  A_carved_steles.png    - Carved stone steles with recessed niches & colorful pixel icons
  B_heraldic_banners.png - Hanging cloth banners with mode-colored crests & shield emblems
  C_brass_dossier.png    - Riveted iron/brass tactical plates with crisp item icons
  D_obsidian_relics.png  - Obsidian runic tablets with gold filigree & glowing relic icons
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"
FONT_DIR = REPO / "client/Assets/Art/Fonts"
OUT_DIR = REPO / "docs/media/research/menu_play_tiles"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 512, 288

# Exact 46-color Apollo palette
HEX_PALETTE = [line.strip() for line in APOLLO_TXT.read_text().splitlines() if line.strip()]


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGB = [hex_rgb(h) for h in HEX_PALETTE]
PALETTE_SET = set(PALETTE_RGB)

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
F_M5X7_16 = ImageFont.truetype(str(FONT_DIR / "m5x7.ttf"), 16)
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
    rgb = img.convert("RGB")
    arr = np.array(rgb)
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
) -> tuple[int, int]:
    bbox = d.textbbox((0, 0), txt, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = int(round(cx - tw / 2 - bbox[0]))
    y = int(round(cy - th / 2 - bbox[1]))
    if shadow is not None:
        d.text((x, y + 1), txt, font=font, fill=shadow)
    d.text((x, y), txt, font=font, fill=color)
    return tw, th


def draw_multiline_centered(
    d: ImageDraw.ImageDraw,
    cx: int,
    y_start: int,
    lines: list[str],
    font,
    color: tuple[int, int, int],
    line_h: int = 10,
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
    strength: float = 0.65,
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


def draw_pixel_map(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int]],
    scale: int = 1,
) -> None:
    d = crisp_draw(img)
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


def draw_centered_map(
    img: Image.Image,
    cx: int,
    cy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int]],
    scale: int = 1,
) -> None:
    mh = len(rows) * scale
    mw = max(len(r) for r in rows) * scale
    draw_pixel_map(img, cx - mw // 2, cy - mh // 2, rows, cmap, scale=scale)


# ---------------------------------------------------------------------------
# Shared Menu Chrome (Background, Top Nav, Bottom Lobby/Search Controls)
# ---------------------------------------------------------------------------

def make_menu_bg() -> Image.Image:
    """Authentic Mines Leader dark diamond-lattice menu backdrop."""
    img = Image.new("RGB", (W, H), C["ink_1"])
    arr = np.array(img)
    for y in range(H):
        for x in range(W):
            # Subtle diamond lattice (period 16) matching Menu_Backgrounds
            a = (x + y) % 18
            b = (x - y) % 18
            if a == 0 or b == 0:
                if (x + y) % 36 == 0 or (x - y) % 36 == 0:
                    arr[y, x] = C["red_1"]
                else:
                    arr[y, x] = C["purp_0"]
            elif (a == 9 and b == 9):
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
    """Approved B_stone_bastion bottom action bar (Create Lobby, Search, Join)."""
    d = crisp_draw(img)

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

    # Create Lobby (left), Search (center), Join (right)
    stone_btn(88, 232, 186, 254, "CREATE LOBBY", F_ITHACA_16, gold=True)
    stone_btn(198, 228, 314, 258, "SEARCH", F_ITHACA_24, gold=False)
    stone_btn(326, 232, 416, 254, "JOIN", F_ITHACA_16, gold=False)


# ---------------------------------------------------------------------------
# PIXEL ART ICONS (Hand-crafted deterministic sprites)
# ---------------------------------------------------------------------------

# --- Set A: Rich colored pixel-art icons (16x16 drawn at 2x = 32x32, or native 24x24..28x28) ---
# Drawing at native 1:1 (24x24 / 26x26) keeps pixel density identical to the 512x288 menu!

ICON_A_CAMPAIGN = [
    "......oooooooooo........",
    ".....oGGGGGGGGGGoo......",
    "....oGyyyyyyyyyyGGo.....",
    "....oGyyPPPPPyyyGGo.....",
    "...oGGyPppppPPyyGGoo....",
    "...oGyyPppRRpPyyyGoo....",
    "...oGyyPppRRpPyyGGoo....",
    "...oGyyPPppppPyyyGoo....",
    "...oGyyyyPPPPPyyGGoo....",
    "..oGGyyddyyddyyyyGoo....",
    "..oGyyydyRRydyyyyGoo....",
    "..oGyyyyRRRRyyyyGGoo....",
    "..oGyyyyyRRyyyyyyGoo....",
    "..oGyyyyRRRRyyyyGGoo....",
    "..oGyyyRRyyRRyyyyGoo....",
    "..oGyyyyyyyyyyyyGGoo....",
    ".oGGyydydydydyyyyGoo....",
    ".oGyyyyyyyyyyyyyyGoo....",
    ".oGyyyyyyyyyyyyyyGoo....",
    ".oGyyyyyyyyyyyyyyGoo....",
    ".oGGGGGGGGGGGGGGGGoo....",
    "..ooooooooooooooooo.....",
]

ICON_A_TIME = [
    "....oooooooooooooooo....",
    "...oGGGGGGGGGGGGGGGGo...",
    "...oGyyyyyyyyyyyyyyGo...",
    "....oGGggggggggggGGo....",
    ".....oGbbBBBBBBbbGo.....",
    ".....oGbBBccccBBbGo.....",
    "......oGbBccccBbGo......",
    "......oGbbBccBbbGo......",
    ".......oGbbccbbGo.......",
    "........oGbccbGo........",
    ".........oGccGo.........",
    ".........oGccGo.........",
    "........oGbccbbGo.......",
    ".......oGbbccbbbGo......",
    "......oGbbBccBBbbGo.....",
    "......oGbBccccBBbGo.....",
    ".....oGbBccccccBBbGo....",
    ".....oGbccccccccBbGo....",
    "....oGGggggggggggGGo....",
    "...oGyyyyyyyyyyyyyyGo...",
    "...oGGGGGGGGGGGGGGGGo...",
    "....oooooooooooooooo....",
]

ICON_A_CLASSIC = [
    "......oo................",
    ".....oGGo...............",
    ".....oGGoooooooo........",
    ".....oGGoRRRRRRRo.......",
    ".....oGGoRrrrrRRRoo.....",
    ".....oGGoRrrrrRRRRRo....",
    ".....oGGoRRRRRRRRRRo....",
    ".....oGGoRRddRRRRRo.....",
    ".....oGGoRddddRRRo......",
    ".....oGGooooooooo.......",
    ".....oGGo...............",
    ".....oGGo....oo.........",
    ".....oGGo..ooSSoo.......",
    ".....oGGo.oSSssSSo..o...",
    ".....oGGooSSswwsSSooSo..",
    ".....oGGoSSswwssSSSo....",
    "....ooGGooSSssssSSSo....",
    "...oSSGGSoSSsssSSSSo....",
    "...oSSGGSSoSSSSSSSo.....",
    "....ooGGoo.ooSSSSoo.....",
    "......oo.....oooo.......",
]

ICON_A_TUTORIAL = [
    "...oooooooooooooooooo...",
    "..oGGGGGGGGGGGGGGGGGGo..",
    "..oGyyGGGGGGGGGGGGyyGo..",
    "...ooGggggggggggggGoo...",
    "....oGppppppppppppGo....",
    "....oGpPPPPPpPPPPpGo....",
    "....oGppppppppppppGo....",
    "....oGpEEEEEEEEEEpGo....",
    "....oGppppppppppppGo....",
    "....oGpPPPPPPpPPppGo....",
    "....oGppppppppppppGo....",
    "....oGpPPPPpPPPPppGo....",
    "....oGppppppppppppGo....",
    "....oGpPPPPPppEEepGo....",
    "....oGpppppppeEEepGo....",
    "....oGpppppppeEEppGo....",
    "....oGppppppppppppGo....",
    "...ooGggggggggggggGoo...",
    "..oGyyGGGGGGGGGGGGyyGo..",
    "..oGGGGGGGGGGGGGGGGGGo..",
    "...oooooooooooooooooo...",
]


# --- Set B: Heraldic Shields (24x26) ---

def draw_heraldic_shield(
    img: Image.Image,
    cx: int,
    cy: int,
    fill_hi: tuple[int, int, int],
    fill_lo: tuple[int, int, int],
    rim_hi: tuple[int, int, int],
    rim_lo: tuple[int, int, int],
    emblem_rows: list[str],
    emblem_cmap: dict[str, tuple[int, int, int]],
) -> None:
    d = crisp_draw(img)
    w, h = 28, 30
    x0 = cx - w // 2
    y0 = cy - h // 2
    # Shield silhouette: flat top with slight crown, straight sides, pointed bottom
    for dy in range(h):
        if dy < 16:
            half = w // 2
        else:
            t = (dy - 15) / float(h - 15)
            half = max(1, int(round((w // 2) * (1.0 - t * t))))
        xl = cx - half
        xr = cx + half
        # Outer ink outline
        d.line([xl - 1, y0 + dy, xr + 1, y0 + dy], fill=C["ink_0"])
    # Fill interior
    for dy in range(1, h - 1):
        if dy < 16:
            half = w // 2 - 1
        else:
            t = (dy - 15) / float(h - 15)
            half = max(0, int(round((w // 2 - 1) * (1.0 - t * t))))
        xl = cx - half
        xr = cx + half
        rim_col = rim_hi if dy < 10 else rim_lo
        d.line([xl, y0 + dy, xr, y0 + dy], fill=rim_col)
        if half >= 2 and dy >= 2 and dy < h - 2:
            col = fill_hi if dy < 14 else fill_lo
            d.line([xl + 2, y0 + dy, xr - 2, y0 + dy], fill=col)
    # Subtle heraldic diagonal sheen
    for dy in range(3, 14):
        d.point((cx - 7 + dy // 2, y0 + dy), fill=rim_hi)
    # Emblem inside shield
    draw_centered_map(img, cx, cy - 1, emblem_rows, emblem_cmap, scale=1)


EMB_B_CAMPAIGN = [
    "....o....o....o....",
    "...oYo..oYo..oYo...",
    "...oYooooYooooYo...",
    "..oYYGYYGYYGYYGYo..",
    "..oYGRGYYYYGRGGYo..",
    "..oYYYYYYYYYYYYYo..",
    "...oGGGGGGGGGGGo...",
    "...oGyyyyyyyyyGo...",
    "....ooooooooooo....",
    ".....oPpppppPo.....",
    "....oPpppppppPo....",
    ".....ooooooooo.....",
]

EMB_B_TIME = [
    "..ooooooooooo..",
    ".oGGGGGGGGGGGo.",
    "..oGbbBBBbbGo..",
    "...oGbCCCbGo...",
    "....oGbCbGo....",
    ".....oGCo......",
    ".....oGCo......",
    "....oGbCbGo....",
    "...oGbCCCbGo...",
    "..oGbCCCCCbGo..",
    ".oGGGGGGGGGGGo.",
    "..ooooooooooo..",
]

EMB_B_CLASSIC = [
    "....oo.........",
    "...oGGo........",
    "...oGGooooooo..",
    "...oGGoRRRRRRo.",
    "...oGGoRrrRRRo.",
    "...oGGoRRRRRRo.",
    "...oGGooooooo..",
    "...oGGo...oo...",
    "...oGGo..oSSo..",
    "...oGGo.oSwwSo.",
    "...oGGo.oSSSSo.",
    "...oGGo..oooo..",
    "....oo.........",
]

EMB_B_TUTORIAL = [
    "..oooooo.oooooo..",
    ".oPPPPPPoPPPPPPo.",
    ".oPpppppPpppppPo.",
    ".oPpDDDpPpDDDpPo.",
    ".oPpppppPpppppPo.",
    ".oPpDDDpPpDDDpPo.",
    ".oPpppppPpppppPo.",
    ".oPpDDppPppDDpPo.",
    ".oPpppppPpppppPo.",
    "..oooooo.oooooo..",
    "...oGGGGGGGGGo...",
    "....ooooooooo....",
]


# --- Set C: Brass Tactical / Sapper Item Icons (26x24) ---

ICON_C_CAMPAIGN = [
    "........oooooo........",
    ".......oGGGGGGoo......",
    "......oGyyyyyyGGo.....",
    ".......ooGGGGoo.......",
    "........oGbbGo........",
    "......ooGbbbbGoo......",
    ".....oGGbYYYYbGGo.....",
    ".....oGbYYwwYYbGo.....",
    ".....oGbYwwwwYbGo.....",
    ".....oGbYwwwwYbGo.....",
    ".....oGbYYwwYYbGo.....",
    ".....oGGbYYYYbGGo.....",
    "......ooGbbbbGoo......",
    ".....oGGGGGGGGGGoo....",
    "....oGyyGGGGGGyyGGo...",
    "....oGGGGGGGGGGGGGo...",
    ".....ooooooooooooo....",
]

ICON_C_TIME = [
    ".......oooooo.......",
    "......oGGGGGGoo.....",
    "........oGGo........",
    ".....ooooGGoooo.....",
    "...ooGGGGGGGGGGoo...",
    "..oGGyyyyyyyyyyGGo..",
    ".oGGyppppppppppyGGo.",
    ".oGypppppRRpppppyGo.",
    "oGGypppppRRpppppyGGo",
    "oGyppppppRRppppppyGo",
    "oGyppppppGGggggppyGo",
    "oGyppppppppppppppyGo",
    "oGGyppppppppppppyGGo",
    ".oGyppppppppppppyGo.",
    ".oGGyppppppppppyGGo.",
    "..oGGyyyyyyyyyyGGo..",
    "...ooGGGGGGGGGGoo...",
    ".....oooooooooo.....",
]

ICON_C_CLASSIC = [
    ".........oYoo.........",
    "........oYwwYo........",
    ".........oRRo.........",
    ".......ooGGo..........",
    "......oGGo............",
    "......oGGooooooo......",
    "......oGGoRRRRRRo.....",
    "......oGGoRrrrrRRo....",
    "......oGGoRRRRRRRo....",
    "......oGGoooooooo.....",
    "....o.oGGo.....o......",
    "...oSooSSoooo.oSo.....",
    "....ooSSssssSSoo......",
    "..ooSSsswwssssSSoo....",
    ".oSSSswwssssssSSSo....",
    "..ooSSssssssssSSoo....",
    "....oSSssssssSSSo.....",
    "...oSooSSSSSSooSo.....",
    "....o...oooo...o......",
]

ICON_C_TUTORIAL = [
    "..oooooooooooooooo..",
    ".oSSSSSSSSSSSSSSSSo.",
    ".oSppppppSSppppppSo.",
    ".oSppBBppSSppRRppSo.",
    ".oSppBBppSSppRRRpSo.",
    ".oSppBBppSSppRpppSo.",
    ".oSppppppSSppRpppSo.",
    ".oSSSSSSSSSSSSSSSSo.",
    ".oSppppppSSppppppSo.",
    ".oSppGGppSSppYYppSo.",
    ".oSppGGppSSppYYppSo.",
    ".oSppGGppSSppppppSo.",
    ".oSppppppSSppppppSo.",
    ".oSSSSSSSSSSSSSSSSo.",
    "..oooooooooooooooo..",
]


# --- Set D: Obsidian Glowing Relics (24x24) ---

ICON_D_CAMPAIGN = [
    "..........oo..........",
    ".........oYYo.........",
    "........oYwwYo........",
    "........oYRRRo........",
    ".......oYYRRYYo.......",
    "....oo.oYYRRYYo.oo....",
    "...oYYooYGGGGYooYYo...",
    "....oYYYYGwwGYYYYo....",
    "..ooYGGGGwRRwGGGGYoo..",
    ".oYYwwGGRRwwRRGGwwYYo.",
    "..ooYGGGGwRRwGGGGYoo..",
    "....oYYYYGwwGYYYYo....",
    "...oYYooYGGGGYooYYo...",
    "....oo.oYYbbYYo.oo....",
    ".......oYYbbYYo.......",
    "........oYbbbYo.......",
    "........oYwwYo........",
    ".........oYYo.........",
    "..........oo..........",
]

ICON_D_TIME = [
    "....oooooooooooo....",
    "...oYYYYYYYYYYYYo...",
    "....ooGGGGGGGGoo....",
    ".....oGccCCccGo.....",
    ".....oGcCwwCcGo.....",
    "......oGcwwcGo......",
    ".......oGccGo.......",
    "........oGwo........",
    "........oGwo........",
    ".......oGccGo.......",
    "......oGcwwcGo......",
    ".....oGcCwwCcGo.....",
    ".....oGcCCCCcGo.....",
    "....ooGGGGGGGGoo....",
    "...oYYYYYYYYYYYYo...",
    "....oooooooooooo....",
]

ICON_D_CLASSIC = [
    "......oo............",
    ".....oYYo...........",
    ".....oYYoooooooo....",
    ".....oYYoRRRRRRRo...",
    ".....oYYoRYYRRRRRo..",
    ".....oYYoRwwYRRRRo..",
    ".....oYYoRYYRRRRo...",
    ".....oYYoRRRRRRo....",
    ".....oYYoooooooo....",
    ".....oYYo...........",
    ".....oYYo...oooo....",
    ".....oYYo..oPPPPo...",
    ".....oYYo.oPPppPPo..",
    ".....oYYo.oPpppPPo..",
    "....ooYYoooPPppPPo..",
    "...oYYYYYYoPPPPPPo..",
    "....oooooo..oooo....",
]

ICON_D_TUTORIAL = [
    ".....oooooooooo.....",
    "...ooEEEEEEEEEEoo...",
    "..oEEeewwwwwwEEeeo..",
    "..oEeEEeeeeeeEEeeo..",
    "..oEeeEewEEweEeeeo..",
    "..oEeeEeEEEEeEeeeo..",
    "..oEeeEewEEweEeeeo..",
    "..oEeEEeeeeeeEEeeo..",
    "..oEEeewwwwwwEEeeo..",
    "...ooEEEEEEEEEEoo...",
    "....oGGGGGGGGGGoo...",
    "...oGyyyyyyyyyyGGo..",
    "....ooooooooooooo...",
]


# ---------------------------------------------------------------------------
# VARIANT A — Carved Stone Steles (Menu_Play evolution, recessed niches, rich icons)
# ---------------------------------------------------------------------------

def render_variant_a() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    # 4 tiles centered horizontally
    tw, th = 90, 144
    gap = 12
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 44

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
        "campaign": (ICON_A_CAMPAIGN, C["gold_2"], C["gold_4"]),
        "time_limited": (ICON_A_TIME, C["blue_1"], C["blue_4"]),
        "classic": (ICON_A_CLASSIC, C["red_2"], C["red_4"]),
        "tutorial": (ICON_A_TUTORIAL, C["green_1"], C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        x1 = x0 + tw - 1
        y1 = y0 + th - 1
        cx = (x0 + x1) // 2

        d = crisp_draw(img)
        # Drop shadow
        d.rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], fill=C["ink_0"])

        # Chamfered stone slab body
        body_top = C["ink_3"] if not sel else C["blue_0"]
        body_bot = C["ink_2"] if not sel else C["ink_1"]
        d.rectangle([x0, y0, x1, y1], fill=body_top)
        fill_dither_v(img, x0 + 2, y0 + 2, x1 - 1, y1 - 1, body_top, body_bot)
        d = crisp_draw(img)

        # Cut 2px corner chamfers for carved stele look
        for (px, py) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            d.point((px, py), fill=C["ink_0"])

        # Outer border + stone bevel
        if sel:
            d.rectangle([x0, y0, x1, y1], outline=C["gold_4"])
            d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=C["gold_5"])
            d.line([x0 + 1, y0 + 2, x1 - 1, y0 + 2], fill=C["gold_3"])
            d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=C["gold_2"])
            # Gold corner notches
            for (nx, ny) in [(x0 + 2, y0 + 3), (x1 - 3, y0 + 3), (x0 + 2, y1 - 3), (x1 - 3, y1 - 3)]:
                d.rectangle([nx, ny, nx + 1, ny + 1], fill=C["gold_5"])
        else:
            d.rectangle([x0, y0, x1, y1], outline=C["ink_5"])
            d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=C["gray_0"])
            d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=C["ink_1"])
            # Subtle stone chips along top edge
            d.point((x0 + 14, y0), fill=C["ink_0"])
            d.point((x1 - 18, y0), fill=C["ink_0"])

        # Recessed arched niche for icon
        nx0, ny0, nx1, ny1 = x0 + 10, y0 + 10, x1 - 10, y0 + 58
        d.rectangle([nx0, ny0, nx1, ny1], fill=C["ink_1"])
        # Arch top corners
        d.rectangle([nx0, ny0, nx0 + 2, ny0 + 2], fill=body_top)
        d.rectangle([nx1 - 2, ny0, nx1, ny0 + 2], fill=body_top)
        d.line([nx0 + 3, ny0, nx1 - 3, ny0], fill=C["ink_0"])
        d.line([nx0, ny0 + 3, nx0, ny1], fill=C["ink_0"])
        d.line([nx1, ny0 + 3, nx1, ny1], fill=C["ink_4"] if not sel else C["gold_2"])
        d.line([nx0, ny1, nx1, ny1], fill=C["ink_4"] if not sel else C["gold_3"])

        icon_rows, glow_lo, glow_hi = icons[m["id"]]
        # Soft dither glow inside niche
        add_dither_radial_glow(
            img,
            cx,
            (ny0 + ny1) // 2,
            26,
            20,
            glow_lo if not sel else C["gold_2"],
            strength=0.55 if not sel else 0.85,
            clip_rect=(nx0 + 1, ny0 + 1, nx1, ny1),
        )
        if sel:
            add_dither_radial_glow(
                img,
                cx,
                (ny0 + ny1) // 2,
                16,
                13,
                C["gold_3"],
                strength=0.6,
                clip_rect=(nx0 + 1, ny0 + 1, nx1, ny1),
            )

        # Draw pixel-art icon centered in niche
        draw_centered_map(img, cx, (ny0 + ny1) // 2 + 1, icon_rows, cmap_a, scale=1)

        d = crisp_draw(img)
        # Carved horizontal divider bar with center diamond
        div_y = y0 + 64
        d.line([x0 + 8, div_y, x1 - 8, div_y], fill=C["gold_4"] if sel else C["ink_5"])
        d.line([x0 + 8, div_y + 1, x1 - 8, div_y + 1], fill=C["ink_0"])
        # Center pip
        d.rectangle([cx - 2, div_y - 1, cx + 2, div_y + 1], fill=C["gold_5"] if sel else glow_hi)

        # Title
        title_col = C["gold_5"] if sel else C["white"]
        draw_text_centered(d, cx, y0 + 78, m["title"], F_ITHACA_16, title_col, shadow=C["ink_0"])

        # Description lines
        desc_col = C["wood_5"] if sel else C["gray_1"]
        draw_multiline_centered(d, cx, y0 + 100, m["lines"], F_TINY5_8, desc_col, line_h=12, shadow=C["ink_0"])

        # Small bottom selection indicator bar
        if sel:
            d.rectangle([x0 + 18, y1 - 5, x1 - 18, y1 - 3], fill=C["gold_4"])
            d.line([x0 + 19, y1 - 5, x1 - 19, y1 - 5], fill=C["gold_5"])

    verify_apollo(img, "A_carved_steles")
    return img


# ---------------------------------------------------------------------------
# VARIANT B — Heraldic Banners (Hanging standards, mode-colored crests, shields)
# ---------------------------------------------------------------------------

def render_variant_b() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 90, 146
    gap = 12
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 40

    mode_themes = {
        "campaign": (C["purp_2"], C["purp_1"], C["purp_4"], EMB_B_CAMPAIGN),
        "time_limited": (C["blue_2"], C["blue_1"], C["blue_4"], EMB_B_TIME),
        "classic": (C["red_3"], C["red_2"], C["red_5"], EMB_B_CLASSIC),
        "tutorial": (C["green_2"], C["green_1"], C["green_4"], EMB_B_TUTORIAL),
    }

    emb_cmap = {
        "o": C["ink_0"],
        "Y": C["gold_5"],
        "G": C["gold_4"],
        "y": C["gold_3"],
        "R": C["red_4"],
        "r": C["red_5"],
        "P": C["wood_5"],
        "p": C["wood_4"],
        "D": C["wood_1"],
        "b": C["blue_2"],
        "B": C["blue_4"],
        "C": C["blue_5"],
        "S": C["gray_0"],
        "w": C["white"],
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y
        x1 = x0 + tw - 1
        y1 = y0 + th + (6 if sel else 0)
        cx = (x0 + x1) // 2
        t_hi, t_lo, t_acc, emb_rows = mode_themes[m["id"]]

        d = crisp_draw(img)

        # Forged crossbar rod at top of banner
        rod_y = y0 + 2
        d.rectangle([x0 - 4, rod_y, x1 + 4, rod_y + 3], fill=C["ink_0"])
        d.line([x0 - 3, rod_y + 1, x1 + 3, rod_y + 1], fill=C["gold_4"] if sel else C["gray_0"])
        d.line([x0 - 3, rod_y + 2, x1 + 3, rod_y + 2], fill=C["gold_2"] if sel else C["ink_4"])
        # Finials
        for fx in (x0 - 4, x1 + 2):
            d.rectangle([fx, rod_y - 1, fx + 2, rod_y + 4], fill=C["gold_5"] if sel else C["gray_1"])

        # Hanging banner body with swallowtail V-cut at bottom
        notch_h = 14
        body_y0 = rod_y + 4
        # Shadow first
        for y in range(body_y0, y1):
            d.line([x0 + 3, y + 3, x1 + 3, y + 3], fill=C["ink_0"])

        # Cloth fill (dark ink-slate with subtle vertical fold shading)
        cloth_main = C["ink_2"] if not sel else C["red_0"]
        cloth_side = C["ink_1"]
        for y in range(body_y0, y1):
            if y < y1 - notch_h:
                d.line([x0, y, x1, y], fill=cloth_main)
                d.line([x0, y, x0 + 2, y], fill=cloth_side)
                d.line([x1 - 2, y, x1, y], fill=cloth_side)
            else:
                k = y - (y1 - notch_h)
                cut_w = int(round((tw * 0.44) * (k / float(notch_h))))
                # Left tail
                d.line([x0, y, cx - cut_w, y], fill=cloth_main)
                # Right tail
                d.line([cx + cut_w, y, x1, y], fill=cloth_main)

        # Mode-colored top heraldic header band
        hdr_y1 = body_y0 + 52
        fill_dither_v(img, x0 + 2, body_y0 + 1, x1 - 1, hdr_y1, t_hi, t_lo)
        d = crisp_draw(img)

        # Gold or steel vertical border trim along sides
        trim = C["gold_4"] if sel else C["ink_5"]
        trim_hi = C["gold_5"] if sel else C["gray_0"]
        d.line([x0, body_y0, x0, y1 - 1], fill=trim)
        d.line([x1, body_y0, x1, y1 - 1], fill=trim)
        d.line([x0 + 3, body_y0 + 1, x0 + 3, y1 - notch_h - 2], fill=t_acc if sel else C["ink_3"])
        d.line([x1 - 3, body_y0 + 1, x1 - 3, y1 - notch_h - 2], fill=t_acc if sel else C["ink_3"])

        # Bottom V-cut trim
        for k in range(notch_h):
            y = y1 - notch_h + k
            cut_w = int(round((tw * 0.44) * (k / float(notch_h))))
            d.point((cx - cut_w, y), fill=trim)
            d.point((cx + cut_w, y), fill=trim)
        d.line([x0, y1 - 1, cx - int(tw * 0.44), y1 - 1], fill=trim)
        d.line([cx + int(tw * 0.44), y1 - 1, x1, y1 - 1], fill=trim)

        # Heraldic chevron separator under header
        d.line([x0 + 1, hdr_y1, x1 - 1, hdr_y1], fill=trim_hi)
        d.line([x0 + 1, hdr_y1 + 1, x1 - 1, hdr_y1 + 1], fill=C["ink_0"])

        # Draw shield emblem overlapping header
        draw_heraldic_shield(
            img,
            cx,
            body_y0 + 27,
            t_hi,
            t_lo,
            C["gold_5"] if sel else C["gray_1"],
            C["gold_3"] if sel else C["ink_5"],
            emb_rows,
            emb_cmap,
        )

        d = crisp_draw(img)
        # Title ribbon
        rib_y0, rib_y1 = hdr_y1 + 6, hdr_y1 + 24
        if sel:
            d.rectangle([x0 + 5, rib_y0, x1 - 5, rib_y1], fill=C["wood_5"], outline=C["gold_3"])
            draw_text_centered(d, cx, (rib_y0 + rib_y1) // 2, m["title"], F_ITHACA_16, C["ink_0"])
        else:
            d.rectangle([x0 + 5, rib_y0, x1 - 5, rib_y1], fill=C["ink_3"], outline=C["ink_4"])
            draw_text_centered(d, cx, (rib_y0 + rib_y1) // 2, m["title"], F_ITHACA_16, C["white"], shadow=C["ink_0"])

        # Description
        desc_col = C["gold_5"] if sel else C["gray_1"]
        draw_multiline_centered(d, cx, rib_y1 + 14, m["lines"], F_TINY5_8, desc_col, line_h=12, shadow=C["ink_0"])

        # Wax seal / star on selected banner
        if sel:
            sy_seal = y1 - notch_h - 6
            d.ellipse([cx - 5, sy_seal - 5, cx + 5, sy_seal + 5], fill=C["red_3"], outline=C["gold_4"])
            d.ellipse([cx - 3, sy_seal - 3, cx + 3, sy_seal + 3], fill=C["red_4"])
            d.point((cx, sy_seal), fill=C["gold_5"])

    verify_apollo(img, "B_heraldic_banners")
    return img


# ---------------------------------------------------------------------------
# VARIANT C — Brass & Riveted Iron Plates (Tactical Sapper Dossier)
# ---------------------------------------------------------------------------

def render_variant_c() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 92, 142
    gap = 10
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 44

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

    items = {
        "campaign": (ICON_C_CAMPAIGN, C["gold_4"], "STORY"),
        "time_limited": (ICON_C_TIME, C["blue_4"], "BLITZ"),
        "classic": (ICON_C_CLASSIC, C["red_4"], "DUEL"),
        "tutorial": (ICON_C_TUTORIAL, C["green_4"], "TRAIN"),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        x1 = x0 + tw - 1
        y1 = y0 + th - 1
        cx = (x0 + x1) // 2
        icon_rows, led_col, tag = items[m["id"]]

        d = crisp_draw(img)
        # Drop shadow
        d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

        # Riveted steel plate body
        fill_dither_v(img, x0, y0, x1 + 1, y1 + 1, C["ink_3"], C["ink_2"])
        d = crisp_draw(img)

        # Outer frame
        frame_col = C["gold_4"] if sel else C["ink_5"]
        d.rectangle([x0, y0, x1, y1], outline=frame_col)
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=C["ink_0"])

        # Top tactical header strip with tag & LED lamp
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 14], fill=C["ink_1"])
        d.line([x0 + 2, y0 + 15, x1 - 2, y0 + 15], fill=C["gold_3"] if sel else C["ink_4"])
        # LED lamp left
        d.rectangle([x0 + 5, y0 + 6, x0 + 8, y0 + 9], fill=led_col, outline=C["ink_0"])
        d.point((x0 + 6, y0 + 7), fill=C["white"])
        # Tag text right
        draw_text_centered(d, cx + 4, y0 + 8, tag, F_TINY5_8, led_col if sel else C["gray_0"])

        # Brass corner brackets with rivets
        b_col = C["gold_4"] if sel else C["gold_2"]
        b_hi = C["gold_5"] if sel else C["gold_3"]
        for (bx, by, dx, dy) in [
            (x0, y0, 1, 1),
            (x1, y0, -1, 1),
            (x0, y1, 1, -1),
            (x1, y1, -1, -1),
        ]:
            d.line([bx, by, bx + dx * 7, by], fill=b_hi)
            d.line([bx, by, bx, by + dy * 7], fill=b_hi)
            d.point((bx + dx * 2, by + dy * 2), fill=b_col)

        # Icon viewport (recessed grid screen with crosshair ticks)
        vx0, vy0, vx1, vy1 = x0 + 9, y0 + 20, x1 - 9, y0 + 64
        d.rectangle([vx0, vy0, vx1, vy1], fill=C["ink_1"], outline=C["gold_3"] if sel else C["ink_4"])
        # Subtle tactical grid inside viewport
        for gx in range(vx0 + 8, vx1, 8):
            d.line([gx, vy0 + 1, gx, vy1 - 1], fill=C["ink_2"])
        for gy in range(vy0 + 8, vy1, 8):
            d.line([vx0 + 1, gy, vx1 - 1, gy], fill=C["ink_2"])
        # Crosshair corner ticks
        tick_c = C["gold_4"] if sel else led_col
        for (tx, ty, dx, dy) in [
            (vx0 + 2, vy0 + 2, 1, 1),
            (vx1 - 2, vy0 + 2, -1, 1),
            (vx0 + 2, vy1 - 2, 1, -1),
            (vx1 - 2, vy1 - 2, -1, -1),
        ]:
            d.line([tx, ty, tx + dx * 3, ty], fill=tick_c)
            d.line([tx, ty, tx, ty + dy * 3], fill=tick_c)

        # Draw item icon
        draw_centered_map(img, cx, (vy0 + vy1) // 2, icon_rows, cmap_c, scale=1)

        d = crisp_draw(img)
        # Title plate (brass nameplate for selected, steel for idle)
        tx0, ty0, tx1, ty1 = x0 + 6, y0 + 70, x1 - 6, y0 + 88
        if sel:
            d.rectangle([tx0, ty0, tx1, ty1], fill=C["gold_3"], outline=C["gold_5"])
            d.line([tx0 + 1, ty1 - 1, tx1 - 1, ty1 - 1], fill=C["gold_1"])
            draw_text_centered(d, cx, (ty0 + ty1) // 2, m["title"], F_ITHACA_16, C["ink_0"])
        else:
            d.rectangle([tx0, ty0, tx1, ty1], fill=C["ink_2"], outline=C["ink_5"])
            draw_text_centered(d, cx, (ty0 + ty1) // 2, m["title"], F_ITHACA_16, C["white"], shadow=C["ink_0"])

        # Dossier inset card for description
        dx0, dy0, dx1, dy1 = x0 + 6, y0 + 93, x1 - 6, y1 - 8
        if sel:
            d.rectangle([dx0, dy0, dx1, dy1], fill=C["wood_5"], outline=C["gold_3"])
            draw_multiline_centered(d, cx, dy0 + 9, m["lines"], F_TINY5_8, C["ink_1"], line_h=11)
        else:
            d.rectangle([dx0, dy0, dx1, dy1], fill=C["ink_1"], outline=C["ink_4"])
            draw_multiline_centered(d, cx, dy0 + 9, m["lines"], F_TINY5_8, C["gray_1"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "C_brass_dossier")
    return img


# ---------------------------------------------------------------------------
# VARIANT D — Obsidian Runic Tablets & Glowing Relics (Altar of Unlocks sibling)
# ---------------------------------------------------------------------------

def render_variant_d() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 90, 144
    gap = 12
    total_w = 4 * tw + 3 * gap
    sx = (W - total_w) // 2
    base_y = 44

    cmap_d = {
        "o": C["ink_0"],
        "Y": C["gold_5"],
        "G": C["gold_4"],
        "y": C["gold_3"],
        "w": C["white"],
        "R": C["red_4"],
        "b": C["blue_3"],
        "c": C["blue_4"],
        "C": C["blue_5"],
        "P": C["purp_2"],
        "p": C["purp_4"],
        "E": C["green_4"],
        "e": C["green_3"],
    }

    relics = {
        "campaign": (ICON_D_CAMPAIGN, C["gold_2"], C["gold_4"]),
        "time_limited": (ICON_D_TIME, C["blue_1"], C["blue_4"]),
        "classic": (ICON_D_CLASSIC, C["red_2"], C["red_4"]),
        "tutorial": (ICON_D_TUTORIAL, C["green_1"], C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        x1 = x0 + tw - 1
        y1 = y0 + th - 1
        cx = (x0 + x1) // 2
        icon_rows, aura_lo, aura_hi = relics[m["id"]]

        d = crisp_draw(img)
        # Drop shadow
        d.rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], fill=C["ink_0"])

        # Deep obsidian tablet body
        fill_dither_v(img, x0, y0, x1 + 1, y1 + 1, C["ink_2"], C["ink_0"])

        # Vertical ceremonial light shaft behind relic
        add_dither_radial_glow(
            img,
            cx,
            y0 + 34,
            30 if sel else 24,
            26 if sel else 20,
            C["gold_2"] if sel else aura_lo,
            strength=0.8 if sel else 0.55,
            clip_rect=(x0 + 4, y0 + 4, x1 - 3, y0 + 70),
        )
        if sel:
            add_dither_radial_glow(
                img,
                cx,
                y0 + 34,
                16,
                14,
                C["gold_3"],
                strength=0.65,
                clip_rect=(x0 + 4, y0 + 4, x1 - 3, y0 + 70),
            )

        d = crisp_draw(img)
        # Double filigree border
        outer_c = C["gold_4"] if sel else C["ink_4"]
        inner_c = C["gold_2"] if sel else C["ink_3"]
        d.rectangle([x0, y0, x1, y1], outline=outer_c)
        d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=inner_c)
        # Filigree corner squares
        for (fx, fy) in [(x0, y0), (x1 - 3, y0), (x0, y1 - 3), (x1 - 3, y1 - 3)]:
            d.rectangle([fx, fy, fx + 3, fy + 3], fill=C["gold_5"] if sel else C["ink_5"], outline=C["ink_0"])

        # Top altar diamond crown on top border
        crown_pts = [(cx, y0 - 5), (cx + 6, y0), (cx, y0 + 5), (cx - 6, y0)]
        d.polygon(crown_pts, fill=C["gold_4"] if sel else C["ink_3"], outline=C["gold_5"] if sel else outer_c)
        d.point((cx, y0), fill=C["white"] if sel else aura_hi)

        # Relic diamond halo behind icon
        hy = y0 + 34
        halo_pts = [(cx, hy - 18), (cx + 18, hy), (cx, hy + 18), (cx - 18, hy)]
        d.polygon(halo_pts, outline=C["gold_3"] if sel else aura_lo)

        # Draw glowing relic icon
        draw_centered_map(img, cx, hy, icon_rows, cmap_d, scale=1)

        d = crisp_draw(img)
        # Ornate filigree divider
        div_y = y0 + 62
        d.line([x0 + 8, div_y, x1 - 8, div_y], fill=C["gold_3"] if sel else C["ink_4"])
        d.polygon([(cx, div_y - 3), (cx + 3, div_y), (cx, div_y + 3), (cx - 3, div_y)], fill=C["gold_5"] if sel else aura_hi)

        # Title
        title_col = C["gold_5"] if sel else C["white"]
        draw_text_centered(d, cx, y0 + 76, m["title"], F_ITHACA_16, title_col, shadow=C["ink_0"])

        # Description
        desc_col = C["wood_4"] if sel else C["gray_0"]
        draw_multiline_centered(d, cx, y0 + 98, m["lines"], F_TINY5_8, desc_col, line_h=12, shadow=C["ink_0"])

        # Bottom rune pip
        d.polygon([(cx, y1 - 9), (cx + 3, y1 - 6), (cx, y1 - 3), (cx - 3, y1 - 6)], fill=C["gold_4"] if sel else aura_hi)

    verify_apollo(img, "D_obsidian_relics")
    return img


def main() -> None:
    variants = [
        ("A_carved_steles.png", render_variant_a),
        ("B_heraldic_banners.png", render_variant_b),
        ("C_brass_dossier.png", render_variant_c),
        ("D_obsidian_relics.png", render_variant_d),
    ]
    for fname, fn in variants:
        out = OUT_DIR / fname
        img = fn()
        img.save(out)
        print(f"Saved {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
