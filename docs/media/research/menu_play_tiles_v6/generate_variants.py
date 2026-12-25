#!/usr/bin/env python3
"""Generate 6 fresh, radically distinct 512x288 Apollo-palette pixel-art concepts (v6)
for the main menu Play screen mode tiles and icons.

Outputs in docs/media/research/menu_play_tiles_v6/:
  A_tavern_wood_cards.png     - Warm oak tavern planks with brass rivets & parchment inlay
  B_stained_glass_arches.png  - Gothic stone arches with mode-colored stained-glass windows
  C_tarot_mode_cards.png      - Collectible Tarot / deck-builder cards (I, II, III, IV)
  D_iron_mine_hatches.png     - Heavy riveted iron hatches with porthole & hazard stripes
  E_bounty_scrolls.png        - Light parchment bounty scrolls with dark ink & crimson wax seal
  F_floating_runestones.png   - Asymmetric floating dark obelisks with glowing rune glyphs
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"
FONT_DIR = REPO / "client/Assets/Art/Fonts"
OUT_DIR = REPO / "docs/media/research/menu_play_tiles_v6"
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
F_M5X7_16 = ImageFont.truetype(str(FONT_DIR / "m5x7.ttf"), 16)
F_TINY5_8 = ImageFont.truetype(str(FONT_DIR / "Tiny5-Regular.ttf"), 8)

MODES = [
    {
        "id": "campaign",
        "roman": "I",
        "title": "Campaign",
        "lines": ["0/15 freed", "Next: Keeper", "Story & cards"],
        "selected": False,
    },
    {
        "id": "time_limited",
        "roman": "II",
        "title": "Time Limited",
        "lines": ["No turn limit", "Player timer", "Flag all mines"],
        "selected": False,
    },
    {
        "id": "classic",
        "roman": "III",
        "title": "Classic",
        "lines": ["30s per turn", "Infinite turns", "First to flag"],
        "selected": True,
    },
    {
        "id": "tutorial",
        "roman": "IV",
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


def draw_mode_title(
    d: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    title: str,
    color: tuple[int, int, int],
    shadow: tuple[int, int, int] | None = C["ink_0"],
) -> None:
    font = F_M5X7_16 if len(title) > 10 else F_ITHACA_16
    draw_text_centered(d, cx, cy, title, font, color, shadow=shadow)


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


def draw_centered_map(
    img: Image.Image,
    cx: int,
    cy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int]],
    shadow_col: tuple[int, int, int] | None = None,
) -> None:
    d = crisp_draw(img)
    mh = len(rows)
    mw = max(len(r) for r in rows)
    ox = cx - mw // 2
    oy = cy - mh // 2
    if shadow_col is not None:
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch in cmap:
                    d.point((ox + rx + 1, oy + ry + 1), fill=shadow_col)
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in cmap:
                d.point((ox + rx, oy + ry), fill=cmap[ch])


# ---------------------------------------------------------------------------
# Shared Menu Chrome
# ---------------------------------------------------------------------------

def make_menu_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_1"])
    arr = np.array(img)
    for y in range(H):
        for x in range(W):
            a = (x + y) % 18
            b = (x - y) % 18
            if a == 0 or b == 0:
                arr[y, x] = C["red_1"] if ((x + y) % 36 == 0 or (x - y) % 36 == 0) else C["purp_0"]
    return Image.fromarray(arr)


def draw_top_nav(img: Image.Image) -> None:
    d = crisp_draw(img)
    d.rectangle([0, 0, W - 1, 22], fill=C["ink_1"])
    d.line([0, 22, W - 1, 22], fill=C["ink_4"])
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
            d.line([x0, 2, x0, 21], fill=C["gold_3"])
            d.line([x1, 2, x1, 21], fill=C["gold_3"])
            draw_text_centered(d, (x0 + x1) // 2, 12, label, F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
        else:
            d.rectangle([x0, 3, x1, 21], fill=C["ink_1"])
            d.line([x0, 3, x0, 21], fill=C["ink_3"])
            d.line([x1, 3, x1, 21], fill=C["ink_3"])
            draw_text_centered(d, (x0 + x1) // 2, 12, label, F_ITHACA_16, C["gray_0"], shadow=C["ink_0"])


def draw_bottom_controls(img: Image.Image) -> None:
    def btn(x0: int, y0: int, x1: int, y1: int, label: str, font, gold: bool = False):
        d = crisp_draw(img)
        d.rectangle([x0 + 1, y0 + 2, x1 + 1, y1 + 2], fill=C["ink_0"])
        d.rectangle([x0, y0, x1, y1], fill=C["ink_3"])
        d.line([x0, y0, x1, y0], fill=C["gold_4"] if gold else C["gray_0"])
        d.line([x0, y0 + 1, x1, y0 + 1], fill=C["gold_3"] if gold else C["ink_5"])
        if gold:
            d.line([x1, y0, x1, y1], fill=C["gold_4"])
            draw_text_centered(d, (x0 + x1) // 2, (y0 + y1) // 2 + 1, label, font, C["gold_5"], shadow=C["ink_0"])
        else:
            draw_text_centered(d, (x0 + x1) // 2, (y0 + y1) // 2 + 1, label, font, C["white"], shadow=C["ink_0"])

    btn(88, 228, 186, 250, "CREATE LOBBY", F_ITHACA_16, gold=True)
    btn(198, 224, 314, 254, "SEARCH", F_ITHACA_24, gold=False)
    btn(326, 228, 416, 250, "JOIN", F_ITHACA_16, gold=False)


# ---------------------------------------------------------------------------
# Reusable Crisp Pixel-Art Icons
# ---------------------------------------------------------------------------

ICON_COMPASS = [
    ".......A.......",
    ".......A.......",
    "......AAA......",
    "...MM.AAA.MM...",
    "..M...AAA...M..",
    ".M....A.A....M.",
    ".M.HHH...HHH.M.",
    "HHHHH..M..HHHHH",
    ".M.HHH...HHH.M.",
    ".M....H.H....M.",
    "..M...HHH...M..",
    "...MM.HHH.MM...",
    "......HHH......",
    ".......H.......",
    ".......H.......",
]

ICON_HOURGLASS = [
    "MMMMMMMMMMMMM",
    ".M.........M.",
    "..M.AAAAA.M..",
    "...M.AAA.M...",
    "....M.A.M....",
    ".....M.M.....",
    "......M......",
    ".....M.M.....",
    "....M.A.M....",
    "...M.....M...",
    "..M...A...M..",
    ".M..AAAAA..M.",
    ".M.AAAAAAA.M.",
    "MMMMMMMMMMMMM",
]

ICON_FLAG_MINE = [
    "..M.............",
    "..MAAAAAAAA.....",
    "..MAAAAAAAAA....",
    "..MAAAAAAAAAA...",
    "..MAAAAAAAA.....",
    "..M.............",
    "..M......H......",
    "..M....HHHHH....",
    "..M...HHwHHHH...",
    "..M..HHHHHHHHH..",
    "..M...HHHHHHH...",
    "..M....HHHHH....",
    ".MMM.....H......",
]

ICON_BOOK = [
    ".MMMMMM.MMMMMM.",
    "MHHHHHHMHHHHHHM",
    "MHMaaMHMHMMMMHM",
    "MHHHHHHMHHHHHHM",
    "MHMMMMHMHMaaMHM",
    "MHHHHHHMHHHHHHM",
    "MHMaaMHMHMMMMHM",
    "MHHHHHHMHHHHHHM",
    "MHHHHHHMHHHHHHM",
    ".MMMMMM.MMMMMM.",
    "...AAAAAAAAA...",
]

ICON_CROWN = [
    "A.....AA.....A",
    "AA...AAAA...AA",
    "AAA.AAwAAA.AAA",
    "AAAAAAAAAAAAAA",
    "AAHAAAAAAAAHAA",
    "MMMMMMMMMMMMMM",
    ".MMMMMMMMMMMM.",
    "..HHHHHHHHHH..",
]

ICON_SCROLL = [
    ".MMMMMMMMMMM.",
    "MHHHHHHHHHHHM",
    ".MMMMMMMMMMM.",
    "..MHHHHHHHM..",
    "..MHMMMMMHM..",
    "..MHHHHHHHM..",
    "..MHMMMAAHM..",
    "..MHHHHAAHM..",
    "..MHHHHHHHM..",
    ".MMMMMMMMMMM.",
    "MHHHHHHHHHHHM",
    ".MMMMMMMMMMM.",
]


# ---------------------------------------------------------------------------
# A — Tavern Oak Planks & Brass Rivets
# ---------------------------------------------------------------------------

def render_a_tavern_wood() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 88, 144
    gap = 12
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 44

    icons = {
        "campaign": (ICON_COMPASS, C["gold_5"], C["wood_5"], C["gold_3"]),
        "time_limited": (ICON_HOURGLASS, C["blue_5"], C["wood_5"], C["gold_3"]),
        "classic": (ICON_FLAG_MINE, C["red_4"], C["gray_1"], C["gold_4"]),
        "tutorial": (ICON_BOOK, C["green_4"], C["wood_5"], C["gold_3"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2

        d = crisp_draw(img)
        d.rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], fill=C["ink_0"])

        # Oak plank body (3 vertical wooden boards)
        fill_dither_v(img, x0, y0, x1 + 1, y1 + 1, C["wood_1"], C["wood_0"])
        d = crisp_draw(img)
        # Vertical plank seams
        for px in (x0 + tw // 3, x0 + (2 * tw) // 3):
            d.line([px, y0 + 2, px, y1 - 2], fill=C["gold_0"])
            d.line([px + 1, y0 + 2, px + 1, y1 - 2], fill=C["wood_2"])

        # Outer iron/brass frame
        b_out = C["gold_4"] if sel else C["wood_2"]
        b_in = C["gold_5"] if sel else C["wood_0"]
        d.rectangle([x0, y0, x1, y1], outline=b_out)
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=C["ink_0"])

        # Corner brass plates + rivets
        for (bx, by) in [(x0 + 2, y0 + 2), (x1 - 7, y0 + 2), (x0 + 2, y1 - 7), (x1 - 7, y1 - 7)]:
            d.rectangle([bx, by, bx + 5, by + 5], fill=C["gold_3"] if sel else C["gold_2"], outline=C["ink_0"])
            d.point((bx + 2, by + 2), fill=b_in)

        # Dark recessed circular oak medallion for icon
        cy = y0 + 33
        d.ellipse([cx - 19, cy - 19, cx + 19, cy + 19], fill=C["gold_0"], outline=C["gold_4"] if sel else C["wood_2"])
        d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=C["ink_1"])

        rows, col_a, col_h, col_m = icons[m["id"]]
        draw_centered_map(img, cx, cy, rows, {"A": col_a, "H": col_h, "M": col_m, "a": col_a, "w": C["white"]}, shadow_col=C["ink_0"])

        d = crisp_draw(img)
        # Title wooden/brass plaque
        py0, py1 = y0 + 60, y0 + 78
        if sel:
            d.rectangle([x0 + 6, py0, x1 - 6, py1], fill=C["wood_5"], outline=C["gold_4"])
            draw_mode_title(d, cx, (py0 + py1) // 2, m["title"], C["ink_0"], shadow=None)
        else:
            d.rectangle([x0 + 6, py0, x1 - 6, py1], fill=C["gold_0"], outline=C["wood_2"])
            draw_mode_title(d, cx, (py0 + py1) // 2, m["title"], C["wood_5"])

        # Description panel
        if sel:
            d.rectangle([x0 + 8, y0 + 84, x1 - 8, y1 - 10], fill=C["gold_0"], outline=C["gold_3"])
            draw_multiline_centered(d, cx, y0 + 96, m["lines"], F_TINY5_8, C["wood_5"], line_h=12, shadow=C["ink_0"])
        else:
            draw_multiline_centered(d, cx, y0 + 96, m["lines"], F_TINY5_8, C["wood_4"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "A_tavern_wood_cards")
    return img


# ---------------------------------------------------------------------------
# B — Gothic Stained-Glass Arches
# ---------------------------------------------------------------------------

def render_b_stained_glass() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 88, 148
    gap = 12
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 42

    themes = {
        "campaign": (C["purp_2"], C["purp_1"], C["purp_4"], ICON_CROWN),
        "time_limited": (C["blue_2"], C["blue_1"], C["blue_4"], ICON_HOURGLASS),
        "classic": (C["red_3"], C["red_2"], C["red_5"], ICON_FLAG_MINE),
        "tutorial": (C["green_2"], C["green_1"], C["green_4"], ICON_BOOK),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        g_hi, g_lo, g_acc, rows = themes[m["id"]]

        d = crisp_draw(img)
        arch_h = 34

        # Draw pointed Gothic arch silhouette (shadow + body)
        for dy in range(th):
            y = y0 + dy
            if dy < arch_h:
                t = dy / float(arch_h)
                half = int(round((tw // 2) * math.sqrt(t)))
            else:
                half = tw // 2
            xl, xr = cx - half, cx + half
            d.line([xl + 3, y + 3, xr + 3, y + 3], fill=C["ink_0"])

        # Fill lower stone plinth & upper stained-glass window
        sill_y = y0 + 68
        for dy in range(th):
            y = y0 + dy
            if dy < arch_h:
                t = dy / float(arch_h)
                half = int(round((tw // 2) * math.sqrt(t)))
            else:
                half = tw // 2
            xl, xr = cx - half, cx + half
            # Outer stone rim
            rim_c = C["gold_4"] if sel else C["ink_5"]
            d.line([xl, y, xr, y], fill=rim_c)
            if half >= 3 and dy >= 3 and dy < th - 2:
                if y < sill_y:
                    # Stained-glass mullion diamond pattern
                    glass = g_hi if ((y - y0) // 4 + (dy % 2)) % 2 == 0 else g_lo
                    d.line([xl + 3, y, xr - 3, y], fill=glass)
                else:
                    # Dark stone plinth
                    d.line([xl + 3, y, xr - 3, y], fill=C["ink_2"] if not sel else C["ink_1"])

        # Lead glass lattice lines inside window
        for lx in range(x0 + 12, x1 - 10, 12):
            d.line([lx, y0 + 18, lx, sill_y - 2], fill=C["ink_0"])
        d.line([x0 + 4, y0 + 38, x1 - 4, y0 + 38], fill=C["ink_0"])
        # Sill ledge
        d.rectangle([x0 - 2, sill_y, x1 + 2, sill_y + 4], fill=C["gold_4"] if sel else C["ink_5"], outline=C["ink_0"])
        d.line([x0 - 1, sill_y + 1, x1 + 1, sill_y + 1], fill=C["gold_5"] if sel else C["gray_0"])

        # Crisp silhouette icon centered in the stained-glass window
        draw_centered_map(
            img,
            cx,
            y0 + 40,
            rows,
            {"A": C["gold_5"] if sel else C["white"], "H": C["white"], "M": g_acc if not sel else C["gold_4"], "a": g_acc, "w": C["white"]},
            shadow_col=C["ink_0"],
        )

        d = crisp_draw(img)
        draw_mode_title(d, cx, sill_y + 18, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, sill_y + 38, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "B_stained_glass_arches")
    return img


# ---------------------------------------------------------------------------
# C — Collectible Tarot Mode Cards (I, II, III, IV)
# ---------------------------------------------------------------------------

def render_c_tarot_cards() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 86, 146
    gap = 14
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 44

    arcana = {
        "campaign": (ICON_COMPASS, C["purp_1"], C["gold_4"]),
        "time_limited": (ICON_HOURGLASS, C["blue_0"], C["blue_4"]),
        "classic": (ICON_FLAG_MINE, C["red_1"], C["red_4"]),
        "tutorial": (ICON_BOOK, C["green_0"], C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (7 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, bg_card, acc = arcana[m["id"]]

        d = crisp_draw(img)
        # Deep card shadow
        d.rectangle([x0 + 3, y0 + 5, x1 + 3, y1 + 5], fill=C["ink_0"])

        # Rounded card body (cream ivory border on selected, slate-ivory on idle)
        border_outer = C["gold_4"] if sel else C["wood_4"]
        border_inner = C["gold_5"] if sel else C["wood_2"]
        d.rectangle([x0 + 1, y0, x1 - 1, y1], fill=border_outer)
        d.rectangle([x0, y0 + 1, x1, y1 - 1], fill=border_outer)
        # Inner dark tarot field
        d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=bg_card, outline=C["ink_0"])
        # Inner filigree frame
        d.rectangle([x0 + 5, y0 + 5, x1 - 5, y1 - 5], outline=border_inner)

        # Top Roman numeral badge (I, II, III, IV)
        d.rectangle([cx - 12, y0 + 3, cx + 12, y0 + 13], fill=bg_card, outline=border_inner)
        draw_text_centered(d, cx, y0 + 8, m["roman"], F_TINY5_8, C["gold_5"] if sel else C["wood_5"])

        # Central tarot diamond/arch halo
        cy = y0 + 42
        d.polygon([(cx, cy - 22), (cx + 22, cy), (cx, cy + 22), (cx - 22, cy)], fill=C["ink_1"], outline=C["gold_4"] if sel else acc)
        # Corner stars inside card art box
        for (sx_p, sy_p) in [(x0 + 10, y0 + 18), (x1 - 10, y0 + 18), (x0 + 10, y0 + 62), (x1 - 10, y0 + 62)]:
            d.point((sx_p, sy_p), fill=C["gold_5"] if sel else acc)

        draw_centered_map(
            img,
            cx,
            cy,
            rows,
            {"A": C["gold_5"] if sel else acc, "H": C["white"], "M": C["gold_3"] if sel else C["wood_4"], "a": acc, "w": C["white"]},
            shadow_col=C["ink_0"],
        )

        d = crisp_draw(img)
        # Tarot title banner
        by0, by1 = y0 + 70, y0 + 88
        d.rectangle([x0 + 2, by0, x1 - 2, by1], fill=C["gold_4"] if sel else C["wood_5"], outline=C["ink_0"])
        draw_mode_title(d, cx, (by0 + by1) // 2, m["title"], C["ink_0"], shadow=None)

        # Description inside lower tarot compartment
        draw_multiline_centered(d, cx, y0 + 100, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_2"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "C_tarot_mode_cards")
    return img


# ---------------------------------------------------------------------------
# D — Industrial Iron Mine Hatches (Porthole + Bolts + Hazard Stripes)
# ---------------------------------------------------------------------------

def render_d_iron_hatches() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 88, 142
    gap = 12
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 44

    cfg = {
        "campaign": (ICON_COMPASS, C["gold_4"]),
        "time_limited": (ICON_HOURGLASS, C["blue_4"]),
        "classic": (ICON_FLAG_MINE, C["red_4"]),
        "tutorial": (ICON_SCROLL, C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, glow = cfg[m["id"]]

        d = crisp_draw(img)
        d.rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], fill=C["ink_0"])

        # Chamfered heavy iron hatch body
        fill_dither_v(img, x0, y0, x1 + 1, y1 + 1, C["ink_4"], C["ink_3"])
        d = crisp_draw(img)
        # Beveled iron border
        d.rectangle([x0, y0, x1, y1], outline=C["gold_4"] if sel else C["gray_0"])
        d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=C["gold_5"] if sel else C["gray_1"])
        d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=C["ink_1"])
        # Cut corners
        for (px, py) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            d.point((px, py), fill=C["ink_0"])

        # Hazard stripes strip at top & bottom when selected!
        if sel:
            for hx in range(x0 + 3, x1 - 2):
                for hy in (y0 + 3, y0 + 4, y0 + 5, y1 - 5, y1 - 4, y1 - 3):
                    stripe = ((hx + hy) // 4) % 2 == 0
                    d.point((hx, hy), fill=C["gold_4"] if stripe else C["ink_0"])
        else:
            # 4 chunky hex bolts at corners
            for (bx, by) in [(x0 + 5, y0 + 5), (x1 - 7, y0 + 5), (x0 + 5, y1 - 7), (x1 - 7, y1 - 7)]:
                d.rectangle([bx, by, bx + 2, by + 2], fill=C["gray_0"], outline=C["ink_0"])

        # Circular armored porthole for icon
        cy = y0 + 36
        d.ellipse([cx - 21, cy - 21, cx + 21, cy + 21], fill=C["ink_5"] if not sel else C["gold_3"], outline=C["ink_0"])
        d.ellipse([cx - 17, cy - 17, cx + 17, cy + 17], fill=C["ink_1"], outline=C["gold_5"] if sel else C["ink_4"])
        # 4 porthole rivets
        for (rx, ry) in [(cx, cy - 19), (cx, cy + 19), (cx - 19, cy), (cx + 19, cy)]:
            d.point((rx, ry), fill=C["ink_0"])

        draw_centered_map(
            img,
            cx,
            cy,
            rows,
            {"A": glow, "H": C["white"], "M": C["gray_0"], "a": glow, "w": C["white"]},
            shadow_col=C["ink_0"],
        )

        d = crisp_draw(img)
        # Riveted metal nameplate
        d.rectangle([x0 + 6, y0 + 64, x1 - 6, y0 + 82], fill=C["ink_1"], outline=C["gold_4"] if sel else C["ink_5"])
        draw_mode_title(d, cx, y0 + 73, m["title"], C["gold_5"] if sel else C["white"])

        # Recessed vent/readout box for description
        d.rectangle([x0 + 6, y0 + 88, x1 - 6, y1 - 10], fill=C["ink_2"], outline=C["ink_1"])
        draw_multiline_centered(d, cx, y0 + 99, m["lines"], F_TINY5_8, C["gold_5"] if sel else C["gray_1"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "D_iron_mine_hatches")
    return img


# ---------------------------------------------------------------------------
# E — Light Parchment Bounty Scrolls (High-Contrast Ink on Parchment!)
# ---------------------------------------------------------------------------

def render_e_bounty_scrolls() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 86, 142
    gap = 14
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 44

    icons = {
        "campaign": (ICON_COMPASS, C["red_3"], C["wood_0"], C["wood_1"]),
        "time_limited": (ICON_HOURGLASS, C["blue_2"], C["wood_0"], C["wood_1"]),
        "classic": (ICON_FLAG_MINE, C["red_3"], C["ink_2"], C["wood_0"]),
        "tutorial": (ICON_BOOK, C["green_2"], C["wood_0"], C["wood_1"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2

        d = crisp_draw(img)
        # Shadow
        d.rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], fill=C["ink_0"])

        # Top & bottom rolled wooden/parchment scroll rods
        rod_col = C["gold_4"] if sel else C["wood_2"]
        rod_hi = C["gold_5"] if sel else C["wood_4"]
        for ry in (y0, y1 - 7):
            d.rectangle([x0 - 3, ry, x1 + 3, ry + 7], fill=rod_col, outline=C["ink_0"])
            d.line([x0 - 2, ry + 1, x1 + 2, ry + 1], fill=rod_hi)
            d.line([x0 - 2, ry + 5, x1 + 2, ry + 5], fill=C["wood_0"])

        # Parchment paper body (brighter cream on selected, warm aged tan on idle!)
        p_top = C["white"] if sel else C["wood_5"]
        p_bot = C["wood_5"] if sel else C["wood_4"]
        fill_dither_v(img, x0 + 2, y0 + 7, x1 - 1, y1 - 7, p_top, p_bot)
        d = crisp_draw(img)
        d.line([x0 + 1, y0 + 7, x0 + 1, y1 - 7], fill=C["ink_0"])
        d.line([x1 - 1, y0 + 7, x1 - 1, y1 - 7], fill=C["ink_0"])
        # Inner red/brown ink border
        d.rectangle([x0 + 5, y0 + 11, x1 - 5, y1 - 11], outline=C["red_3"] if sel else C["wood_2"])

        # Icon drawn in crisp dark ink + mode color on parchment
        rows, col_a, col_h, col_m = icons[m["id"]]
        draw_centered_map(img, cx, y0 + 32, rows, {"A": col_a, "H": col_h, "M": col_m, "a": col_a, "w": C["white"]})

        d = crisp_draw(img)
        # Ink divider
        d.line([x0 + 10, y0 + 52, x1 - 10, y0 + 52], fill=C["red_3"] if sel else C["wood_1"])

        # Dark ink title & description (ultra high readability!)
        draw_mode_title(d, cx, y0 + 64, m["title"], C["red_2"] if sel else C["ink_1"], shadow=None)
        draw_multiline_centered(d, cx, y0 + 84, m["lines"], F_TINY5_8, C["wood_0"] if not sel else C["ink_1"], line_h=12)

        # Crimson wax seal stamped at bottom of selected scroll!
        if sel:
            sx_w, sy_w = x1 - 14, y1 - 18
            d.ellipse([sx_w - 7, sy_w - 7, sx_w + 7, sy_w + 7], fill=C["red_3"], outline=C["red_1"])
            d.ellipse([sx_w - 5, sy_w - 5, sx_w + 5, sy_w + 5], fill=C["red_4"])
            d.point((sx_w - 1, sy_w - 1), fill=C["gold_5"])

    verify_apollo(img, "E_bounty_scrolls")
    return img


# ---------------------------------------------------------------------------
# F — Floating Runestones / Obelisks (Asymmetric Mystical Monoliths)
# ---------------------------------------------------------------------------

def render_f_floating_runestones() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 86, 146
    gap = 14
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 42

    stones = {
        "campaign": (ICON_COMPASS, C["gold_4"], C["gold_5"], C["gold_2"]),
        "time_limited": (ICON_HOURGLASS, C["blue_4"], C["blue_5"], C["blue_1"]),
        "classic": (ICON_FLAG_MINE, C["red_4"], C["red_5"], C["red_2"]),
        "tutorial": (ICON_SCROLL, C["green_4"], C["green_5"], C["green_1"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (7 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, rune_mid, rune_hi, rune_lo = stones[m["id"]]

        d = crisp_draw(img)
        # Floating ground shadow oval underneath monolith
        d.ellipse([cx - 26, base_y + th + 4, cx + 26, base_y + th + 10], fill=C["ink_0"])

        # Asymmetric pointed runestone polygon (chiseled peak top + tapered shard bottom)
        peak_x = cx + (-4 if i % 2 == 0 else 4)
        pts = [
            (peak_x, y0),
            (x1 - 4, y0 + 16),
            (x1, y1 - 24),
            (cx + 8, y1),
            (x0 + 6, y1 - 14),
            (x0, y0 + 20),
        ]
        # Shadow offset
        pts_sh = [(px + 3, py + 4) for (px, py) in pts]
        d.polygon(pts_sh, fill=C["ink_0"])
        # Stone fill
        d.polygon(pts, fill=C["ink_2"] if not sel else C["ink_3"], outline=C["gold_4"] if sel else C["ink_5"])
        # Inner facet highlight along top-left bevel
        d.line([pts[5], pts[0], pts[1]], fill=C["gold_5"] if sel else C["gray_0"])

        # Glowing central rune channel carved from peak down to divider
        d.line([cx, y0 + 12, cx, y0 + 64], fill=C["gold_3"] if sel else rune_lo)
        d.line([x0 + 14, y0 + 64, x1 - 14, y0 + 64], fill=C["gold_4"] if sel else rune_mid)
        d.polygon([(cx, y0 + 61), (cx + 3, y0 + 64), (cx, y0 + 67), (cx - 3, y0 + 64)], fill=C["gold_5"] if sel else rune_hi)

        # Glowing rune icon
        draw_centered_map(
            img,
            cx,
            y0 + 38,
            rows,
            {"A": C["gold_5"] if sel else rune_hi, "H": C["white"] if sel else rune_mid, "M": C["gold_3"] if sel else rune_lo, "a": rune_hi, "w": C["white"]},
            shadow_col=C["ink_0"],
        )

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 78, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 98, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "F_floating_runestones")
    return img


def main() -> None:
    variants = [
        ("A_tavern_wood_cards.png", render_a_tavern_wood),
        ("B_stained_glass_arches.png", render_b_stained_glass),
        ("C_tarot_mode_cards.png", render_c_tarot_cards),
        ("D_iron_mine_hatches.png", render_d_iron_hatches),
        ("E_bounty_scrolls.png", render_e_bounty_scrolls),
        ("F_floating_runestones.png", render_f_floating_runestones),
    ]
    for fname, fn in variants:
        out = OUT_DIR / fname
        img = fn()
        img.save(out)
        print(f"Saved {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
