#!/usr/bin/env python3
"""Generate 4 pixel-art variants (v4) for the main menu Play screen:
Authentic rough weathered stone slab from Menu_Play.aseprite (no dithering halos,
no fussy cracks) paired with rich, detailed 1:1 native pixel-art icons (24x24..26x26).

Outputs in docs/media/research/menu_play_tiles_v4/:
  A_painted_relics_on_raw_slab.png  - Original raw slab + colorful detailed pixel-art icons
  B_monochrome_detailed_relief.png  - Original raw slab + detailed 4-tone stone->gold engraved icons
  C_sapper_gear_tinted_lip.png      - Original slab w/ muted mode-tinted lip + detailed sapper gear icons
  D_duotone_steel_and_ember.png     - Deeper slate slab + detailed steel icons with 1 bright color accent
"""

import struct
import zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"
FONT_DIR = REPO / "client/Assets/Art/Fonts"
OUT_DIR = REPO / "docs/media/research/menu_play_tiles_v4"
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


def draw_mode_title(
    d: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    title: str,
    color: tuple[int, int, int],
) -> None:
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


def draw_centered_map(
    img: Image.Image,
    cx: int,
    cy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int]],
) -> None:
    d = crisp_draw(img)
    mh = len(rows)
    mw = max(len(r) for r in rows)
    ox = cx - mw // 2
    oy = cy - mh // 2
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

    btn(88, 224, 186, 246, "CREATE LOBBY", F_ITHACA_16, gold=True)
    btn(198, 220, 314, 250, "SEARCH", F_ITHACA_24, gold=False)
    btn(326, 224, 416, 246, "JOIN", F_ITHACA_16, gold=False)


def paste_original_slab(
    img: Image.Image,
    x: int,
    y: int,
    selected: bool,
    darker: bool = False,
    lip_tint: tuple[tuple[int, int, int], tuple[int, int, int]] | None = None,
) -> None:
    plate = (ORIG_PLATE_SEL if selected else ORIG_PLATE_BASE).copy()
    arr = np.array(plate)
    if darker:
        m3 = (arr[..., 0] == C["ink_3"][0]) & (arr[..., 1] == C["ink_3"][1]) & (arr[..., 2] == C["ink_3"][2])
        m2 = (arr[..., 0] == C["ink_2"][0]) & (arr[..., 1] == C["ink_2"][1]) & (arr[..., 2] == C["ink_2"][2])
        arr[m2, :3] = C["ink_1"]
        arr[m3, :3] = C["ink_2"]
    if lip_tint is not None and not selected:
        t_hi, t_lo = lip_tint
        # Recolor gray_0 and ink_5 in the top lip and divider line
        m_hi = (arr[..., 0] == C["gray_0"][0]) & (arr[..., 1] == C["gray_0"][1]) & (arr[..., 2] == C["gray_0"][2])
        m_lo = (arr[..., 0] == C["ink_5"][0]) & (arr[..., 1] == C["ink_5"][1]) & (arr[..., 2] == C["ink_5"][2])
        arr[m_hi, :3] = t_hi
        arr[m_lo, :3] = t_lo
    plate = Image.fromarray(arr, "RGBA")
    img.paste(plate, (x, y), plate)


# ---------------------------------------------------------------------------
# DETAILED 1:1 PIXEL-ART ICONS (24x24 .. 26x26, crisp highlights & shading)
# ---------------------------------------------------------------------------

# --- Set A: Rich painted relics (Map, Brass Hourglass, Red Flag + Spiked Mine, Wax Scroll) ---

ICON_A_CAMPAIGN = [
    ".....oooooooooooo.......",
    "....oGGGGGGGGGGGGoo.....",
    "...oGyyyyyyyyyyyyGGo....",
    "...oGyyPPPPPPPPyyGGo....",
    "..oGGyPppppppppPyGGoo...",
    "..oGyyPppddddppPyyGoo...",
    "..oGyyPpddppddpPyyGoo...",
    "..oGyyPppppppppPyyGoo...",
    "..oGyyPppdppppdPyyGoo...",
    "..oGyyPppppdpppPyyGoo...",
    "..oGyyPppRRppRRPyyGoo...",
    "..oGyyPpppRRRRpPyyGoo...",
    "..oGyyPppppRRppPyyGoo...",
    "..oGyyPpppRRRRpPyyGoo...",
    "..oGyyPppRRppRRPyyGoo...",
    "..oGyyPppppppppPyyGoo...",
    ".oGGyyPppdppdppPyyGoo...",
    ".oGyyyyPPPPPPPPyyyGoo...",
    ".oGyyyyyyyyyyyyyyyGoo...",
    ".oGGGGGGGGGGGGGGGGGoo...",
    "..oooooooooooooooooo....",
]

ICON_A_TIME = [
    "...oooooooooooooooooo...",
    "..oGGGGGGGGGGGGGGGGGGo..",
    "..oGyyyyyyyyyyyyyyyyGo..",
    "...ooGggggggggggggGoo...",
    "....oGbbBBBBBBBBbbGo....",
    "....oGbBBccccccBBbGo....",
    ".....oGbBcwwwwcBbGo.....",
    ".....oGbBccccccBbGo.....",
    "......oGbbccccbbGo......",
    ".......oGbbccbbGo.......",
    "........oGbwwbGo........",
    ".........oGccGo.........",
    ".........oGccGo.........",
    "........oGbwwbGo........",
    ".......oGbbccbbbGo......",
    "......oGbbBccBBbbGo.....",
    ".....oGbBccccccBBbGo....",
    ".....oGbBcwwwwccBbGo....",
    "....oGbBccccccccBBbGo...",
    "....oGbbccccccccbbGo....",
    "...ooGggggggggggggGoo...",
    "..oGyyyyyyyyyyyyyyyyGo..",
    "..oGGGGGGGGGGGGGGGGGGo..",
    "...oooooooooooooooooo...",
]

ICON_A_CLASSIC = [
    ".....oo.................",
    "....oGGo................",
    "....oGGoooooooooo.......",
    "....oGGoRRRRRRRRRo......",
    "....oGGoRrrrrrRRRRoo....",
    "....oGGoRrrwwrrRRRRRo...",
    "....oGGoRrrrrrRRRRRRo...",
    "....oGGoRRRRRRRRRRRRo...",
    "....oGGoRRddddRRRRRo....",
    "....oGGoRddddddRRRo.....",
    "....oGGooooooooooo......",
    "....oGGo......oo........",
    "....oGGo....ooSSoo......",
    "....oGGo..ooSSssSSoo..o.",
    "....oGGo.oSSswwwwsSSoSSo",
    "....oGGooSSswwssssSSSo..",
    "....oGGoSSssssssssSSSo..",
    "...ooGGooSSssssssSSSSo..",
    "..oSSGGSoSSssssSSSSSo...",
    "..oSSGGSSoSSSSSSSSSo....",
    "...ooGGoo..ooSSSSoo.....",
    ".....oo......oooo.......",
]

ICON_A_TUTORIAL = [
    "..oooooooooooooooooooo..",
    ".oGGGGGGGGGGGGGGGGGGGGo.",
    ".oGyyGGGGGGGGGGGGGGyyGo.",
    "..ooGggggggggggggggGoo..",
    "...oGppppppppppppppGo...",
    "...oGpPPPPPPPpPPPPpGo...",
    "...oGppppppppppppppGo...",
    "...oGpEEEEEEEEEEEEpGo...",
    "...oGppppppppppppppGo...",
    "...oGpPPPPPPPPpPPppGo...",
    "...oGppppppppppppppGo...",
    "...oGpPPPPPpPPPPpppGo...",
    "...oGpppppppppEEEppGo...",
    "...oGpPPPPPppEwEEEpGo...",
    "...oGppppppppEEEEEpGo...",
    "...oGpppppppppEEEppGo...",
    "...oGppppppppppppppGo...",
    "..ooGggggggggggggggGoo..",
    ".oGyyGGGGGGGGGGGGGGyyGo.",
    ".oGGGGGGGGGGGGGGGGGGGGo.",
    "..oooooooooooooooooooo..",
]


# --- Set B: Detailed 4-tone stone-engraved icons (turns 4-tone gold when selected) ---

ICON_B_CAMPAIGN = [
    "...........oo...........",
    "..........oHHo..........",
    ".........oHwwHo.........",
    ".........oHLLHo.........",
    "....oo..oHHLLHHo..oo....",
    "...oHHooHHLLLLHHooHHo...",
    "....oHHLLHwwwwHLLHHo....",
    "....oHLLLwwHHwwLLLHoo...",
    "..ooHLLwwwHwwHwwwLLHoo..",
    ".oHHwwwLLHwwwwHLLwwwHHo.",
    "..ooHLLwwwHwwHwwwLLHoo..",
    "....oHLLLwwHHwwLLLHo....",
    "....oHHLLHwwwwHLLHHo....",
    "...oHHooHHLLLLHHooHHo...",
    "....oo..oHHLLHHo..oo....",
    ".........oHLLHo.........",
    ".........oHwwHo.........",
    "..........oHHo..........",
    "....oooooooooooooooo....",
    "...oHHHHHHHHHHHHHHHHo...",
    "...oLLLLLLLLLLLLLLLLo...",
    "....oooooooooooooooo....",
]

ICON_B_TIME = [
    "..oooooooooooooooooo..",
    ".oHHHHHHHHHHHHHHHHHHo.",
    ".oHwwwwwwwwwwwwwwwwHo.",
    ".oLLLLLLLLLLLLLLLLLLo.",
    "..ooLLooooooooooLLoo..",
    "...oLLo..HwwH..oLLo...",
    "...oLLo.HwwwwH.oLLo...",
    "....oLLoHwwwwHoLLo....",
    ".....oLLoHwwHoLLo.....",
    "......oLLoHHoLLo......",
    ".......oLLwwLLo.......",
    "........oLHwLo........",
    "........oLHwLo........",
    ".......oLLwwLLo.......",
    "......oLLHwwHLLo......",
    ".....oLLHwwwwHLLo.....",
    "....oLLHwwwwwwHLLo....",
    "...oLLHwwwwwwwwHLLo...",
    "..ooLLooooooooooLLoo..",
    ".oHHHHHHHHHHHHHHHHHHo.",
    ".oLLLLLLLLLLLLLLLLLLo.",
    "..oooooooooooooooooo..",
]

ICON_B_CLASSIC = [
    "....oo..................",
    "...oHHo.................",
    "...oHHooooooooooo.......",
    "...oHHoHHHHHHHHHHo......",
    "...oHHoHwwwwwHHHHHo.....",
    "...oHHoHwwwwHHHHHHHo....",
    "...oHHoHHHHHHHHHHHHo....",
    "...oHHoHHHLLLLHHHHo.....",
    "...oHHoHHLLLLLLHHo......",
    "...oHHooooooooooo.......",
    "...oHHo......oo.........",
    "...oHHo....ooLLoo.......",
    "...oHHo..ooLLHHLLoo..o..",
    "...oHHo.oLLwwHHLLLLoLLo.",
    "...oHHooLLwwLLLLLLLLLo..",
    "...oHHoLLLLLLLLLLLLLLo..",
    "..ooHHooLLLLLLLLLLLLo...",
    ".oHHHHHHoLLLLLLLLLLo....",
    ".oLLLLLLo.ooLLLLoo......",
    "..oooooo....oooo........",
]

ICON_B_TUTORIAL = [
    "..oooooooo..oooooooo..",
    ".oHHHHHHHHooHHHHHHHHo.",
    ".oHwwwwwwHooHwwwwwwHo.",
    ".oHwLLLLwHooHwLLLLwHo.",
    ".oHwwwwwwHooHwwwwwwHo.",
    ".oHwLLLLwHooHwLLLLwHo.",
    ".oHwwwwwwHooHwwwwwwHo.",
    ".oHwLLLwwHooHwwLLLwHo.",
    ".oHwwwwwwHooHwwwwwwHo.",
    ".oHwLLLLwHooHwLLLLwHo.",
    ".oHwwwwwwHooHwwwwwwHo.",
    ".oHHHHHHHHooHHHHHHHHo.",
    "..ooooooooOOoooooooo..",
    "....oHHHHHHHHHHHHo....",
    "....oLLLLLLLLLLLLo....",
    ".....oooooooooooo.....",
]


# --- Set C: Detailed Sapper Gear (Lantern, Stopwatch, Sparking Sea Mine + Flag, 2x2 Board) ---

ICON_C_CAMPAIGN = [
    "........oooooo........",
    ".......oGGGGGGoo......",
    "......oGyyyyyyGGo.....",
    ".......ooGGGGoo.......",
    "........oGbbGo........",
    "......ooGbbbbGoo......",
    ".....oGGbYYYYbGGo.....",
    "....oGGbYYwwYYbGGo....",
    "....oGbYYwwwwYYbGo....",
    "....oGbYwwwwwwYbGo....",
    "....oGbYYwwwwYYbGo....",
    "....oGGbYYwwYYbGGo....",
    ".....oGGbYYYYbGGo.....",
    "......ooGbbbbGoo......",
    ".....oGGGGGGGGGGoo....",
    "....oGyyGGGGGGyyGGo...",
    "....oGggggggggggggGo..",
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
    "oGyppppppRRppppppyGo",
    "oGyppppppGGggggppyGo",
    "oGyppppppppppppppyGo",
    "oGGyppppppppppppyGGo",
    ".oGypppppbbpppppyGo.",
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
    "......oGGoooooooo.....",
    "......oGGoRRRRRRRo....",
    "......oGGoRrrrrRRRo...",
    "......oGGoRRRRRRRRo...",
    "......oGGooooooooo....",
    "....o.oGGo......o.....",
    "...oSooSSooooo.oSo....",
    "....ooSSsssssSSoo.....",
    "..ooSSsswwwssssSSoo...",
    ".oSSSswwsssssssSSSo...",
    ".oSSSssssssssssSSSo...",
    "..ooSSsssssssssSSoo...",
    "....oSSsssssssSSSo....",
    "...oSooSSSSSSSooSo....",
    "....o...ooooo...o.....",
]

ICON_C_TUTORIAL = [
    "..oooooooooooooooooo..",
    ".oSSSSSSSSSSSSSSSSSSo.",
    ".oSpppppppSSpppppppSo.",
    ".oSppBBBppSSppRRRppSo.",
    ".oSpppBBppSSppRRRRpSo.",
    ".oSpppBBppSSppRRpppSo.",
    ".oSppBBBBpSSppRRpppSo.",
    ".oSpppppppSSpppppppSo.",
    ".oSSSSSSSSSSSSSSSSSSo.",
    ".oSpppppppSSpppppppSo.",
    ".oSppEEEppSSppYYYppSo.",
    ".oSppEppEpSSppYpYppSo.",
    ".oSppEEEppSSppYYYppSo.",
    ".oSpppppppSSpppppppSo.",
    ".oSSSSSSSSSSSSSSSSSSo.",
    "..oooooooooooooooooo..",
]


# --- Set D: Detailed Steel Icons + 1 Vivid Accent Color per Mode ---

ICON_D_CAMPAIGN = [
    "....o.....oo.....o....",
    "...oAo...oAAo...oAo...",
    "...oAooooAAAAooooAo...",
    "..oAAwAAwAAAAwAAwAAo..",
    "..oAAAAAAAAAAAAAAAAo..",
    "...oLLLLLLLLLLLLLLo...",
    "...oLwwwwwwwwwwwwLo...",
    "...oLLLLLLLLLLLLLLo...",
    "....ooSSSSSSSSSSoo....",
    ".....oSSwwSSSSSSo.....",
    ".....oSSwSSSSSSSo.....",
    ".....oSSSSAASSSSo.....",
    "......oSSAAASSSo......",
    ".......oSSSSSSo.......",
    "........ooSSoo........",
    "..........oo..........",
]

ICON_D_TIME = [
    "...oooooooooooooooo...",
    "..oLLLLLLLLLLLLLLLLo..",
    "..oLwwwwwwwwwwwwwwLo..",
    "...ooSSSSSSSSSSSSoo...",
    "....oSSAAAAAAAAASSo...",
    ".....oSAAAwwAAAASo....",
    "......oSAAAAAAAASo....",
    ".......oSSAAAASSo.....",
    "........oSSAAASo......",
    ".........oSwwSo.......",
    ".........oSAAo........",
    "........oSSAAASo......",
    ".......oSSAAAASSo.....",
    "......oSAAAAAAAASo....",
    ".....oSAAAwwAAAASo....",
    "....oSSAAAAAAAAASSo...",
    "...ooSSSSSSSSSSSSoo...",
    "..oLLLLLLLLLLLLLLLLo..",
    "..oSSSSSSSSSSSSSSSSo..",
    "...oooooooooooooooo...",
]

ICON_D_CLASSIC = [
    "......oo..............",
    ".....oLLo.............",
    ".....oLLooooooooo.....",
    ".....oLLoAAAAAAAAo....",
    ".....oLLoAAwwAAAAAo...",
    ".....oLLoAAAAAAAAAo...",
    ".....oLLoAAAAAAAAo....",
    ".....oLLooooooooo.....",
    ".....oLLo......oo.....",
    ".....oLLo....ooSSoo...",
    ".....oLLo..ooSSLLSSoo.",
    ".....oLLo.oSSwwLLLLSSo",
    ".....oLLooSSwLLLLLLSSo",
    ".....oLLoSSLLLLLLLLSSo",
    "....ooLLooSSLLLLLLSSo.",
    "...oLLLLLLoSSLLLLSSo..",
    "....oooooo..ooSSoo....",
    "..............oo......",
]

ICON_D_TUTORIAL = [
    "..oooooooooooooooooo..",
    ".oLLLLLLLLLLLLLLLLLLo.",
    ".oLwwLLLLLLLLLLLLwwLo.",
    "..ooSSSSSSSSSSSSSSoo..",
    "...oSLLLLLLLLLLLLSo...",
    "...oSLSSSSSSSLSSSLSo..",
    "...oSLLLLLLLLLLLLSo...",
    "...oSLSSSSSSSSLLSLSo..",
    "...oSLLLLLLLLLLLLSo...",
    "...oSLSSSSLLLAAALLSo..",
    "...oSLLLLLLLAwAAALSo..",
    "...oSLLLLLLLAAAAALSo..",
    "...oSLLLLLLLLAAALLSo..",
    "...oSLLLLLLLLLLLLSo...",
    "..ooSSSSSSSSSSSSSSoo..",
    ".oLwwLLLLLLLLLLLLwwLo.",
    ".oLLLLLLLLLLLLLLLLLLo.",
    "..oooooooooooooooooo..",
]


# ---------------------------------------------------------------------------
# Renderers
# ---------------------------------------------------------------------------

def render_variant_a() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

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

        paste_original_slab(img, x0, y0, selected=sel)
        draw_centered_map(img, cx, y0 + 23, icons[m["id"]], cmap_a)

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "A_painted_relics_on_raw_slab")
    return img


def render_variant_b() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

    cmap_idle = {"o": C["ink_0"], "O": C["ink_1"], "w": C["white"], "H": C["gray_2"], "L": C["gray_0"]}
    cmap_sel = {"o": C["ink_0"], "O": C["gold_1"], "w": C["white"], "H": C["gold_5"], "L": C["gold_3"]}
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

        paste_original_slab(img, x0, y0, selected=sel)
        draw_centered_map(img, cx, y0 + 23, icons[m["id"]], cmap_sel if sel else cmap_idle)

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["gray_2"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["gold_4"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "B_monochrome_detailed_relief")
    return img


def render_variant_c() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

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
        "E": C["green_4"],
    }
    mode_cfg = {
        "campaign": (ICON_C_CAMPAIGN, (C["wood_4"], C["wood_2"])),
        "time_limited": (ICON_C_TIME, (C["blue_4"], C["blue_2"])),
        "classic": (ICON_C_CLASSIC, (C["red_4"], C["red_2"])),
        "tutorial": (ICON_C_TUTORIAL, (C["green_4"], C["green_2"])),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2
        icon_rows, lip_tint = mode_cfg[m["id"]]

        paste_original_slab(img, x0, y0, selected=sel, lip_tint=lip_tint)
        draw_centered_map(img, cx, y0 + 23, icon_rows, cmap_c)

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "C_sapper_gear_tinted_lip")
    return img


def render_variant_d() -> Image.Image:
    img = make_menu_bg()
    draw_top_nav(img)
    draw_bottom_controls(img)

    tw, th = 74, 118
    gap = 16
    sx = (W - (4 * tw + 3 * gap)) // 2
    base_y = 58

    mode_cfg = {
        "campaign": (ICON_D_CAMPAIGN, C["gold_4"]),
        "time_limited": (ICON_D_TIME, C["blue_4"]),
        "classic": (ICON_D_CLASSIC, C["red_4"]),
        "tutorial": (ICON_D_TUTORIAL, C["green_4"]),
    }

    for i, m in enumerate(MODES):
        sel = m["selected"]
        x0 = sx + i * (tw + gap)
        y0 = base_y - (4 if sel else 0)
        cx = x0 + tw // 2
        icon_rows, accent = mode_cfg[m["id"]]

        paste_original_slab(img, x0, y0, selected=sel, darker=True)
        cmap = {
            "o": C["ink_0"],
            "w": C["white"],
            "L": C["gray_2"] if sel else C["gray_1"],
            "S": C["ink_5"],
            "A": accent,
        }
        draw_centered_map(img, cx, y0 + 23, icon_rows, cmap)

        d = crisp_draw(img)
        draw_mode_title(d, cx, y0 + 52, m["title"], C["gold_5"] if sel else C["white"])
        draw_multiline_centered(d, cx, y0 + 72, m["lines"], F_TINY5_8, C["wood_5"] if sel else C["gray_0"], line_h=11, shadow=C["ink_0"])

    verify_apollo(img, "D_duotone_steel_and_ember")
    return img


def main() -> None:
    variants = [
        ("A_painted_relics_on_raw_slab.png", render_variant_a),
        ("B_monochrome_detailed_relief.png", render_variant_b),
        ("C_sapper_gear_tinted_lip.png", render_variant_c),
        ("D_duotone_steel_and_ember.png", render_variant_d),
    ]
    for fname, fn in variants:
        out = OUT_DIR / fname
        img = fn()
        img.save(out)
        print(f"Saved {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
