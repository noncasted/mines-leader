#!/usr/bin/env python3
"""Generate 6 interface-native 512x288 Apollo-palette pixel-art tile concepts (v7)
for the main menu Play screen, each directly rooted in existing Mines Leader menu UI art:

  A_profile_living_stone.png   - Menu_Profile DNA: stone slabs with moss/crown, thorns/flag, crystal, leaf embedded in the top edge
  B_altar_obsidian_brackets.png- Altar_Tablet DNA: obsidian slabs, thin gold L-brackets, 1px divider, crimson Bayer dither glow
  C_deck_card_slabs.png        - Menu_Deck DNA: rounded slate cards with diamond-lattice top, circular icon medallion & copper/gold bar
  D_lobby_stone_bevel.png      - Menu_Lobby_Panel DNA: crisp dithered slate panels, thin top+right highlight rim, clean 1px divider
  E_settings_smooth_slate.png  - Menu_Settings + Menu_Unlocks DNA: smooth curved corner shadows, clean flat color top strip
  F_play_crested_stone.png     - Menu_Play evolution: weathered chipped stone slab with a raised stone crest housing the icon
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"
FONT_DIR = REPO / "client/Assets/Art/Fonts"
OUT_DIR = REPO / "docs/media/research/menu_play_tiles_v7"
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


def draw_centered_map(
    img: Image.Image,
    cx: int,
    cy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int]],
    shadow_col: tuple[int, int, int] | None = C["ink_0"],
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
# Shared Menu Chrome (matching exact real menu UI!)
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
# Clean Native Pixel-Art Icons (slender & crisp, matching our UI)
# ---------------------------------------------------------------------------

IC_CROWN = [
    "A....AA....A",
    "AA..AAAA..AA",
    "AAA.AAAA.AAA",
    "AAAAAAAAAAAA",
    "AAHAAAAAAHAA",
    "MMMMMMMMMMMM",
    ".MMMMMMMMMM.",
]

IC_COMPASS = [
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

IC_HOURGLASS = [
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

IC_FLAG = [
    "M.............",
    "MA............",
    "MAA..AAAA.....",
    "MAAAAAAAAA....",
    "MAAAAAAAAAA...",
    "MAAAAAAAAAAA.A",
    "MAAAAAAAAAAAAA",
    "MAAAAAAAAAAAAA",
    "MAAA.AA.AAAA..",
    "MA.......AA...",
    "M.............",
    "M.............",
    "M.............",
    "M.............",
    "M.............",
]

IC_SCROLL = [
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
# A — Menu_Profile DNA: Living Stone Slabs (Moss+Crown, Crystal+Hourglass, Thorns+Flag, Leaf+Scroll)
# ---------------------------------------------------------------------------

def render_a_profile_living_stone() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 84, 134
    gap = 14
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 52

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2

        d = crisp_draw(img)
        d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

        # Smooth dark-slate stone slab (like Menu_Profile bottom slabs)
        d.rectangle([x0, y0, x1, y1], fill=C["ink_3"])
        # Curved organic dark shadow contour at bottom
        arr = np.array(img)
        for dy in range(th):
            for dx in range(tw):
                t = dx / float(tw - 1)
                rise = (1.0 - min(t, 1.0 - t) * 2.0) ** 2 * 16.0
                if (th - 1 - dy) < 12 + rise * 0.6 + math.sin(t * 5.0 + i) * 3.0:
                    arr[y0 + dy, x0 + dx] = C["ink_1"]
                elif (th - 1 - dy) < 22 + rise + math.sin(t * 4.0 + i) * 3.0:
                    arr[y0 + dy, x0 + dx] = C["ink_2"]
        img.paste(Image.fromarray(arr))
        d = crisp_draw(img)

        # Top living ledge decoration (straight from Menu_Profile.aseprite!)
        if m["id"] == "campaign":
            # Lush green moss draping over the top edge + golden crown nestled in moss!
            for dx in range(tw):
                h_m = 4 + int(math.sin(dx * 0.35) * 2 + (dx % 3 == 0))
                for k in range(h_m):
                    col = C["green_4"] if k < 2 else (C["green_3"] if k < 4 else C["green_1"])
                    d.point((x0 + dx, y0 - 1 + k), fill=col)
            draw_centered_map(img, cx, y0 - 2, IC_CROWN, {"A": C["gold_5"], "H": C["white"], "M": C["gold_3"]})
        elif m["id"] == "time_limited":
            # Icy blue crystal ridge along top edge + hourglass rising from it
            for dx in range(tw):
                h_c = 3 + (dx % 7 < 3) * 2
                for k in range(h_c):
                    col = C["blue_5"] if k == 0 else (C["blue_4"] if k < 2 else C["blue_2"])
                    d.point((x0 + dx, y0 + k), fill=col)
            draw_centered_map(img, cx, y0 - 4, IC_HOURGLASS, {"A": C["blue_5"], "M": C["gray_1"]})
        elif m["id"] == "classic":
            # Dark crimson thorns sprouting from top (exact Menu_Profile thorn motif!) + crimson/gold flag!
            for tx in range(x0 + 8, x1 - 8, 9):
                d.line([tx, y0 + 2, tx - 3, y0 - 4], fill=C["red_2"])
                d.line([tx + 1, y0 + 2, tx - 2, y0 - 3], fill=C["red_3"])
                d.line([tx + 3, y0 + 2, tx + 6, y0 - 3], fill=C["red_2"])
            draw_centered_map(img, cx + 3, y0 - 4, IC_FLAG, {"A": C["red_4"], "M": C["gold_5"]})
        else:
            # Clean weathered stone lip + small mossy sprout + scroll
            for dx in range(tw):
                h_s = 3 + int(math.sin(dx * 0.25) > 0.3)
                for k in range(h_s):
                    d.point((x0 + dx, y0 + k), fill=C["gray_0"] if k == 0 else C["ink_5"])
            for dx in range(10, 26):
                d.point((x0 + dx, y0), fill=C["green_3"])
                d.point((x0 + dx, y0 + 1), fill=C["green_2"])
            draw_centered_map(img, cx, y0 - 3, IC_SCROLL, {"H": C["wood_5"], "M": C["gray_0"], "A": C["green_4"]})

        d = crisp_draw(img)
        # Signature selected gold right + bottom-right rim (from Menu_Play/Menu_Unlocks)
        if sel:
            d.line([x0, y0, x1, y0], fill=C["gold_4"])
            d.line([x1, y0, x1, y1], fill=C["gold_4"])
            d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=C["gold_3"])
            d.line([x0, y1, x1, y1], fill=C["gold_3"])

        # Horizontal divider inside slab
        div_y = y0 + 28
        d.line([x0 + 8, div_y, x1 - 8, div_y], fill=C["gold_4"] if sel else C["ink_5"])
        d.line([x0 + 8, div_y + 1, x1 - 8, div_y + 1], fill=C["ink_0"])

        draw_mode_title(d, cx, y0 + 44, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 68, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "A_profile_living_stone")
    return img


# ---------------------------------------------------------------------------
# B — Altar_Tablet_Ready DNA: Obsidian Slabs + Thin Gold L-Brackets + Crimson Dither Glow
# ---------------------------------------------------------------------------

def render_b_altar_obsidian() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 86, 138
    gap = 12
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 48

    cfg = {
        "campaign": (IC_COMPASS, C["purp_1"], C["gold_4"]),
        "time_limited": (IC_HOURGLASS, C["blue_0"], C["blue_4"]),
        "classic": (IC_FLAG, C["red_2"], C["red_4"]),
        "tutorial": (IC_SCROLL, C["green_0"], C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, glow_c, acc_c = cfg[m["id"]]

        d = crisp_draw(img)
        d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

        # Deep obsidian Altar_Tablet body
        d.rectangle([x0, y0, x1, y1], fill=C["ink_1"])
        # Signature Altar_Tablet_Ready Bayer dithered glow patch!
        add_dither_radial_glow(
            img,
            cx,
            y0 + 30,
            34 if sel else 24,
            28 if sel else 20,
            glow_c,
            strength=0.85 if sel else 0.55,
            clip_rect=(x0 + 2, y0 + 2, x1 - 1, y1 - 1),
        )
        if sel:
            add_dither_radial_glow(
                img,
                cx,
                y0 + 30,
                18,
                14,
                C["red_3"],
                strength=0.5,
                clip_rect=(x0 + 2, y0 + 2, x1 - 1, y1 - 1),
            )

        d = crisp_draw(img)
        # Outer 1px border (gold on selected, slate on idle — exact Altar_Tablet_Ready!)
        d.rectangle([x0, y0, x1, y1], outline=C["gold_4"] if sel else C["ink_4"])
        # Signature Altar L-brackets in all 4 corners!
        br_c = C["gold_5"] if sel else C["ink_5"]
        for (bx, by, dx, dy) in [
            (x0 + 2, y0 + 2, 1, 1),
            (x1 - 2, y0 + 2, -1, 1),
            (x0 + 2, y1 - 2, 1, -1),
            (x1 - 2, y1 - 2, -1, -1),
        ]:
            d.line([bx, by, bx + dx * 6, by], fill=br_c)
            d.line([bx, by, bx, by + dy * 6], fill=br_c)

        # Clean 1px horizontal divider line (exact Altar_Tablet_Ready!)
        div_y = y0 + 54
        d.line([x0 + 8, div_y, x1 - 8, div_y], fill=C["gold_4"] if sel else C["ink_4"])

        draw_centered_map(
            img,
            cx,
            y0 + 29,
            rows,
            {"A": C["gold_5"] if sel else acc_c, "H": C["white"], "M": C["gold_3"] if sel else C["gray_0"]},
        )

        d = crisp_draw(img)
        draw_mode_title(d, cx, div_y + 14, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, div_y + 36, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_0"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "B_altar_obsidian_brackets")
    return img


# ---------------------------------------------------------------------------
# C — Menu_Deck DNA: Rounded Slate Cards + Diamond Lattice + Circular Medallion + Warm Footer
# ---------------------------------------------------------------------------

def render_c_deck_cards() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 86, 138
    gap = 12
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 48

    cfg = {
        "campaign": (IC_COMPASS, C["gold_4"], C["blue_1"]),
        "time_limited": (IC_HOURGLASS, C["blue_4"], C["blue_1"]),
        "classic": (IC_FLAG, C["red_4"], C["red_1"]),
        "tutorial": (IC_SCROLL, C["green_4"], C["green_0"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (5 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, acc_c, med_bg = cfg[m["id"]]

        d = crisp_draw(img)
        # Shadow
        d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

        # Rounded card silhouette (exact Menu_Deck.aseprite card shape!)
        border_c = C["gold_4"] if sel else C["ink_5"]
        d.rectangle([x0 + 2, y0, x1 - 2, y1], fill=C["ink_2"])
        d.rectangle([x0, y0 + 2, x1, y1 - 2], fill=C["ink_2"])
        d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=C["ink_2"])

        # Subtle diamond-lattice texture in upper card half (exact Menu_Deck "?" card back!)
        split_y = y0 + 62
        for py in range(y0 + 3, split_y):
            for px in range(x0 + 3, x1 - 2):
                if (px + py) % 6 == 0 or (px - py) % 6 == 0:
                    d.point((px, py), fill=C["ink_3"])

        # Outer rounded border
        d.line([x0 + 2, y0, x1 - 2, y0], fill=border_c)
        d.line([x0 + 2, y1, x1 - 2, y1], fill=border_c)
        d.line([x0, y0 + 2, x0, y1 - 2], fill=border_c)
        d.line([x1, y0 + 2, x1, y1 - 2], fill=border_c)
        for (px, py) in [(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)]:
            d.point((px, py), fill=border_c)

        # Circular icon medallion (exact Menu_Deck "?" circular medallion!)
        cy = y0 + 32
        d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=C["gold_4"] if sel else C["ink_5"], outline=C["ink_0"])
        d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=med_bg)
        draw_centered_map(img, cx, cy, rows, {"A": C["gold_5"] if sel else acc_c, "H": C["white"], "M": C["gold_3"] if sel else C["gray_1"]})

        d = crisp_draw(img)
        # Warm copper/gold title band (exact Menu_Deck card middle bar!)
        if sel:
            d.rectangle([x0 + 2, split_y, x1 - 2, split_y + 18], fill=C["gold_3"], outline=C["gold_4"])
            draw_mode_title(d, cx, split_y + 9, m["title"], C["ink_0"], shadow=None)
            d.rectangle([x0 + 3, split_y + 20, x1 - 3, y1 - 3], fill=C["wood_2"])
            draw_multiline_centered(d, cx, split_y + 32, m["lines"], F_TINY5_8, C["ink_0"], line_h=12)
        else:
            d.rectangle([x0 + 2, split_y, x1 - 2, split_y + 18], fill=C["ink_3"], outline=C["ink_4"])
            draw_mode_title(d, cx, split_y + 9, m["title"], C["white"])
            draw_multiline_centered(d, cx, split_y + 32, m["lines"], F_TINY5_8, C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "C_deck_card_slabs")
    return img


# ---------------------------------------------------------------------------
# D — Menu_Lobby_Panel + Menu_Navigation DNA: Dithered Slate + Crisp Top/Right Bevel
# ---------------------------------------------------------------------------

def render_d_lobby_stone_bevel() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 86, 138
    gap = 12
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 48

    cfg = {
        "campaign": (IC_COMPASS, C["gold_4"]),
        "time_limited": (IC_HOURGLASS, C["blue_4"]),
        "classic": (IC_FLAG, C["red_4"]),
        "tutorial": (IC_SCROLL, C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, acc_c = cfg[m["id"]]

        d = crisp_draw(img)
        d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

        # Exact Menu_Lobby_Panel vertical dithered dark slate!
        fill_dither_v(img, x0, y0, x1 + 1, y1 + 1, C["ink_3"], C["ink_2"])
        fill_dither_v(img, x0, y0 + th // 2, x1 + 1, y1 + 1, C["ink_2"], C["ink_1"])
        d = crisp_draw(img)

        # Crisp Menu_Lobby_Panel / Menu_Navigation top & right rim
        if sel:
            d.rectangle([x0, y0, x1, y1], outline=C["gold_4"])
            d.line([x0, y0, x1, y0], fill=C["gold_5"])
            d.line([x0, y0 + 1, x1, y0 + 1], fill=C["gold_4"])
            # 3 tiny stone notch ticks along top edge (exact Menu_Lobby_Panel!)
            for nx in (x0 + 18, cx, x1 - 18):
                d.point((nx, y0 + 2), fill=C["ink_0"])
        else:
            d.rectangle([x0, y0, x1, y1], outline=C["ink_4"])
            d.line([x0, y0, x1, y0], fill=C["gray_0"])
            d.line([x0, y0 + 1, x1, y0 + 1], fill=C["ink_5"])
            d.line([x1, y0, x1, y1], fill=C["blue_3"] if m["id"] == "time_limited" else C["ink_5"])

        # Inset dark top slot for icon
        d.rectangle([x0 + 8, y0 + 10, x1 - 8, y0 + 48], fill=C["ink_1"], outline=C["gold_3"] if sel else C["ink_4"])
        draw_centered_map(img, cx, y0 + 29, rows, {"A": C["gold_5"] if sel else acc_c, "H": C["white"], "M": C["gold_3"] if sel else C["gray_0"]})

        d = crisp_draw(img)
        # Thin 1px horizontal gold/slate line (exact Menu_Lobby_Panel!)
        div_y = y0 + 56
        d.line([x0 + 8, div_y, x1 - 8, div_y], fill=C["gold_4"] if sel else C["ink_5"])

        draw_mode_title(d, cx, div_y + 13, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, div_y + 35, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "D_lobby_stone_bevel")
    return img


# ---------------------------------------------------------------------------
# E — Menu_Settings + Menu_Unlocks DNA: Smooth Curved Corner Shadows + Flat Color Top Bar
# ---------------------------------------------------------------------------

def render_e_settings_smooth() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 86, 136
    gap = 12
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 48

    # Flat color bars taken straight from Menu_Unlocks.aseprite palette!
    bars = {
        "campaign": (IC_CROWN, C["wood_1"], C["wood_0"], C["wood_4"]),
        "time_limited": (IC_HOURGLASS, C["blue_2"], C["blue_1"], C["blue_5"]),
        "classic": (IC_FLAG, C["gold_4"], C["gold_3"], C["gold_5"]),
        "tutorial": (IC_SCROLL, C["green_2"], C["green_1"], C["green_5"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, b_hi, b_lo, b_acc = bars[m["id"]]

        d = crisp_draw(img)
        d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

        # Smooth rounded-feeling slate card with curved diagonal corner shade (exact Menu_Settings.aseprite!)
        d.rectangle([x0, y0, x1, y1], fill=C["ink_2"])
        arr = np.array(img)
        for dy in range(th):
            for dx in range(tw):
                # Subtle curved highlight in top-left & shadow in bottom-right
                d_tl = math.hypot(dx * 0.8, dy * 0.6)
                d_br = math.hypot((tw - 1 - dx) * 0.9, (th - 1 - dy) * 0.7)
                if d_tl < 36:
                    arr[y0 + dy, x0 + dx] = C["ink_3"]
                elif d_br < 38:
                    arr[y0 + dy, x0 + dx] = C["ink_1"]
        img.paste(Image.fromarray(arr))
        d = crisp_draw(img)

        # Flat Menu_Unlocks style two-tone horizontal header bar!
        bar_h = 44
        d.rectangle([x0, y0, x1, y0 + bar_h // 2], fill=b_hi)
        d.rectangle([x0, y0 + bar_h // 2, x1, y0 + bar_h], fill=b_lo)
        # Signature right-edge highlight from Menu_Unlocks bars
        d.line([x1, y0, x1, y0 + bar_h], fill=b_acc)
        d.line([x0, y0 + bar_h + 1, x1, y0 + bar_h + 1], fill=C["ink_0"])

        if sel:
            d.rectangle([x0, y0, x1, y1], outline=C["gold_4"])
            d.line([x0, y0, x1, y0], fill=C["gold_5"])

        # Crisp icon centered on the flat color bar
        draw_centered_map(
            img,
            cx,
            y0 + bar_h // 2,
            rows,
            {"A": C["ink_0"] if sel else C["white"], "H": C["white"], "M": C["ink_1"] if sel else b_acc},
            shadow_col=None if sel else C["ink_0"],
        )

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + bar_h + 18, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + bar_h + 42, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "E_settings_smooth_slate")
    return img


# ---------------------------------------------------------------------------
# F — Menu_Play Evolution: Weathered Chipped Stone Slab with Raised Crest Housing the Icon
# ---------------------------------------------------------------------------

def render_f_crested_stone() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 84, 126
    gap = 14
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

    cfg = {
        "campaign": (IC_COMPASS, C["gold_4"]),
        "time_limited": (IC_HOURGLASS, C["blue_4"]),
        "classic": (IC_FLAG, C["red_4"]),
        "tutorial": (IC_SCROLL, C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        x1, y1 = x0 + tw - 1, y0 + th - 1
        cx = (x0 + x1) // 2
        rows, acc_c = cfg[m["id"]]

        d = crisp_draw(img)
        d.rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], fill=C["ink_0"])

        # Main dark-slate body with organic bottom rock contours
        d.rectangle([x0, y0, x1, y1], fill=C["ink_3"])
        arr = np.array(img)
        for dy in range(th):
            for dx in range(tw):
                t = dx / float(tw - 1)
                rise = (1.0 - min(t, 1.0 - t) * 2.0) ** 2 * 14.0
                if (th - 1 - dy) < 10 + rise * 0.5 + math.sin(t * 5.0 + i) * 3.0:
                    arr[y0 + dy, x0 + dx] = C["ink_1"]
                elif (th - 1 - dy) < 20 + rise * 0.9 + math.sin(t * 4.0 + i) * 3.0:
                    arr[y0 + dy, x0 + dx] = C["ink_2"]
        img.paste(Image.fromarray(arr))
        d = crisp_draw(img)

        # Subtle weathered stone shoulder lip
        lip_hi = C["gold_5"] if sel else C["gray_0"]
        lip_lo = C["gold_3"] if sel else C["ink_5"]
        d.line([x0, y0, x1, y0], fill=lip_hi)
        d.line([x0, y0 + 1, x1, y0 + 1], fill=lip_lo)
        d.line([x0, y0 + 2, x1, y0 + 2], fill=C["ink_0"])

        if sel:
            d.line([x1, y0, x1, y1], fill=C["gold_4"])
            d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=C["gold_3"])
            d.line([x0, y1, x1, y1], fill=C["gold_3"])

        # Raised octagonal stone crest protruding above the top edge (breaks the flat row!)
        cw, ch = 34, 34
        cx0, cy0 = cx - cw // 2, y0 - 16
        cx1, cy1 = cx + cw // 2, y0 + 18
        pts = [
            (cx0 + 5, cy0),
            (cx1 - 5, cy0),
            (cx1, cy0 + 5),
            (cx1, cy1 - 5),
            (cx1 - 5, cy1),
            (cx0 + 5, cy1),
            (cx0, cy1 - 5),
            (cx0, cy0 + 5),
        ]
        d.polygon([(px + 2, py + 2) for (px, py) in pts], fill=C["ink_0"])
        d.polygon(pts, fill=C["ink_2"], outline=C["gold_4"] if sel else C["gray_0"])
        # Inner dark bevel
        d.line([(cx0 + 5, cy0 + 1), (cx1 - 5, cy0 + 1)], fill=C["gold_5"] if sel else C["gray_1"])

        draw_centered_map(img, cx, (cy0 + cy1) // 2, rows, {"A": C["gold_5"] if sel else acc_c, "H": C["white"], "M": C["gold_3"] if sel else C["gray_0"]})

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 34, m["title"], C["gold_5"] if sel else C["white"])
        d.line([x0 + 12, y0 + 46, x1 - 12, y0 + 46], fill=C["gold_3"] if sel else C["ink_4"])
        draw_multiline_centered(d, cx, y0 + 60, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_1"], line_h=12, shadow=C["ink_0"])

    verify_apollo(img, "F_play_crested_stone")
    return img


def main() -> None:
    variants = [
        ("A_profile_living_stone.png", render_a_profile_living_stone),
        ("B_altar_obsidian_brackets.png", render_b_altar_obsidian),
        ("C_deck_card_slabs.png", render_c_deck_cards),
        ("D_lobby_stone_bevel.png", render_d_lobby_stone_bevel),
        ("E_settings_smooth_slate.png", render_e_settings_smooth),
        ("F_play_crested_stone.png", render_f_crested_stone),
    ]
    for fname, fn in variants:
        out = OUT_DIR / fname
        img = fn()
        img.save(out)
        print(f"Saved {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
