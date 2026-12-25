#!/usr/bin/env python3
"""Generate 4 minimalist pixel-art variants (v5) for the main menu Play screen:
Authentic rough weathered stone slab from Menu_Play.aseprite (74x118) with
minimalist 1:1 icons PHYSICALLY INTEGRATED into the stone slab in 4 distinct ways.

Outputs in docs/media/research/menu_play_tiles_v5/:
  A_carved_intaglio.png       - Icons carved INTO the stone as recessed intaglio (gilded on selected)
  B_stone_medallion_recess.png- Rough chiseled circular stone recess holding minimalist 1-accent icons
  C_growing_from_divider.png  - Minimalist silhouettes planted directly onto / rising from the stone shelf
  D_inlaid_stone_groove.png   - Carved line-art glyphs inlaid along a stone groove from lip to divider
"""

import struct
import zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"
FONT_DIR = REPO / "client/Assets/Art/Fonts"
OUT_DIR = REPO / "docs/media/research/menu_play_tiles_v5"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 512, 288

HEX_PALETTE = [line.strip() for line in APOLLO_TXT.read_text().splitlines() if line.strip()]


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGB = [hex_rgb(h) for h in HEX_PALETTE]
PALETTE_SET = set(PALETTE_RGB)
PALETTE_ARR = np.array(PALETTE_RGB, dtype=np.int32)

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
# Load authentic Menu_Play.aseprite plates (74x118)
# ---------------------------------------------------------------------------

def quantize_to_apollo(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    arr = np.array(rgba)
    rgb = arr[..., :3].reshape(-1, 3).astype(np.int32)
    dists = ((rgb[:, None, :] - PALETTE_ARR[None, :, :]) ** 2).sum(axis=2)
    idx = dists.argmin(axis=1)
    q = PALETTE_ARR[idx].reshape(arr.shape[0], arr.shape[1], 3).astype(np.uint8)
    out = np.dstack([q, arr[..., 3]])
    return Image.fromarray(out, "RGBA")


def load_aseprite_sheet(path: Path) -> Image.Image:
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
            layers.append(struct.unpack_from("<H", cdata, 0)[0])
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
                else:
                    rgba = bytearray()
                    for b in raw:
                        rgba.extend(palette[b])
                    im = Image.frombytes("RGBA", (cw, ch), bytes(rgba))
                cels.append((lidx, x, y, im))
    comp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for lidx, x, y, im in cels:
        if layers[lidx] & 1:
            comp.alpha_composite(im, (x, y))
    return quantize_to_apollo(comp)


def crop_unity_rect(sheet: Image.Image, x: int, y_bottom: int, w: int, h: int) -> Image.Image:
    y_top = sheet.height - y_bottom - h
    return sheet.crop((x, y_top, x + w, y_top + h))


SHEET = load_aseprite_sheet(REPO / "client/Assets/Art/Menu/Menu_Play.aseprite")
ORIG_PLATE_BASE = crop_unity_rect(SHEET, 16, 14, 74, 118)
ORIG_PLATE_SEL = crop_unity_rect(SHEET, 112, 14, 74, 118)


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


def draw_mode_title(d: ImageDraw.ImageDraw, cx: int, cy: int, title: str, color: tuple[int, int, int]) -> None:
    font = F_M5X7_16 if len(title) > 10 else F_ITHACA_16
    draw_text_centered(d, cx, cy, title, font, color, shadow=C["ink_0"])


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


def draw_icon_with_drop_shadow(
    img: Image.Image,
    cx: int,
    cy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int]],
    shadow_col: tuple[int, int, int] = C["ink_0"],
) -> None:
    d = crisp_draw(img)
    mh = len(rows)
    mw = max(len(r) for r in rows)
    ox = cx - mw // 2
    oy = cy - mh // 2
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in cmap:
                d.point((ox + rx + 1, oy + ry + 1), fill=shadow_col)
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in cmap:
                d.point((ox + rx, oy + ry), fill=cmap[ch])


def draw_intaglio_carved(
    img: Image.Image,
    cx: int,
    cy: int,
    rows: list[str],
    recess_fill: tuple[int, int, int],
    top_shadow: tuple[int, int, int],
    bot_catchlight: tuple[int, int, int],
    gilded_core: tuple[int, int, int] | None = None,
) -> None:
    """Carve a minimalist icon directly INTO the stone slab (intaglio relief):
    bottom-right edge catches light from above, top-left edge drops into dark chisel shadow,
    and interior is recessed (or inlaid with gold when selected)."""
    d = crisp_draw(img)
    mh = len(rows)
    mw = max(len(r) for r in rows)
    ox = cx - mw // 2
    oy = cy - mh // 2
    mask = set()
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch != ".":
                mask.add((rx, ry))

    # 1. Bottom-right catchlight on stone rim outside the carved stroke
    for rx, ry in mask:
        if (rx, ry + 1) not in mask:
            d.point((ox + rx, oy + ry + 1), fill=bot_catchlight)
        if (rx + 1, ry) not in mask:
            d.point((ox + rx + 1, oy + ry), fill=bot_catchlight)

    # 2. Recessed fill inside the carved shape
    for rx, ry in mask:
        # Top-left inner edge is deepest chisel shadow
        if (rx, ry - 1) not in mask or (rx - 1, ry) not in mask:
            d.point((ox + rx, oy + ry), fill=top_shadow)
        else:
            d.point((ox + rx, oy + ry), fill=gilded_core if gilded_core is not None else recess_fill)

    # For thin 1px strokes, make sure gilded core or crisp recess stays visible
    if gilded_core is not None:
        for rx, ry in mask:
            if (rx, ry - 1) not in mask and (rx, ry + 1) not in mask:
                d.point((ox + rx, oy + ry), fill=gilded_core)
            elif (rx - 1, ry) not in mask and (rx + 1, ry) not in mask:
                d.point((ox + rx, oy + ry), fill=gilded_core)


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

    btn(88, 224, 186, 246, "CREATE LOBBY", F_ITHACA_16, gold=True)
    btn(198, 220, 314, 250, "SEARCH", F_ITHACA_24, gold=False)
    btn(326, 224, 416, 246, "JOIN", F_ITHACA_16, gold=False)


def paste_original_slab(img: Image.Image, x: int, y: int, selected: bool) -> None:
    plate = ORIG_PLATE_SEL if selected else ORIG_PLATE_BASE
    img.paste(plate, (x, y), plate)


# ---------------------------------------------------------------------------
# MINIMALIST 1:1 ICONS (clean, slender, airy)
# ---------------------------------------------------------------------------

MIN_CAMPAIGN = [
    "........A........",
    "........A........",
    ".......AAA.......",
    "....MM.AAA.MM....",
    "...M...AAA...M...",
    "..M....AAA....M..",
    ".M.....A.A.....M.",
    ".M..HHH...HHH..M.",
    "HHHHHH..M..HHHHHH",
    ".M..HHH...HHH..M.",
    ".M.....H.H.....M.",
    "..M....HHH....M..",
    "...M...HHH...M...",
    "....MM.HHH.MM....",
    ".......HHH.......",
    "........H........",
    "........H........",
]

MIN_TIME = [
    "MMMMMMMMMMMMMMM",
    ".M...........M.",
    "..M.........M..",
    "..M.AAAAAAA.M..",
    "...M.AAAAA.M...",
    "....M.AAA.M....",
    ".....M.A.M.....",
    "......M.M......",
    ".......M.......",
    "......M.M......",
    ".....M.A.M.....",
    "....M.....M....",
    "...M...A...M...",
    "..M.........M..",
    "..M...AAA...M..",
    ".M...AAAAA...M.",
    ".M..AAAAAAA..M.",
    "MMMMMMMMMMMMMMM",
]

MIN_CLASSIC = [
    "M..............",
    "MA.............",
    "MAA..AAAA......",
    "MAAAAAAAAA.....",
    "MAAAAAAAAAA....",
    "MAAAAAAAAAAA..A",
    "MAAAAAAAAAAAAAA",
    "MAAAAAAAAAAAAAA",
    "MAAAAAAAAAAAAAA",
    "MAAA.AA.AAAA...",
    "MA.......AA....",
    "M..............",
    "M..............",
    "M..............",
    "M..............",
    "M..............",
    "M..............",
    "M..............",
]

MIN_TUTORIAL = [
    ".MMMMMMMMMMMMM.",
    "M.............M",
    ".MMMMMMMMMMMMM.",
    "..M.........M..",
    "..M.HHHHHHH.M..",
    "..M.........M..",
    "..M.HHHHH...M..",
    "..M.........M..",
    "..M.HHHHHHH.M..",
    "..M.........M..",
    "..M.HHH..AA.M..",
    "..M......AA.M..",
    "..M.........M..",
    ".MMMMMMMMMMMMM.",
    "M.............M",
    ".MMMMMMMMMMMMM.",
]

# Grounded / shelf-rising silhouettes for Variant C (bottom row sits flush on the stone divider!)
SHELF_CAMPAIGN = [
    "........H........",
    ".......HHH.......",
    "......HHMHH......",
    ".......HHH.......",
    "........H........",
    ".......HHH.......",
    "......HHHHH......",
    ".....HH...HH.....",
    "....HHH...HHH....",
    "....HH..M..HH....",
    "...HHH..M..HHH...",
    "...HH..MMM..HH...",
    "..HHH..MMM..HHH..",
    "..HHHHHHHHHHHHH..",
    ".MMMMMMMMMMMMMMM.",
]

SHELF_TIME = [
    ".MMMMMMMMMMMMM.",
    "..M.........M..",
    "...M.HHHHH.M...",
    "....M.HHH.M....",
    ".....M.H.M.....",
    "......M.M......",
    ".......M.......",
    "......M.M......",
    ".....M.H.M.....",
    "....M.....M....",
    "...M...H...M...",
    "..M..HHHHH..M..",
    ".M..HHHHHHH..M.",
    "MMMMMMMMMMMMMMM",
    "MMMMMMMMMMMMMMM",
]

SHELF_CLASSIC = [
    "M...............",
    "MH..............",
    "MHH..HHHH.......",
    "MHHHHHHHHH......",
    "MHHHHHHHHHH.....",
    "MHHHHHHHHHHH..H.",
    "MHHHHHHHHHHHHHH.",
    "MHHHHHHHHHHHHHH.",
    "MHHHHHHHHHHHHHH.",
    "MHHH.HH.HHHH....",
    "MH.......HH.....",
    "M...............",
    "M...............",
    "M...............",
    "M...............",
    "M...............",
    "M...............",
    "MMM.............",
    "MMMMM...........",
]

SHELF_TUTORIAL = [
    "..HHHHH...HHHHH..",
    ".HMMMMMH.HMMMMMH.",
    ".HM...MH.HM...MH.",
    ".HMMMMMH.HMMMMMH.",
    ".HM..MMH.HMM..MH.",
    ".HMMMMMH.HMMMMMH.",
    ".HM...MH.HM...MH.",
    ".HMMMMMH.HMMMMMH.",
    ".HMMMMMH.HMMMMMH.",
    ".HHHHHHH.HHHHHHH.",
    "..MMMMMMHMMMMMM..",
    "...MMMMMMMMMMM...",
    "..MMMMMMMMMMMMM..",
]

# Hollow 1px glyphs for Variant D (inlaid groove from top lip to divider)
LINE_CAMPAIGN = [
    "......H......",
    ".....H.H.....",
    "....H...H....",
    "...H..M..H...",
    "..H..M.M..H..",
    ".H..M...M..H.",
    "H..M..H..M..H",
    ".H..M...M..H.",
    "..H..M.M..H..",
    "...H..M..H...",
    "....H...H....",
    ".....H.H.....",
    "......H......",
]

LINE_TIME = [
    "HHHHHHHHHHHHH",
    ".H.........H.",
    "..H..MMM..H..",
    "...H..M..H...",
    "....H...H....",
    ".....H.H.....",
    "......H......",
    ".....H.H.....",
    "....H.M.H....",
    "...H.....H...",
    "..H...M...H..",
    ".H...MMM...H.",
    "HHHHHHHHHHHHH",
]

LINE_CLASSIC = [
    "H............",
    "HH...........",
    "H.HH..HHH....",
    "H...HH...HH..",
    "H..........H.",
    "H...HH...HH..",
    "H.HH..HHH....",
    "HH...........",
    "H............",
    "H............",
    "H............",
    "H............",
    "H............",
]

LINE_TUTORIAL = [
    ".HHHHH.HHHHH.",
    "H.....H.....H",
    "H.MMM.H.MMM.H",
    "H.....H.....H",
    "H.MM..H.MMM.H",
    "H.....H.....H",
    "H.MMM.H.MM..H",
    "H.....H.....H",
    "H.....H.....H",
    ".HHHHH.HHHHH.",
]


# ---------------------------------------------------------------------------
# VARIANT A — Carved Intaglio (Icons chiseled INTO the stone, gilded on selected)
# ---------------------------------------------------------------------------

def render_variant_a() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

    icons = {
        "campaign": MIN_CAMPAIGN,
        "time_limited": MIN_TIME,
        "classic": MIN_CLASSIC,
        "tutorial": MIN_TUTORIAL,
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2

        paste_original_slab(img, x0, y0, selected=sel)
        if sel:
            draw_intaglio_carved(
                img,
                cx,
                y0 + 23,
                icons[m["id"]],
                recess_fill=C["gold_4"],
                top_shadow=C["gold_1"],
                bot_catchlight=C["gold_5"],
                gilded_core=C["gold_4"],
            )
        else:
            draw_intaglio_carved(
                img,
                cx,
                y0 + 23,
                icons[m["id"]],
                recess_fill=C["ink_1"],
                top_shadow=C["ink_0"],
                bot_catchlight=C["ink_5"],
                gilded_core=None,
            )

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["gold_4"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "A_carved_intaglio")
    return img


# ---------------------------------------------------------------------------
# VARIANT B — Chiseled Stone Recess Medallion + Minimalist 1-Accent Icons
# ---------------------------------------------------------------------------

def render_variant_b() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

    icons = {
        "campaign": (MIN_CAMPAIGN, C["gold_4"]),
        "time_limited": (MIN_TIME, C["blue_4"]),
        "classic": (MIN_CLASSIC, C["red_4"]),
        "tutorial": (MIN_TUTORIAL, C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2
        cy = y0 + 23
        icon_rows, accent = icons[m["id"]]

        paste_original_slab(img, x0, y0, selected=sel)

        # Rough chiseled recessed stone basin (no decorative frame — just carved stone bevel!)
        d = crisp_draw(img)
        rx, ry = 14, 13
        # Bottom-right catchlight rim
        d.ellipse([cx - rx, cy - ry + 1, cx + rx, cy + ry + 1], fill=C["gold_3"] if sel else C["ink_4"])
        # Top-left deep shadow rim
        d.ellipse([cx - rx, cy - ry - 1, cx + rx, cy + ry - 1], fill=C["ink_0"])
        # Recessed dark stone floor
        d.ellipse([cx - rx + 1, cy - ry + 1, cx + rx - 1, cy + ry - 1], fill=C["ink_1"])
        # Small rough stone chips on recess rim
        d.point((cx - rx + 2, cy - ry + 2), fill=C["ink_2"])
        d.point((cx + rx - 2, cy + ry - 2), fill=C["ink_2"])

        cmap = {
            "H": C["gray_2"] if sel else C["gray_1"],
            "M": C["gold_4"] if sel else C["gray_0"],
            "A": accent,
        }
        draw_icon_with_drop_shadow(img, cx, cy, icon_rows, cmap)

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "B_stone_medallion_recess")
    return img


# ---------------------------------------------------------------------------
# VARIANT C — Minimalist Silhouettes Planted Directly on the Stone Divider Shelf
# ---------------------------------------------------------------------------

def render_variant_c() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

    icons = {
        "campaign": SHELF_CAMPAIGN,
        "time_limited": SHELF_TIME,
        "classic": SHELF_CLASSIC,
        "tutorial": SHELF_TUTORIAL,
    }
    cmap_idle = {"H": C["gray_2"], "M": C["gray_0"]}
    cmap_sel = {"H": C["gold_5"], "M": C["gold_3"]}

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2
        # Original divider line in ORIG_PLATE is at y0 + 39..40
        shelf_y = y0 + 39

        paste_original_slab(img, x0, y0, selected=sel)

        # Subtle carved stone pedestal step rising 2px from the divider shelf
        d = crisp_draw(img)
        d.rectangle([cx - 12, shelf_y - 2, cx + 12, shelf_y - 1], fill=C["gold_3"] if sel else C["ink_4"])
        d.line([cx - 11, shelf_y - 2, cx + 11, shelf_y - 2], fill=C["gold_5"] if sel else C["gray_0"])
        # Plant icon flush onto the stone pedestal!
        rows = icons[m["id"]]
        mh = len(rows)
        icon_cy = shelf_y - 2 - mh // 2
        draw_icon_with_drop_shadow(img, cx, icon_cy, rows, cmap_sel if sel else cmap_idle)

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["gold_4"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "C_growing_from_divider")
    return img


# ---------------------------------------------------------------------------
# VARIANT D — Inlaid Stone Groove (Vertical Chiseled Channel Connecting Lip -> Glyph -> Divider)
# ---------------------------------------------------------------------------

def render_variant_d() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

    icons = {
        "campaign": LINE_CAMPAIGN,
        "time_limited": LINE_TIME,
        "classic": LINE_CLASSIC,
        "tutorial": LINE_TUTORIAL,
    }
    cmap_idle = {"H": C["gray_2"], "M": C["gray_0"]}
    cmap_sel = {"H": C["gold_5"], "M": C["gold_3"]}

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2
        cy = y0 + 23
        shelf_y = y0 + 39

        paste_original_slab(img, x0, y0, selected=sel)
        d = crisp_draw(img)

        # Chiseled vertical stone channel connecting top lip -> glyph -> horizontal divider
        groove_c = C["gold_3"] if sel else C["ink_4"]
        groove_sh = C["ink_0"]
        # Top segment (lip to glyph)
        d.line([cx - 1, y0 + 6, cx - 1, cy - 9], fill=groove_sh)
        d.line([cx, y0 + 6, cx, cy - 9], fill=groove_c)
        # Bottom segment (glyph to divider)
        d.line([cx - 1, cy + 9, cx - 1, shelf_y - 1], fill=groove_sh)
        d.line([cx, cy + 9, cx, shelf_y - 1], fill=groove_c)
        # Small carved diamond notch where channel meets the divider
        d.polygon([(cx, shelf_y - 2), (cx + 3, shelf_y), (cx, shelf_y + 2), (cx - 3, shelf_y)], fill=C["gold_5"] if sel else C["gray_0"])

        # Side chiseled wings
        d.line([x0 + 8, cy, cx - 12, cy], fill=groove_c)
        d.line([cx + 12, cy, x0 + tw - 9, cy], fill=groove_c)
        d.line([x0 + 8, cy + 1, cx - 12, cy + 1], fill=groove_sh)
        d.line([cx + 12, cy + 1, x0 + tw - 9, cy + 1], fill=groove_sh)

        draw_icon_with_drop_shadow(img, cx, cy, icons[m["id"]], cmap_sel if sel else cmap_idle)

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["gold_4"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "D_inlaid_stone_groove")
    return img


def main() -> None:
    variants = [
        ("A_carved_intaglio.png", render_variant_a),
        ("B_stone_medallion_recess.png", render_variant_b),
        ("C_growing_from_divider.png", render_variant_c),
        ("D_inlaid_stone_groove.png", render_variant_d),
    ]
    for fname, fn in variants:
        out = OUT_DIR / fname
        img = fn()
        img.save(out)
        print(f"Saved {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
