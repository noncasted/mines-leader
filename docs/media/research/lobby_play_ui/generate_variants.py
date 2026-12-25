#!/usr/bin/env python3
"""Generate 4 distinct 512x288 (x2 stacked: Play+Create & Join Modal = 512x584)
Apollo-palette pixel-art UI mockups for the Play screen Tutorial tile & Private Lobby UI.

Outputs in docs/media/research/lobby_play_ui/:
  A_gilded_altar.png    - Obsidian + gold filigree + crimson/cobalt accents (Altar of Unlocks sibling)
  B_stone_bastion.png   - Weathered dark stone + warm brass + crisp emerald copied badge (Menu_Play evolution)
  C_sapper_tactical.png - Riveted steel + cyan/amber indicators + tactical LED status
  D_wax_parchment.png   - Mahogany/copper trim + high-contrast parchment code ticket & input
"""

import struct
import sys
import zlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REPO = Path("/projects/mines-leader")
R1 = REPO / "docs/media/research/complete/unlock_reward_ui"
sys.path.insert(0, str(R1))
import generate_variants as base  # noqa: E402

C = base.C
BAYER4 = base.BAYER4
W, H = 512, 288
FONT_DIR = REPO / "client/Assets/Art/Fonts"
OUT_DIR = REPO / "docs/media/research/lobby_play_ui"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Exact Ithaca-LVB75 crisp native pixel sizes at 512x288 (multiples of 8/16 avoid uneven strokes!)
F_ITHACA_24 = ImageFont.truetype(str(FONT_DIR / "Ithaca-LVB75.ttf"), 24)
F_ITHACA_16 = ImageFont.truetype(str(FONT_DIR / "Ithaca-LVB75.ttf"), 16)
F_M5X7_16 = ImageFont.truetype(str(FONT_DIR / "m5x7.ttf"), 16)
F_TINY5_8 = ImageFont.truetype(str(FONT_DIR / "Tiny5-Regular.ttf"), 8)


def load_aseprite_full(path: Path) -> Image.Image:
    """Decode first frame of an Aseprite file without cropping (full sheet coords)."""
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
    return base.quantize_to_apollo(comp)


def crop_unity_rect(sheet: Image.Image, x: int, y_bottom: int, w: int, h: int) -> Image.Image:
    y_top = sheet.height - y_bottom - h
    return sheet.crop((x, y_top, x + w, y_top + h))


MENU_PLAY_SHEET = load_aseprite_full(REPO / "client/Assets/Art/Menu/Menu_Play.aseprite")
SPR_PLATE_BASE = crop_unity_rect(MENU_PLAY_SHEET, 16, 14, 74, 118)
SPR_PLATE_SEL = crop_unity_rect(MENU_PLAY_SHEET, 112, 14, 74, 118)
SPR_ICON_TIME = crop_unity_rect(MENU_PLAY_SHEET, 16, 164, 19, 28)
SPR_ICON_CLASSIC = crop_unity_rect(MENU_PLAY_SHEET, 43, 164, 19, 28)


# ---------------------------------------------------------------------------
# Pixel drawing & crisp centered typography helpers
# ---------------------------------------------------------------------------

def draw_text_centered(
    d: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    txt: str,
    font,
    color: tuple[int, int, int],
    shadow: tuple[int, int, int] | None = None,
) -> tuple[int, int]:
    """Center text precisely by actual rendered glyph bbox (never drifts vertically!)."""
    bbox = d.textbbox((0, 0), txt, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = int(round(cx - tw / 2 - bbox[0]))
    y = int(round(cy - th / 2 - bbox[1]))
    if shadow is not None:
        d.text((x, y + 1), txt, font=font, fill=shadow)
    d.text((x, y), txt, font=font, fill=color)
    return tw, th


def draw_text_left(
    d: ImageDraw.ImageDraw,
    lx: int,
    cy: int,
    txt: str,
    font,
    color: tuple[int, int, int],
    shadow: tuple[int, int, int] | None = None,
) -> tuple[int, int]:
    bbox = d.textbbox((0, 0), txt, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = int(round(lx - bbox[0]))
    y = int(round(cy - th / 2 - bbox[1]))
    if shadow is not None:
        d.text((x, y + 1), txt, font=font, fill=shadow)
    d.text((x, y), txt, font=font, fill=color)
    return tw, th


def fill_dither_grad_v(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col_top: tuple[int, int, int],
    col_bot: tuple[int, int, int],
) -> None:
    arr = np.array(img)
    h = max(1, y1 - y0)
    for y in range(max(0, y0), min(img.height, y1)):
        t = (y - y0) / float(max(1, h - 1))
        row_b = BAYER4[y & 3]
        for x in range(max(0, x0), min(img.width, x1)):
            arr[y, x, :3] = col_bot if t > row_b[x & 3] else col_top
    img.paste(Image.fromarray(arr))


def add_dither_glow(
    img: Image.Image,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    color: tuple[int, int, int],
    strength: float = 0.55,
    clip: tuple[int, int, int, int] | None = None,
) -> None:
    arr = np.array(img)
    x0 = max(0, cx - rx) if clip is None else max(clip[0], cx - rx)
    x1 = min(img.width, cx + rx) if clip is None else min(clip[2], cx + rx)
    y0 = max(0, cy - ry) if clip is None else max(clip[1], cy - ry)
    y1 = min(img.height, cy + ry) if clip is None else min(clip[3], cy + ry)
    for y in range(y0, y1):
        dy = (y - cy) / float(max(1, ry))
        row_b = BAYER4[y & 3]
        for x in range(x0, x1):
            dx = (x - cx) / float(max(1, rx))
            dist = (dx * dx + dy * dy) ** 0.5
            if dist < 1.0:
                p = ((1.0 - dist) ** 1.6) * strength
                if p > row_b[x & 3]:
                    arr[y, x, :3] = color
    img.paste(Image.fromarray(arr))


def draw_pixel_sprite(img: Image.Image, ox: int, oy: int, pattern: list[str], cmap: dict[str, tuple[int, int, int]]) -> None:
    px = img.load()
    for y, row in enumerate(pattern):
        for x, ch in enumerate(row):
            if ch in cmap:
                dx, dy = ox + x, oy + y
                if 0 <= dx < img.width and 0 <= dy < img.height:
                    px[dx, dy] = cmap[ch] + (255,)


# ---------------------------------------------------------------------------
# Shared real Menu background, Navigation bar & 3 Mode Tiles
# ---------------------------------------------------------------------------

def make_menu_bg() -> Image.Image:
    """Reproduces the dark woven diamond backdrop of Menu.unity at native 512x288."""
    img = Image.new("RGBA", (W, H), C["ink_1"] + (255,))
    px = img.load()
    tile = 24
    for y in range(20, H):
        for x in range(W):
            tx = x % tile
            ty = (y - 20) % tile
            # Subtle diamond lattice in red_0 / red_1 like Menu_Backgrounds
            d1 = abs(tx - 12) + abs(ty - 12)
            if d1 == 12:
                px[x, y] = C["wood_0"] + (255,) if ((x + y) % 2 == 0) else C["red_1"] + (255,)
            elif (tx == 12 and ty in (4, 20)) or (ty == 12 and tx in (4, 20)):
                px[x, y] = C["red_1"] + (255,)
            elif tx in (11, 13) and ty == 12:
                px[x, y] = C["wood_0"] + (255,)
    return img


def draw_nav_bar(img: Image.Image) -> None:
    d = base.mk_draw(img)
    d.rectangle([0, 0, W - 1, 19], fill=C["ink_1"])
    d.line([0, 19, W - 1, 19], fill=C["ink_4"])
    tabs = [("UNLOCKS", False), ("DECK", False), ("PLAY", True), ("PROFILE", False), ("SETTINGS", False)]
    tw = 74
    start_x = (W - tw * len(tabs)) // 2
    for i, (label, active) in enumerate(tabs):
        x0 = start_x + i * tw
        x1 = x0 + tw - 2
        bg = C["ink_2"] if active else C["ink_1"]
        d.rectangle([x0, 0, x1, 18], fill=bg)
        if active:
            d.line([x0, 0, x1, 0], fill=C["gold_4"])
            d.line([x0, 18, x1, 18], fill=C["ink_2"])
        d.line([x0, 0, x0, 18], fill=C["ink_4"])
        d.line([x1, 0, x1, 18], fill=C["ink_4"])
        draw_text_centered(d, (x0 + x1) // 2, 10, label, F_ITHACA_16, C["gold_5"] if active else C["gray_0"], C["ink_0"])


def make_tutorial_icon(style: str) -> Image.Image:
    """19x28 pixel-art Tutorial icon matching TimeLimited (19x28) & LastManStanding (19x28)."""
    im = Image.new("RGBA", (19, 28), (0, 0, 0, 0))
    if style == "book":
        pat = [
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "...LLL.......LLL...",
            "..LWWWL.....LWWWL..",
            ".LWCCWWL...LWWCCWL.",
            ".LWCCCMWL.LWMCCCWL.",
            ".LWCMMCWLWLWCMMCWL.",
            ".LWCCCCWLWLWCCCCWL.",
            ".LWCMMCWLWLWCMMCWL.",
            ".LWCCCCWLWLWCCCCWL.",
            ".LWCMMCWLWLWCMMCWL.",
            ".LWCCCCWLWLWCCCCWL.",
            ".LWWWWWLLWLWWWWWLL.",
            "..LSSSSSLGLSSSSSL..",
            "...SSSSSLGLSSSSS...",
            "....SSSSGGSSSSS....",
            "........GG.........",
            "........GG.........",
            "........G..........",
            "...................",
            "OOOOOOOOOOOOOOOOOOO",
            "OOOOOOOOOOOOOOOOOOO",
        ]
        cmap = {
            "O": C["ink_0"], "S": C["ink_5"], "M": C["gray_0"],
            "L": C["gray_1"], "C": C["gray_2"], "W": C["white"], "G": C["gold_5"],
        }
    elif style == "scroll":
        pat = [
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "..GGGGGGGGGGGGGGG..",
            ".GLLLLLLLLLLLLLLLG.",
            ".GLCCCCCCCCCCCCCLG.",
            "..LLLLLLLLLLLLLLL..",
            "...LCCCCCCCCCCCL...",
            "...LCMMMCCCCMMCL...",
            "...LCCCCCCCCCCCL...",
            "...LCMMMMMMMMCCL...",
            "...LCCCCCCCCCCCL...",
            "...LCMMMMCCCCCCL...",
            "...LCCCCCCCCCCCL...",
            "...LCMMMMMMCCCCL...",
            "...LCCCCCCCCCCCL...",
            "..LLLLLLLLLLLLLLL..",
            ".GLCCCCCCCCCCCCCLG.",
            ".GLLLLLLLLLLLLLLLG.",
            "..GGGGGGGGGGGGGGG..",
            "...................",
            "...................",
            "OOOOOOOOOOOOOOOOOOO",
            "OOOOOOOOOOOOOOOOOOO",
        ]
        cmap = {
            "O": C["ink_0"], "M": C["ink_5"], "L": C["gray_0"],
            "C": C["gray_2"], "G": C["gold_4"],
        }
    elif style == "target":
        pat = [
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            ".........L.........",
            "......LLLLLLL......",
            "....LLCCCCCCLLL....",
            "...LCCSSSSSSCCCL...",
            "..LCSCSSSSSSCSSL...",
            "..LCSSCCCCCCSSCL...",
            ".LLCSCSGGGGCSCSLL..",
            ".LLCSCSGWWGCSCSLL..",
            ".LLCSCSGGGGCSCSLL..",
            "..LCSSCCCCCCSSCL...",
            "..LCSCSSSSSSCSSL...",
            "...LCCSSSSSSCCCL...",
            "....LLCCCCCCLLL....",
            "......LLLLLLL......",
            ".........S.........",
            "........SSS........",
            ".......SSSSS.......",
            "......SSSSSSS......",
            "...................",
            "...................",
            "OOOOOOOOOOOOOOOOOOO",
            "OOOOOOOOOOOOOOOOOOO",
        ]
        cmap = {
            "O": C["ink_0"], "S": C["ink_5"], "L": C["gray_1"],
            "C": C["gray_2"], "G": C["blue_4"], "W": C["white"],
        }
    else:  # quill_book
        pat = [
            "...................",
            "...................",
            "...................",
            "...................",
            "...................",
            ".............WW....",
            "............WGGW...",
            "...........WGGW....",
            "...LLL....WGGW.....",
            "..LPPPL..WGGWLLL...",
            ".LPPPPPLWGGWPPPPL..",
            ".LPPMMPLGGWPMMPPL..",
            ".LPPPPPLGWPPPPPPL..",
            ".LPPMMPLGLPMMPPPL..",
            ".LPPPPPLPLPPPPPPL..",
            ".LPPMMPLPLPMMPPPL..",
            ".LPPPPPLPLPPPPPPL..",
            ".LPPPPPLPLPPPPPPL..",
            ".LDDDDDLPLDDDDDDL..",
            "..DDDDDLPLDDDDDD...",
            "...DDDDLLLDDDDD....",
            ".......RRR.........",
            ".......RRR.........",
            "........R..........",
            "...................",
            "...................",
            "OOOOOOOOOOOOOOOOOOO",
            "OOOOOOOOOOOOOOOOOOO",
        ]
        cmap = {
            "O": C["ink_0"], "D": C["wood_2"], "M": C["wood_3"],
            "L": C["wood_1"], "P": C["wood_5"], "G": C["gold_5"],
            "W": C["white"], "R": C["red_3"],
        }
    draw_pixel_sprite(im, 0, 0, pat, cmap)
    return im


def draw_mode_tiles(img: Image.Image, tutorial_icon: Image.Image, selected_idx: int = 1) -> None:
    """Draws the 3 real Menu_Play mode cards cleanly centered above the action area."""
    d = base.mk_draw(img)
    card_w, card_h = 74, 118
    gap = 12
    total_w = 3 * card_w + 2 * gap
    x0 = (W - total_w) // 2
    y0 = 32

    modes = [
        ("Time Limited", ["No turn time limit,", "each player has a", "timer. Flag all mines"], SPR_ICON_TIME),
        ("Classic", ["30 sec per turn,", "infinite turns.", "First to flag wins"], SPR_ICON_CLASSIC),
        ("Tutorial", ["Learn the rules,", "cards and basics", "on training board"], tutorial_icon),
    ]
    for i, (title, lines, icon) in enumerate(modes):
        cx = x0 + i * (card_w + gap)
        plate = SPR_PLATE_SEL if i == selected_idx else SPR_PLATE_BASE
        img.alpha_composite(plate, (cx, y0))
        img.alpha_composite(icon, (cx + (card_w - icon.width) // 2, y0 + 10))
        title_font = F_M5X7_16 if len(title) > 10 else F_ITHACA_16
        draw_text_centered(d, cx + card_w // 2, y0 + 50, title, title_font, C["gold_5"] if i == selected_idx else C["gray_2"], C["ink_0"])
        for li, line in enumerate(lines):
            draw_text_centered(d, cx + card_w // 2, y0 + 70 + li * 10, line, F_TINY5_8, C["gray_0"])


# Small crisp pixel icons (7x7..9x9)
ICON_KEY = [
    "..GGG..",
    ".G...G.",
    "..GGG..",
    "...G...",
    "...GG..",
    "...G...",
    "...GG..",
]
ICON_LINK = [
    "...GGG.",
    "..G...G",
    ".GG.GG.",
    "G...G..",
    ".GGG...",
]
ICON_DOOR = [
    ".CCCCC.",
    ".C...C.",
    ".C.G.C.",
    ".C...C.",
    ".C...C.",
    ".CCCCC.",
]
ICON_COPY = [
    "..CCCCC",
    "..C...C",
    "CCCCC.C",
    "C...C.C",
    "C...CCC",
    "C...C..",
    "CCCCC..",
]
ICON_X = [
    "XX...XX",
    ".XX.XX.",
    "..XXX..",
    "..XXX..",
    ".XX.XX.",
    "XX...XX",
]
ICON_PLUS = [
    "...X...",
    "...X...",
    ".XXXXX.",
    "...X...",
    "...X...",
]
ICON_ARROW = [
    "...X...",
    "....XX.",
    "XXXXXX.",
    "....XX.",
    "...X...",
]
ICON_CHECK = [
    "......X",
    ".....XX",
    "X...XX.",
    "XX.XX..",
    ".XXX...",
    "..X....",
]


def draw_dim_overlay(base_play: Image.Image) -> Image.Image:
    """Dims Play screen cleanly in Apollo palette for Join Modal background."""
    arr = np.array(base_play.convert("RGB"), dtype=np.int32)
    dim = (arr * 0.34 + np.array(C["ink_0"]) * 0.66).astype(np.uint8)
    return base.quantize_to_apollo(Image.fromarray(dim, "RGB")).convert("RGBA")


# ===========================================================================
# VARIANT A: "Gilded Altar" (Obsidian + Gold Filigree + Crimson/Cobalt)
# ===========================================================================

def draw_altar_frame(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int,
    fill_top, fill_bot, border_outer, border_inner, corner_accent
) -> None:
    d = base.mk_draw(img)
    d.rectangle([x0, y0, x1, y1], fill=C["ink_0"])
    fill_dither_grad_v(img, x0 + 2, y0 + 2, x1 - 1, y1 - 1, fill_top, fill_bot)
    d = base.mk_draw(img)
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], outline=border_outer)
    d.line([x0 + 2, y0 + 2, x1 - 2, y0 + 2], fill=border_inner)
    # Carved filigree corner L-brackets
    cl = 6
    for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([cx, cy, cx + sx * cl, cy], fill=corner_accent)
        d.line([cx, cy, cx, cy + sy * cl], fill=corner_accent)
        d.point((cx + sx * 2, cy + sy * 2), fill=corner_accent)


def draw_altar_button(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int,
    label: str, font, top_c, mid_c, bot_c, rim_hi, rim_dk, text_c,
    icon=None, icon_cmap=None
) -> None:
    d = base.mk_draw(img)
    d.rectangle([x0, y0, x1, y1], fill=C["ink_0"])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=mid_c)
    d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=rim_hi)
    d.line([x0 + 2, y0 + 2, x1 - 2, y0 + 2], fill=top_c)
    d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=rim_dk)
    d.line([x0 + 1, y0 + 1, x0 + 1, y1 - 1], fill=rim_dk)
    d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=rim_dk)
    # Corner rivets
    for px_, py_ in [(x0 + 2, y0 + 2), (x1 - 2, y0 + 2), (x0 + 2, y1 - 2), (x1 - 2, y1 - 2)]:
        d.point((px_, py_), fill=rim_hi)
    cy = (y0 + y1) // 2
    cx = (x0 + x1) // 2
    if icon is not None:
        iw = len(icon[0])
        ih = len(icon)
        bbox = d.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0]
        total = iw + 5 + tw
        sx = cx - total // 2
        draw_pixel_sprite(img, sx, cy - ih // 2, icon, icon_cmap)
        draw_text_left(d, sx + iw + 5, cy, label, font, text_c, C["ink_0"])
    else:
        draw_text_centered(d, cx, cy, label, font, text_c, C["ink_0"])


def make_variant_a() -> Image.Image:
    play = make_menu_bg()
    draw_nav_bar(play)
    draw_mode_tiles(play, make_tutorial_icon("book"), selected_idx=1)

    # Action bar centered at y=198..224 (compact, tight buttons with bold 20-24px text!)
    # Left: CREATE (94x24), Center: SEARCH (114x28), Right: JOIN (86x24)
    add_dither_glow(play, 256, 210, 74, 24, C["red_1"], 0.65)
    add_dither_glow(play, 136, 210, 56, 20, C["gold_0"], 0.65)

    # CREATE LOBBY button (obsidian + gold filigree, crisp 16px text filling button cleanly)
    draw_altar_button(
        play, 74, 199, 184, 221, "CREATE LOBBY", F_ITHACA_16,
        C["gold_2"], C["gold_0"], C["ink_1"], C["gold_5"], C["gold_3"], C["gold_5"],
        ICON_KEY, {"G": C["gold_5"]}
    )
    # SEARCH button (crimson sanctuary CTA like UNVEIL)
    draw_altar_button(
        play, 198, 195, 314, 225, "SEARCH", F_ITHACA_24,
        C["red_4"], C["red_3"], C["red_2"], C["gold_5"], C["red_1"], C["white"]
    )
    # JOIN button (cobalt slate)
    draw_altar_button(
        play, 328, 199, 418, 221, "JOIN", F_ITHACA_16,
        C["blue_2"], C["blue_0"], C["ink_1"], C["blue_4"], C["blue_1"], C["blue_5"],
        ICON_DOOR, {"C": C["blue_5"], "G": C["gold_5"]}
    )

    # Pop-up RIGHT ABOVE CREATE LOBBY: tight gold ribbon badge with pointer arrow
    d = base.mk_draw(play)
    px0, py0, px1, py1 = 87, 175, 171, 192
    d.rectangle([px0, py0, px1, py1], fill=C["ink_0"])
    d.rectangle([px0 + 1, py0 + 1, px1 - 1, py1 - 1], fill=C["gold_1"], outline=C["gold_5"])
    d.polygon([(125, py1), (133, py1), (129, py1 + 4)], fill=C["gold_5"])
    d.polygon([(126, py1), (132, py1), (129, py1 + 3)], fill=C["gold_1"])
    draw_pixel_sprite(play, px0 + 5, py0 + 5, ICON_CHECK, {"X": C["gold_5"]})
    draw_text_left(d, px0 + 15, (py0 + py1) // 2, "LINK COPIED!", F_ITHACA_16, C["white"], C["ink_0"])

    # Code tile RIGHT BELOW CREATE LOBBY: tight obsidian-gold tablet with crisp code + copy icon + square X
    cx0, cy0, cx1, cy1 = 74, 228, 184, 250
    draw_altar_frame(play, cx0, cy0, cx1, cy1, C["ink_2"], C["ink_1"], C["gold_3"], C["gold_5"], C["gold_5"])
    d = base.mk_draw(play)
    draw_pixel_sprite(play, cx0 + 7, cy0 + 7, ICON_COPY, {"C": C["gold_4"]})
    draw_text_left(d, cx0 + 19, (cy0 + cy1) // 2, "K 9 M 4 P 2", F_ITHACA_16, C["gold_5"], C["ink_0"])
    # Compact square X cancel button
    bx0, by0, bx1, by1 = cx1 - 20, cy0 + 3, cx1 - 4, cy1 - 3
    d.rectangle([bx0, by0, bx1, by1], fill=C["red_2"], outline=C["red_4"])
    draw_pixel_sprite(play, bx0 + 5, by0 + 5, ICON_X, {"X": C["white"]})

    # --- BOTTOM HALF: JOIN LOBBY MODAL ---
    join = draw_dim_overlay(play)
    mx0, my0, mx1, my1 = 128, 72, 384, 218
    add_dither_glow(join, 256, 76, 90, 26, C["gold_1"], 0.6)
    draw_altar_frame(join, mx0, my0, mx1, my1, C["ink_2"], C["ink_1"], C["gold_4"], C["gold_5"], C["gold_5"])
    d = base.mk_draw(join)

    # Top medallion accent
    d.rectangle([244, my0 - 6, 268, my0 + 8], fill=C["ink_0"])
    d.rectangle([245, my0 - 5, 267, my0 + 7], fill=C["gold_1"], outline=C["gold_5"])
    draw_pixel_sprite(join, 253, my0 - 2, ICON_DOOR, {"C": C["gold_5"], "G": C["white"]})

    draw_text_centered(d, 256, my0 + 23, "JOIN LOBBY", F_ITHACA_24, C["gold_5"], C["ink_0"])
    d.line([mx0 + 18, my0 + 36, mx1 - 18, my0 + 36], fill=C["gold_2"])

    # Recessed code input (compact, bold 24px text fills height!)
    ix0, iy0, ix1, iy1 = mx0 + 22, my0 + 46, mx1 - 22, my0 + 74
    d.rectangle([ix0, iy0, ix1, iy1], fill=C["ink_0"])
    d.rectangle([ix0 + 1, iy0 + 1, ix1 - 1, iy1 - 1], fill=C["ink_1"], outline=C["blue_2"])
    d.line([ix0 + 2, iy0 + 2, ix1 - 2, iy0 + 2], fill=C["ink_0"])
    draw_text_centered(d, (ix0 + ix1) // 2, (iy0 + iy1) // 2, "K 9 M 4 P 2", F_ITHACA_24, C["white"], C["ink_0"])

    # Room feedback bar (high-contrast status banner with icon!)
    fx0, fy0, fx1, fy1 = mx0 + 22, my0 + 81, mx1 - 22, my0 + 101
    d.rectangle([fx0, fy0, fx1, fy1], fill=C["red_1"], outline=C["red_4"])
    draw_pixel_sprite(join, fx0 + 8, fy0 + 7, ICON_X, {"X": C["red_5"]})
    draw_text_left(d, fx0 + 22, (fy0 + fy1) // 2, "ROOM IS FULL (2/2)", F_ITHACA_16, C["white"], C["ink_0"])

    # Buttons: BACK (left) and JOIN (right), crisp 24px!
    draw_altar_button(
        join, mx0 + 22, my0 + 111, 248, my0 + 137, "BACK", F_ITHACA_24,
        C["ink_4"], C["ink_3"], C["ink_2"], C["gray_1"], C["ink_4"], C["gray_2"]
    )
    draw_altar_button(
        join, 264, my0 + 111, mx1 - 22, my0 + 137, "JOIN", F_ITHACA_24,
        C["red_4"], C["red_3"], C["red_2"], C["gold_5"], C["red_1"], C["white"]
    )

    return stack_screens(play, join, "PLAY + CREATE LOBBY", "JOIN PANEL (ROOM FEEDBACK)")


# ===========================================================================
# VARIANT B: "Stone Bastion" (Weathered Menu_Play Stone + Brass + Emerald Toast)
# ===========================================================================

def draw_stone_btn(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int,
    label: str, font, body_c, bevel_top, bevel_side, bevel_bot, text_c,
    notch: bool = True
) -> None:
    d = base.mk_draw(img)
    d.rectangle([x0, y0, x1, y1], fill=C["ink_0"])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=body_c)
    d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=bevel_top)
    d.line([x0 + 1, y0 + 2, x1 - 1, y0 + 2], fill=bevel_top)
    d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=bevel_side)
    d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=bevel_bot)
    if notch and (x1 - x0) > 40:
        # Weathered stone chips matching Menu_Play_Plate
        for nx in (x0 + 12, x0 + 13, x1 - 18, x1 - 17, x1 - 16):
            d.point((nx, y0 + 2), fill=body_c)
    draw_text_centered(d, (x0 + x1) // 2, (y0 + y1) // 2 + 1, label, font, text_c, C["ink_0"])


def make_variant_b() -> Image.Image:
    play = make_menu_bg()
    draw_nav_bar(play)
    draw_mode_tiles(play, make_tutorial_icon("scroll"), selected_idx=1)

    # Monolithic 3-key stone dock — tight height & crisp 16/24px text matching Menu_Play_Search!
    draw_stone_btn(play, 78, 199, 184, 221, "CREATE LOBBY", F_ITHACA_16, C["ink_3"], C["gold_4"], C["gold_3"], C["ink_1"], C["gold_5"])
    draw_stone_btn(play, 196, 195, 316, 225, "SEARCH", F_ITHACA_24, C["ink_3"], C["gray_1"], C["ink_4"], C["ink_1"], C["white"])
    draw_stone_btn(play, 328, 199, 418, 221, "JOIN", F_ITHACA_16, C["ink_3"], C["gray_0"], C["ink_4"], C["ink_1"], C["gray_2"])

    # Crisp emerald-green copied pill right above CREATE LOBBY
    d = base.mk_draw(play)
    px0, py0, px1, py1 = 91, 175, 171, 192
    d.rectangle([px0, py0, px1, py1], fill=C["ink_0"])
    d.rectangle([px0 + 1, py0 + 1, px1 - 1, py1 - 1], fill=C["green_1"], outline=C["green_4"])
    d.line([px0 + 1, py0 + 1, px1 - 1, py0 + 1], fill=C["green_5"])
    d.polygon([(127, py1), (135, py1), (131, py1 + 4)], fill=C["green_4"])
    draw_pixel_sprite(play, px0 + 6, py0 + 5, ICON_CHECK, {"X": C["green_5"]})
    draw_text_left(d, px0 + 16, (py0 + py1) // 2, "COPIED!", F_ITHACA_16, C["white"], C["ink_0"])

    # Docked stone code plaque directly under CREATE LOBBY (tightly hugged!)
    cx0, cy0, cx1, cy1 = 78, 226, 184, 248
    d.rectangle([cx0, cy0, cx1, cy1], fill=C["ink_0"])
    d.rectangle([cx0 + 1, cy0 + 1, cx1 - 1, cy1 - 1], fill=C["ink_2"])
    d.line([cx0 + 1, cy0 + 1, cx1 - 1, cy0 + 1], fill=C["gold_5"])
    d.line([cx1 - 1, cy0 + 1, cx1 - 1, cy1 - 1], fill=C["gold_3"])
    d.line([cx0 + 1, cy1 - 1, cx1 - 1, cy1 - 1], fill=C["ink_1"])
    draw_text_left(d, cx0 + 8, (cy0 + cy1) // 2 + 1, "K 9 M 4 P 2", F_ITHACA_16, C["gold_5"], C["ink_0"])
    draw_pixel_sprite(play, cx1 - 31, cy0 + 7, ICON_COPY, {"C": C["gray_1"]})
    d.rectangle([cx1 - 19, cy0 + 3, cx1 - 4, cy1 - 3], fill=C["red_2"], outline=C["red_3"])
    draw_pixel_sprite(play, cx1 - 15, cy0 + 8, ICON_X, {"X": C["white"]})

    # --- BOTTOM HALF: JOIN LOBBY MODAL ---
    join = draw_dim_overlay(play)
    mx0, my0, mx1, my1 = 136, 74, 376, 214
    d = base.mk_draw(join)
    d.rectangle([mx0, my0, mx1, my1], fill=C["ink_0"])
    fill_dither_grad_v(join, mx0 + 2, my0 + 4, mx1 - 1, my1 - 1, C["ink_3"], C["ink_2"])
    d = base.mk_draw(join)
    # Iconic weathered gold top slab matching Menu_Play_Plate_Selected
    d.rectangle([mx0 + 1, my0 + 1, mx1 - 1, my0 + 4], fill=C["gold_4"])
    d.line([mx0 + 1, my0 + 1, mx1 - 1, my0 + 1], fill=C["gold_5"])
    for cx_ in [mx0 + 24, mx0 + 25, mx0 + 26, mx0 + 90, mx0 + 91, mx1 - 44, mx1 - 43, mx1 - 42]:
        d.point((cx_, my0 + 4), fill=C["ink_3"])
    d.line([mx1 - 1, my0 + 1, mx1 - 1, my1 - 1], fill=C["gold_4"])
    d.line([mx0 + 1, my0 + 5, mx0 + 1, my1 - 1], fill=C["ink_4"])
    d.line([mx0 + 1, my1 - 1, mx1 - 1, my1 - 1], fill=C["ink_1"])

    draw_text_centered(d, 256, my0 + 20, "JOIN LOBBY", F_ITHACA_24, C["white"], C["ink_0"])
    d.line([mx0 + 16, my0 + 34, mx1 - 16, my0 + 34], fill=C["gold_3"])

    # Stone carved input slot
    ix0, iy0, ix1, iy1 = mx0 + 20, my0 + 43, mx1 - 20, my0 + 71
    d.rectangle([ix0, iy0, ix1, iy1], fill=C["ink_0"])
    d.rectangle([ix0 + 2, iy0 + 2, ix1 - 2, iy1 - 2], fill=C["ink_1"])
    d.line([ix0 + 1, iy1 - 1, ix1 - 1, iy1 - 1], fill=C["ink_5"])
    draw_text_centered(d, (ix0 + ix1) // 2, (iy0 + iy1) // 2 + 1, "K9M4P2", F_ITHACA_24, C["gold_5"], C["ink_0"])

    # Visual room feedback row with status diamond + bold text
    fy = my0 + 86
    # Show green joined feedback example on Variant B to illustrate success state clarity too!
    d.rectangle([mx0 + 20, fy - 10, mx1 - 20, fy + 10], fill=C["green_0"], outline=C["green_3"])
    draw_pixel_sprite(join, mx0 + 27, fy - 3, ICON_CHECK, {"X": C["green_4"]})
    draw_text_left(d, mx0 + 38, fy, "ROOM FOUND! JOINING...", F_ITHACA_16, C["green_5"], C["ink_0"])

    # Tight stone buttons
    draw_stone_btn(join, mx0 + 20, my0 + 104, 248, my0 + 130, "BACK", F_ITHACA_24, C["ink_3"], C["gray_0"], C["ink_4"], C["ink_1"], C["gray_2"])
    draw_stone_btn(join, 264, my0 + 104, mx1 - 20, my0 + 130, "JOIN", F_ITHACA_24, C["ink_3"], C["gold_5"], C["gold_3"], C["ink_1"], C["gold_5"])

    return stack_screens(play, join, "PLAY + CREATE LOBBY", "JOIN PANEL (ROOM FOUND STATE)")


# ===========================================================================
# VARIANT C: "Sapper Tactical" (Riveted Steel + Cyan/Amber LEDs)
# ===========================================================================

def draw_tactical_btn(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int,
    label: str, font, fill_c, hi_c, dk_c, accent_c, text_c,
    icon=None, icon_col=None
) -> None:
    d = base.mk_draw(img)
    d.rectangle([x0, y0, x1, y1], fill=C["ink_0"])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=fill_c)
    d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=hi_c)
    d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=dk_c)
    # Left tactical accent stripe (3px)
    d.rectangle([x0 + 2, y0 + 3, x0 + 4, y1 - 3], fill=accent_c)
    # Corner rivets
    for rx, ry in [(x1 - 3, y0 + 3), (x1 - 3, y1 - 3)]:
        d.point((rx, ry), fill=hi_c)
    cy = (y0 + y1) // 2
    cx = (x0 + x1 + 4) // 2
    if icon is not None:
        iw, ih = len(icon[0]), len(icon)
        bbox = d.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0]
        sx = cx - (iw + 4 + tw) // 2
        draw_pixel_sprite(img, sx, cy - ih // 2, icon, {"X": icon_col})
        draw_text_left(d, sx + iw + 4, cy, label, font, text_c, C["ink_0"])
    else:
        draw_text_centered(d, cx, cy, label, font, text_c, C["ink_0"])


def make_variant_c() -> Image.Image:
    play = make_menu_bg()
    draw_nav_bar(play)
    draw_mode_tiles(play, make_tutorial_icon("target"), selected_idx=1)

    # Tactical steel command bar: CREATE LOBBY (cyan stripe), SEARCH (amber primary), JOIN (steel green)
    draw_tactical_btn(play, 74, 199, 184, 221, "CREATE LOBBY", F_ITHACA_16, C["ink_3"], C["ink_5"], C["ink_1"], C["blue_4"], C["blue_5"], ICON_PLUS, C["blue_4"])
    draw_tactical_btn(play, 196, 195, 316, 225, "SEARCH", F_ITHACA_24, C["gold_2"], C["gold_5"], C["gold_0"], C["gold_5"], C["white"])
    draw_tactical_btn(play, 328, 199, 418, 221, "JOIN", F_ITHACA_16, C["ink_3"], C["ink_5"], C["ink_1"], C["green_3"], C["gray_2"], ICON_ARROW, C["green_4"])

    # Cyan tactical tag above CREATE LOBBY
    d = base.mk_draw(play)
    px0, py0, px1, py1 = 86, 175, 172, 192
    d.rectangle([px0, py0, px1, py1], fill=C["ink_0"])
    d.rectangle([px0 + 1, py0 + 1, px1 - 1, py1 - 1], fill=C["blue_0"], outline=C["blue_4"])
    d.polygon([(125, py1), (133, py1), (129, py1 + 4)], fill=C["blue_4"])
    draw_text_centered(d, (px0 + px1) // 2, (py0 + py1) // 2, "LINK COPIED!", F_ITHACA_16, C["blue_5"], C["ink_0"])

    # Tactical code module below CREATE LOBBY with cyan pulsing LED dot + crisp code + X button
    cx0, cy0, cx1, cy1 = 74, 227, 184, 250
    d.rectangle([cx0, cy0, cx1, cy1], fill=C["ink_0"])
    d.rectangle([cx0 + 1, cy0 + 1, cx1 - 1, cy1 - 1], fill=C["ink_2"], outline=C["blue_3"])
    d.rectangle([cx0 + 6, cy0 + 8, cx0 + 11, cy0 + 13], fill=C["blue_4"])
    d.point((cx0 + 7, cy0 + 9), fill=C["white"])
    draw_text_left(d, cx0 + 16, (cy0 + cy1) // 2, "K 9 M 4 P 2", F_ITHACA_16, C["white"], C["ink_0"])
    draw_pixel_sprite(play, cx1 - 31, cy0 + 8, ICON_COPY, {"C": C["blue_4"]})
    d.rectangle([cx1 - 19, cy0 + 4, cx1 - 5, cy1 - 4], fill=C["red_3"], outline=C["red_4"])
    draw_pixel_sprite(play, cx1 - 15, cy0 + 9, ICON_X, {"X": C["white"]})

    # --- BOTTOM HALF: JOIN LOBBY MODAL ---
    join = draw_dim_overlay(play)
    mx0, my0, mx1, my1 = 128, 72, 384, 218
    d = base.mk_draw(join)
    d.rectangle([mx0, my0, mx1, my1], fill=C["ink_0"])
    d.rectangle([mx0 + 1, my0 + 1, mx1 - 1, my1 - 1], fill=C["ink_2"], outline=C["ink_5"])
    d.rectangle([mx0 + 2, my0 + 2, mx1 - 2, my0 + 26], fill=C["ink_3"])
    d.line([mx0 + 2, my0 + 26, mx1 - 2, my0 + 26], fill=C["blue_3"])
    for rx in (mx0 + 6, mx1 - 7):
        d.rectangle([rx, my0 + 6, rx + 1, my0 + 7], fill=C["gray_0"])
        d.rectangle([rx, my0 + 20, rx + 1, my0 + 21], fill=C["gray_0"])
    draw_text_centered(d, 256, my0 + 14, "ENTER ROOM CODE", F_ITHACA_16, C["blue_5"], C["ink_0"])

    # 6-slot tactical code input
    ix0, iy0, ix1, iy1 = mx0 + 20, my0 + 38, mx1 - 20, my0 + 68
    d.rectangle([ix0, iy0, ix1, iy1], fill=C["ink_0"])
    d.rectangle([ix0 + 1, iy0 + 1, ix1 - 1, iy1 - 1], fill=C["ink_1"], outline=C["blue_4"])
    for (cx_, cy_, sx, sy) in [(ix0, iy0, 1, 1), (ix1, iy0, -1, 1), (ix0, iy1, 1, -1), (ix1, iy1, -1, -1)]:
        d.line([cx_, cy_, cx_ + sx * 5, cy_], fill=C["blue_5"])
        d.line([cx_, cy_, cx_, cy_ + sy * 5], fill=C["blue_5"])
    draw_text_centered(d, (ix0 + ix1) // 2, (iy0 + iy1) // 2, "K 9 M 4 P 2", F_ITHACA_24, C["white"], C["ink_0"])

    # Status strip with bold left indicator bar
    fx0, fy0, fx1, fy1 = mx0 + 20, my0 + 76, mx1 - 20, my0 + 98
    d.rectangle([fx0, fy0, fx1, fy1], fill=C["ink_1"], outline=C["red_3"])
    d.rectangle([fx0 + 1, fy0 + 1, fx0 + 6, fy1 - 1], fill=C["red_4"])
    draw_text_left(d, fx0 + 14, (fy0 + fy1) // 2, "ROOM NOT FOUND", F_ITHACA_16, C["red_5"], C["ink_0"])

    # Tactical BACK + JOIN buttons
    draw_tactical_btn(join, mx0 + 20, my0 + 108, 248, my0 + 136, "BACK", F_ITHACA_24, C["ink_3"], C["ink_5"], C["ink_1"], C["gray_0"], C["gray_2"])
    draw_tactical_btn(join, 264, my0 + 108, mx1 - 20, my0 + 136, "JOIN", F_ITHACA_24, C["blue_1"], C["blue_4"], C["blue_0"], C["blue_5"], C["white"])

    return stack_screens(play, join, "PLAY + CREATE LOBBY", "JOIN PANEL (NOT FOUND STATE)")


# ===========================================================================
# VARIANT D: "Wax & Parchment" (Mahogany/Copper + Light Parchment Code Ticket)
# ===========================================================================

def draw_wood_btn(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int,
    label: str, font, fill_c, hi_c, dk_c, nail_c, text_c
) -> None:
    d = base.mk_draw(img)
    d.rectangle([x0, y0, x1, y1], fill=C["ink_0"])
    d.rectangle([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=fill_c)
    d.line([x0 + 1, y0 + 1, x1 - 1, y0 + 1], fill=hi_c)
    d.line([x0 + 1, y1 - 1, x1 - 1, y1 - 1], fill=dk_c)
    d.line([x0 + 1, y0 + 1, x0 + 1, y1 - 1], fill=dk_c)
    d.line([x1 - 1, y0 + 1, x1 - 1, y1 - 1], fill=dk_c)
    for nx, ny in [(x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x0 + 3, y1 - 3), (x1 - 3, y1 - 3)]:
        d.point((nx, ny), fill=nail_c)
    draw_text_centered(d, (x0 + x1) // 2, (y0 + y1) // 2 + 1, label, font, text_c, C["ink_0"])


def make_variant_d() -> Image.Image:
    play = make_menu_bg()
    draw_nav_bar(play)
    draw_mode_tiles(play, make_tutorial_icon("quill_book"), selected_idx=1)

    # Warm mahogany/copper action buttons framing dark slate Search with brass trim
    draw_wood_btn(play, 78, 199, 184, 221, "CREATE LOBBY", F_ITHACA_16, C["wood_1"], C["wood_3"], C["wood_0"], C["gold_5"], C["wood_5"])
    draw_wood_btn(play, 196, 195, 316, 225, "SEARCH", F_ITHACA_24, C["ink_3"], C["gold_5"], C["ink_1"], C["gold_4"], C["white"])
    draw_wood_btn(play, 328, 199, 418, 221, "JOIN", F_ITHACA_16, C["blue_1"], C["blue_3"], C["blue_0"], C["gold_4"], C["white"])

    # Warm gold seal ribbon above CREATE LOBBY
    d = base.mk_draw(play)
    px0, py0, px1, py1 = 88, 174, 174, 191
    d.rectangle([px0, py0, px1, py1], fill=C["ink_0"])
    d.rectangle([px0 + 1, py0 + 1, px1 - 1, py1 - 1], fill=C["gold_4"], outline=C["gold_5"])
    d.line([px0 + 1, py1 - 1, px1 - 1, py1 - 1], fill=C["gold_2"])
    d.polygon([(127, py1), (135, py1), (131, py1 + 4)], fill=C["gold_4"])
    draw_text_centered(d, (px0 + px1) // 2, (py0 + py1) // 2, "LINK COPIED!", F_ITHACA_16, C["ink_0"])

    # High-contrast PARCHMENT ticket under CREATE LOBBY (dark ink code on warm parchment + wax-seal X!)
    cx0, cy0, cx1, cy1 = 78, 227, 184, 249
    d.rectangle([cx0, cy0, cx1, cy1], fill=C["ink_0"])
    d.rectangle([cx0 + 1, cy0 + 1, cx1 - 1, cy1 - 1], fill=C["wood_5"], outline=C["wood_2"])
    d.line([cx0 + 2, cy0 + 2, cx1 - 2, cy0 + 2], fill=C["white"])
    d.line([cx0 + 2, cy1 - 2, cx1 - 2, cy1 - 2], fill=C["wood_3"])
    draw_pixel_sprite(play, cx0 + 7, cy0 + 7, ICON_COPY, {"C": C["wood_1"]})
    draw_text_left(d, cx0 + 18, (cy0 + cy1) // 2 + 1, "K 9 M 4 P 2", F_ITHACA_16, C["ink_0"])
    # Wax seal red cancel button
    d.rectangle([cx1 - 20, cy0 + 3, cx1 - 4, cy1 - 3], fill=C["red_3"], outline=C["red_1"])
    d.line([cx1 - 19, cy0 + 4, cx1 - 5, cy0 + 4], fill=C["red_4"])
    draw_pixel_sprite(play, cx1 - 15, cy0 + 8, ICON_X, {"X": C["wood_5"]})

    # --- BOTTOM HALF: JOIN LOBBY MODAL ---
    join = draw_dim_overlay(play)
    mx0, my0, mx1, my1 = 128, 70, 384, 218
    d = base.mk_draw(join)
    d.rectangle([mx0, my0, mx1, my1], fill=C["ink_0"])
    fill_dither_grad_v(join, mx0 + 2, my0 + 2, mx1 - 1, my1 - 1, C["wood_1"], C["wood_0"])
    d = base.mk_draw(join)
    d.rectangle([mx0 + 1, my0 + 1, mx1 - 1, my1 - 1], outline=C["wood_3"])
    d.rectangle([mx0 + 4, my0 + 4, mx1 - 4, my1 - 4], outline=C["gold_2"])
    # Brass corners
    for cx_, cy_ in [(mx0 + 2, my0 + 2), (mx1 - 5, my0 + 2), (mx0 + 2, my1 - 5), (mx1 - 5, my1 - 5)]:
        d.rectangle([cx_, cy_, cx_ + 3, cy_ + 3], fill=C["gold_4"])
        d.point((cx_ + 1, cy_ + 1), fill=C["gold_5"])

    draw_text_centered(d, 256, my0 + 20, "JOIN LOBBY", F_ITHACA_24, C["wood_5"], C["ink_0"])
    d.line([mx0 + 22, my0 + 34, mx1 - 22, my0 + 34], fill=C["wood_2"])

    # High-contrast light parchment input card
    ix0, iy0, ix1, iy1 = mx0 + 22, my0 + 43, mx1 - 22, my0 + 73
    d.rectangle([ix0, iy0, ix1, iy1], fill=C["ink_0"])
    d.rectangle([ix0 + 1, iy0 + 1, ix1 - 1, iy1 - 1], fill=C["wood_5"], outline=C["wood_2"])
    d.line([ix0 + 2, iy0 + 2, ix1 - 2, iy0 + 2], fill=C["wood_3"])
    draw_text_centered(d, (ix0 + ix1) // 2, (iy0 + iy1) // 2 + 1, "K 9 M 4 P 2", F_ITHACA_24, C["ink_0"])

    # Wax-red error ribbon below input
    fx0, fy0, fx1, fy1 = mx0 + 22, my0 + 81, mx1 - 22, my0 + 101
    d.rectangle([fx0, fy0, fx1, fy1], fill=C["red_2"], outline=C["red_4"])
    draw_pixel_sprite(join, fx0 + 8, fy0 + 7, ICON_X, {"X": C["gold_5"]})
    draw_text_left(d, fx0 + 21, (fy0 + fy1) // 2, "ROOM IS FULL (2/2)", F_ITHACA_16, C["wood_5"], C["ink_0"])

    # Buttons: BACK + JOIN
    draw_wood_btn(join, mx0 + 22, my0 + 111, 248, my0 + 137, "BACK", F_ITHACA_24, C["ink_3"], C["gray_0"], C["ink_1"], C["gray_1"], C["gray_2"])
    draw_wood_btn(join, 264, my0 + 111, mx1 - 22, my0 + 137, "JOIN", F_ITHACA_24, C["green_2"], C["green_4"], C["green_0"], C["gold_5"], C["white"])

    return stack_screens(play, join, "PLAY + CREATE LOBBY", "JOIN PANEL (ROOM FEEDBACK)")


def stack_screens(top_img: Image.Image, bot_img: Image.Image, top_tag: str, bot_tag: str) -> Image.Image:
    """Stacks Play+Create (512x288) and Join Modal (512x288) cleanly with thin Apollo dividers."""
    out = Image.new("RGBA", (W, H * 2 + 24), C["ink_0"] + (255,))
    d = base.mk_draw(out)
    # Top label bar (12px)
    d.rectangle([0, 0, W - 1, 11], fill=C["ink_1"])
    draw_text_left(d, 8, 6, top_tag, F_TINY5_8, C["gold_4"])
    out.alpha_composite(top_img, (0, 12))
    # Middle label bar (12px)
    d.rectangle([0, H + 12, W - 1, H + 23], fill=C["ink_1"])
    d.line([0, H + 12, W - 1, H + 12], fill=C["ink_4"])
    draw_text_left(d, 8, H + 18, bot_tag, F_TINY5_8, C["gold_4"])
    out.alpha_composite(bot_img, (0, H + 24))
    out = base.quantize_to_apollo(out)
    return out


def main() -> None:
    variants = [
        ("A_gilded_altar.png", make_variant_a),
        ("B_stone_bastion.png", make_variant_b),
        ("C_sapper_tactical.png", make_variant_c),
        ("D_wax_parchment.png", make_variant_d),
    ]
    for fname, fn in variants:
        im = fn().convert("RGB")
        base.verify_apollo(im, fname)
        im.save(OUT_DIR / fname)
        # Also save 2x crisp point-upscaled preview? No, compose.py & Lightbox scale crisply; save native 512x600!
        print(f"Saved {OUT_DIR / fname} ({im.size[0]}x{im.size[1]}, Apollo OK)")


if __name__ == "__main__":
    main()
