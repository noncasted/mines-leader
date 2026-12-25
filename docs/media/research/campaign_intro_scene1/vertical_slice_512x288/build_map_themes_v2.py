#!/usr/bin/env python3
"""
Iteration 2 of Campaign Vertical-Scroll Map Background Themes (Native 512x288 Mines Leader resolution!).
Fixes every issue from v1:
- NO squashing all 15 stages into one cramped 184x144 image!
- True vertical bottom-to-top scrolling viewport (336x288 window into a tall 336x1120 15-stage tower):
  only 3-4 spacious, crisp stages visible at once with generous breathing room and a clear scroll indicator
  showing Stages 1..15 on the right rail (viewport bracket around Stages 1..4).
- ZERO muddy downsampled AI backgrounds! All 4 themes are built cleanly at native 512x288 using
  Mines Leader's actual Apollo-47 palette, real game sprites (Menu_Backgrounds, Game_Cards, Game_Cells,
  real card icons Bloodhound/Shield/Trebuchet/Excavator/CoinToss), real pixel font m5x7.ttf (+antialias),
  and clean chroma-keyed rival portraits (Bruno, Luca, Wulf, Gorn).
"""

import math
import os
import subprocess
import sys
import numpy as np

W, H = 512, 288
VIEW_W = 336   # Left/Center scrollable map viewport (336x288)
SIDE_X = 336   # Right pinned Battle Info & 15-Stage Scrollbar HUD (176x288)

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/map_theme_variants_v2"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"
SCR_REF = os.path.join(ART_DIR, "scratch/ref_menu")
FONT_M5X7 = "/projects/mines-leader/client/Assets/Art/Fonts/m5x7.ttf"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"

sys.path.insert(0, SLICE_DIR)
from pipeline_processor import load_rgba_via_magick, save_png, chroma_key_magenta, block_medoid_downsample

os.makedirs(OUT_DIR, exist_ok=True)

# Real Mines Leader Apollo-47 Palette (exact hex values from client/Assets/Art/apollo-32.aseprite)
AP = {
    "black":      (9, 10, 20, 255),
    "bg_deep":    (16, 20, 31, 255),
    "navy_dark":  (21, 29, 40, 255),
    "navy_mid":   (23, 32, 56, 255),
    "slate_dark": (32, 46, 55, 255),
    "slate_mid":  (57, 74, 80, 255),
    "slate_lt":   (87, 114, 119, 255),
    "steel":      (129, 151, 150, 255),
    "steel_hi":   (168, 181, 178, 255),
    "silver":     (199, 207, 204, 255),
    "white":      (235, 237, 233, 255),

    "blue_dark":  (37, 58, 94, 255),
    "blue_mid":   (60, 94, 139, 255),
    "blue_lt":    (79, 143, 186, 255),
    "cyan":       (115, 190, 211, 255),
    "ice":        (164, 221, 219, 255),

    "moss_void":  (25, 51, 45, 255),
    "green_dark": (37, 86, 46, 255),
    "green_mid":  (70, 130, 50, 255),
    "green_lt":   (117, 167, 67, 255),
    "green_hi":   (168, 202, 88, 255),
    "lime_pale":  (208, 218, 145, 255),

    "wood_void":  (36, 21, 39, 255),
    "burg_void":  (52, 28, 39, 255),
    "burg_dark":  (65, 29, 49, 255),
    "wood_dark":  (77, 43, 50, 255),
    "crimson_dk": (96, 44, 44, 255),
    "crimson":    (117, 36, 56, 255),
    "red_mid":    (165, 48, 48, 255),
    "red_hi":     (207, 87, 60, 255),

    "brown_dark": (122, 72, 65, 255),
    "brown_mid":  (136, 75, 43, 255),
    "tan_dark":   (173, 119, 87, 255),
    "tan_mid":    (192, 148, 115, 255),
    "parch_mid":  (215, 181, 148, 255),
    "parch_hi":   (231, 213, 179, 255),

    "amber_dark": (190, 119, 43, 255),
    "orange":     (218, 134, 62, 255),
    "gold_mid":   (222, 158, 65, 255),
    "gold_hi":    (232, 193, 112, 255),

    "plum_dark":  (30, 29, 57, 255),
    "violet_dk":  (64, 39, 81, 255),
    "violet_mid": (122, 54, 123, 255),
    "violet_hi":  (162, 62, 140, 255),
    "pink":       (198, 81, 151, 255),
}

APOLLO_RGB = np.array([v[:3] for v in AP.values()], dtype=np.float32)


def new_img(w, h, col=(0, 0, 0, 0)):
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :] = col
    return arr


def rect(img, x0, y0, x1, y1, col):
    h, w, _ = img.shape
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = col


def hline(img, x0, x1, y, col):
    rect(img, x0, y, x1, y + 1, col)


def vline(img, x, y0, y1, col):
    rect(img, x, y0, x + 1, y1, col)


def frame_box(img, x0, y0, x1, y1, border_col, fill_col=None, thickness=1):
    if fill_col is not None:
        rect(img, x0, y0, x1, y1, fill_col)
    for t in range(thickness):
        hline(img, x0 + t, x1 - t, y0 + t, border_col)
        hline(img, x0 + t, x1 - t, y1 - 1 - t, border_col)
        vline(img, x0 + t, y0 + t, y1 - t, border_col)
        vline(img, x1 - 1 - t, y0 + t, y1 - t, border_col)


def ellipse(img, cx, cy, rx, ry, col):
    h, w, _ = img.shape
    y0, y1 = max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))
    x0, x1 = max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.ogrid[y0:y1, x0:x1]
    mask = ((xx - cx) / max(0.5, rx)) ** 2 + ((yy - cy) / max(0.5, ry)) ** 2 <= 1.0
    img[y0:y1, x0:x1][mask] = col


def blit(dst, src, dx, dy):
    """Alpha-composite src onto dst at (dx, dy) with clipping."""
    dh, dw, _ = dst.shape
    sh, sw, _ = src.shape
    sx0 = max(0, -dx)
    sy0 = max(0, -dy)
    sx1 = min(sw, dw - dx)
    sy1 = min(sh, dh - dy)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    dx0, dy0 = max(0, dx), max(0, dy)
    sub_s = src[sy0:sy1, sx0:sx1]
    sub_d = dst[dy0:dy0 + (sy1 - sy0), dx0:dx0 + (sx1 - sx0)]
    sa = sub_s[..., 3:4].astype(np.float32) / 255.0
    da = sub_d[..., 3:4].astype(np.float32) / 255.0
    out_a = sa + da * (1.0 - sa)
    safe_a = np.where(out_a > 1e-5, out_a, 1.0)
    out_rgb = (sub_s[..., :3].astype(np.float32) * sa + sub_d[..., :3].astype(np.float32) * da * (1.0 - sa)) / safe_a
    sub_d[..., :3] = np.clip(np.round(out_rgb), 0, 255).astype(np.uint8)
    sub_d[..., 3:4] = np.clip(np.round(out_a * 255.0), 0, 255).astype(np.uint8)


def scale_nn(img, factor):
    return np.repeat(np.repeat(img, factor, axis=0), factor, axis=1)


def trim_alpha(img, pad=0):
    ys, xs = np.where(img[..., 3] > 20)
    if len(ys) == 0:
        return img
    y0, y1 = max(0, ys.min() - pad), min(img.shape[0], ys.max() + 1 + pad)
    x0, x1 = max(0, xs.min() - pad), min(img.shape[1], xs.max() + 1 + pad)
    return img[y0:y1, x0:x1].copy()


_TEXT_CACHE = {}
def render_text(text, pointsize=16, color="#ebede9", shadow="#090a14"):
    """Render razor-sharp pixel font (Mines Leader's real m5x7.ttf) with zero antialiasing."""
    key = (text, pointsize, color, shadow)
    if key in _TEXT_CACHE:
        return _TEXT_CACHE[key]
    tmp = os.path.join(SCR_REF, "_tmp_txt.png")
    cmd = [
        "magick", "-background", "none", "-fill", color,
        "-font", FONT_M5X7, "-pointsize", str(pointsize), "+antialias",
        f"label:{text}", f"PNG32:{tmp}",
    ]
    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fg = load_rgba_via_magick(tmp)
    # Force crisp binary alpha so zero grey halo ever appears
    fg[..., 3] = np.where(fg[..., 3] >= 128, 255, 0).astype(np.uint8)
    fg = trim_alpha(fg, pad=0)
    if shadow:
        sr = int(shadow[1:3], 16)
        sg = int(shadow[3:5], 16)
        sb = int(shadow[5:7], 16)
        h, w, _ = fg.shape
        out = new_img(w + 1, h + 1)
        sh = fg.copy()
        sh[sh[..., 3] > 0, :3] = (sr, sg, sb)
        blit(out, sh, 1, 1)
        blit(out, fg, 0, 0)
        _TEXT_CACHE[key] = out
        return out
    _TEXT_CACHE[key] = fg
    return fg


def draw_text(img, x, y, text, pointsize=16, color="#ebede9", shadow="#090a14", align="left"):
    surf = render_text(text, pointsize, color, shadow)
    if align == "center":
        x = int(x - surf.shape[1] // 2)
    elif align == "right":
        x = int(x - surf.shape[1])
    blit(img, surf, int(x), int(y))


def map_to_apollo(rgba):
    """Map RGB of opaque pixels cleanly to real Mines Leader Apollo-47 palette (perceptual Redmean)."""
    out = rgba.copy()
    mask = out[..., 3] >= 128
    if not np.any(mask):
        return out
    pix = out[mask, :3].astype(np.float32)
    diff = pix[:, None, :] - APOLLO_RGB[None, :, :]
    rmean = 0.5 * (pix[:, None, 0] + APOLLO_RGB[None, :, 0])
    w_r = 2.0 + rmean / 256.0
    w_g = 4.0
    w_b = 2.0 + (255.0 - rmean) / 256.0
    dist2 = w_r * diff[..., 0] ** 2 + w_g * diff[..., 1] ** 2 + w_b * diff[..., 2] ** 2
    idx = np.argmin(dist2, axis=1)
    out[mask, :3] = APOLLO_RGB[idx].astype(np.uint8)
    out[~mask, 3] = 0
    out[mask, 3] = 255
    return out


def extract_rival_portraits():
    """Extract clean, crisp rival portraits (Bruno, Luca, Wulf, Gorn) from the magenta spritesheet."""
    raw = load_rgba_via_magick(os.path.join(ART_DIR, "tavern_opponents_chunky_spritesheet_1798018419694.jpg"))
    rh, rw, _ = raw.shape
    qw = rw // 4
    names = ["bruno", "luca", "wulf", "gorn"]
    portraits_small = {}  # 36x36 for map node medallions
    portraits_large = {}  # 68x68 for right Battle Info sidebar

    for i, name in enumerate(names):
        cell = raw[:, i * qw:(i + 1) * qw].copy()
        cut = chroma_key_magenta(cell, tol_pink=78.0)
        trimmed = trim_alpha(cut, pad=2)
        # Fit squarely preserving aspect ratio (anchor bottom-center so shoulders sit flush on frame bottom!)
        th, tw, _ = trimmed.shape
        for target_sz, dest_dict in [(36, portraits_small), (68, portraits_large)]:
            scale = min(target_sz / float(tw), target_sz / float(th))
            nw = max(1, int(round(tw * scale)))
            nh = max(1, int(round(th * scale)))
            ds = block_medoid_downsample(trimmed, nw, nh)
            ds = map_to_apollo(ds)
            canvas = new_img(target_sz, target_sz)
            ox = (target_sz - nw) // 2
            oy = target_sz - nh  # bottom-aligned bust!
            blit(canvas, ds, ox, oy)
            dest_dict[name] = canvas
    return portraits_small, portraits_large


def load_game_sprites():
    """Load real Mines Leader sprites directly from exported Aseprite sheets."""
    mb = load_rgba_via_magick(os.path.join(SCR_REF, "Menu_Backgrounds.png"))
    gc = load_rgba_via_magick(os.path.join(SCR_REF, "Game_Cards.png"))
    cells = load_rgba_via_magick(os.path.join(SCR_REF, "Game_Cells.png"))
    mp = load_rgba_via_magick(os.path.join(SCR_REF, "Menu_Play.png"))

    sprites = {
        "bg_tile_red":    mb[275:313, 11:49].copy(),
        "bg_tile_violet": mb[323:361, 11:49].copy(),
        "bg_tile_burg":   mb[371:409, 11:49].copy(),
        "bg_tile_green":  mb[419:457, 11:49].copy(),
        "card_back_red":  gc[392:440, 6:42].copy(),
        "card_back_grn":  gc[456:504, 6:42].copy(),
        "card_frame":     gc[456:504, 51:93].copy(),
        "lantern":        cells[499:510, 3:12].copy(),
        "crown_red":      cells[485:492, 35:44].copy(),
        "tile_green":     cells[499:511, 67:79].copy(),
        "tile_red":       cells[483:495, 67:79].copy(),
        "tile_brown":     cells[483:495, 51:63].copy(),
        "flag_menu":      mp[325:352, 39:58].copy(),
    }
    # Load real 32x21 (trimmed) card icons!
    for icon in ["Bloodhound", "Adrenaline", "Shield", "Trebuchet", "Excavator", "CoinToss", "Smoke", "Frost"]:
        ic = load_rgba_via_magick(os.path.join(SCR_REF, "icons", f"{icon}.png"))
        sprites[f"icon_{icon}"] = trim_alpha(ic, pad=0)
    return sprites


def draw_moss_cluster(img, x, y, flip=False):
    """Crisp hanging green pixel moss accent matching Mines Leader's layout.webp UI frames."""
    pts = [
        (0, 0, 10, 3, "green_dark"), (2, 1, 9, 3, "green_mid"), (3, 1, 7, 2, "green_lt"),
        (1, 3, 5, 6, "green_dark"), (2, 3, 4, 5, "green_mid"),
        (7, 3, 10, 5, "green_dark"), (8, 3, 9, 4, "green_lt"),
        (10, 0, 15, 2, "green_dark"), (11, 0, 14, 1, "green_mid"),
    ]
    for x0, y0, x1, y1, ck in pts:
        if flip:
            rect(img, x - x1, y + y0, x - x0, y + y1, AP[ck])
        else:
            rect(img, x + x0, y + y0, x + x1, y + y1, AP[ck])


def draw_heart_crisp(img, cx, cy, filled=True):
    """Crisp 11x10 pixel heart on native 512x288 grid."""
    pattern = [
        "  OO   OO  ",
        " OOOO OOOO ",
        "OOHHOOOOOOO",
        "OOHHOOOOOOO",
        "OOOOOOOOOOO",
        " OOOOOOOOO ",
        "  OOOOOOO  ",
        "   OOOOO   ",
        "    OOO    ",
        "     O     ",
    ]
    base = AP["red_mid"] if filled else AP["slate_dark"]
    hi = AP["red_hi"] if filled else AP["slate_mid"]
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != " ":
                px_x = cx - 5 + dx
                px_y = cy - 5 + dy
                # dark 1px outline shadow below
                rect(img, px_x, px_y + 1, px_x + 1, px_y + 2, AP["black"])
                rect(img, px_x, px_y, px_x + 1, px_y + 1, hi if ch == "H" else base)


def draw_pack_badge(img, cx, cy, sprites, claimed=False):
    """Crisp floating Card Pack reward tag next to Pack Milestone stages (+1 PACK)."""
    w, h = 56, 28
    x0, y0 = cx - w // 2, cy - h // 2
    border = AP["green_lt"] if claimed else AP["gold_mid"]
    fill = AP["moss_void"] if claimed else AP["navy_dark"]
    rect(img, x0 + 2, y0 + 2, x0 + w + 2, y0 + h + 2, (9, 10, 20, 160))
    frame_box(img, x0, y0, x0 + w, y0 + h, border, fill, thickness=1)
    # Mini real card back (18x24) from Game_Cards.png
    cb = block_medoid_downsample(sprites["card_back_grn"] if claimed else sprites["card_back_red"], 16, 22)
    blit(img, cb, x0 + 4, y0 + 3)
    draw_text(img, x0 + 24, y0 + 4, "PACK" if not claimed else "GOT!", 16, "#e8c170" if not claimed else "#a8ca58")
    draw_text(img, x0 + 24, y0 + 15, "+1" if not claimed else "OK", 16, "#ebede9")


def draw_crown_pixel(img, cx, cy, col=None, hi=None):
    col = col or AP["gold_mid"]
    hi = hi or AP["gold_hi"]
    pat = [
        "O   O   O",
        "OO OOO OO",
        "OHHOHOOHH",
        "OOOOOOOOO",
        " OOOOOOO ",
    ]
    for dy, r in enumerate(pat):
        for dx, c in enumerate(r):
            if c != " ":
                rect(img, cx - 4 + dx, cy - 2 + dy, cx - 3 + dx, cy - 1 + dy, hi if c == "H" else col)


# ==============================================================================
# 4 CLEAN, DISTINCT, NON-SLOP VERTICAL-SCROLL BACKGROUND THEMES (336x288 WINDOW)
# ==============================================================================

def bg_theme_A_native_slate(sprites):
    """A: Native Mines Leader diamond tapestry (real Menu_Backgrounds.png tile!) + stone rails & moss."""
    bg = new_img(VIEW_W, H, AP["bg_deep"])
    tile = sprites["bg_tile_green"]
    tw, th = tile.shape[1], tile.shape[0]
    for y in range(0, H, th):
        for x in range(0, VIEW_W, tw):
            blit(bg, tile, x, y)
    # Architectural dark wood side moldings framing the vertical scroll shaft (matches layout.webp!)
    rect(bg, 0, 0, 12, H, AP["black"])
    rect(bg, 2, 0, 10, H, AP["burg_void"])
    vline(bg, 9, 0, H, AP["wood_dark"])
    vline(bg, 11, 0, H, AP["black"])
    rect(bg, VIEW_W - 12, 0, VIEW_W, H, AP["black"])
    rect(bg, VIEW_W - 10, 0, VIEW_W - 2, H, AP["burg_void"])
    vline(bg, VIEW_W - 10, 0, H, AP["wood_dark"])
    vline(bg, VIEW_W - 12, 0, H, AP["black"])
    # Subtle brass rivets along vertical scroll rails
    for ry in range(18, H, 48):
        rect(bg, 4, ry, 8, ry + 4, AP["amber_dark"])
        rect(bg, 5, ry, 7, ry + 2, AP["gold_hi"])
        rect(bg, VIEW_W - 8, ry, VIEW_W - 4, ry + 4, AP["amber_dark"])
        rect(bg, VIEW_W - 7, ry, VIEW_W - 5, ry + 2, AP["gold_hi"])
    # Mines Leader signature green moss tufts clinging to the wooden frame edges!
    draw_moss_cluster(bg, 12, 26, flip=False)
    draw_moss_cluster(bg, VIEW_W - 12, 92, flip=True)
    draw_moss_cluster(bg, 12, 188, flip=False)
    draw_moss_cluster(bg, VIEW_W - 12, 240, flip=True)
    # Act I watermark plaque cleanly in bottom-right corner (zero overlap!)
    frame_box(bg, VIEW_W - 116, H - 23, VIEW_W - 18, H - 7, AP["slate_mid"], AP["bg_deep"])
    draw_text(bg, VIEW_W - 67, H - 20, "ACT I: TAVERN", 16, "#819796", align="center")
    return bg


def bg_theme_B_parchment_scroll(sprites):
    """B: Slay-the-Spire / Inscryption style vertical unrolled Tournament Parchment Scroll over tavern table!"""
    bg = new_img(VIEW_W, H, AP["wood_void"])
    # Dark oak tavern table planks on left & right margins (x=0..34, x=302..336)
    for x in range(0, VIEW_W, 24):
        rect(bg, x, 0, x + 23, H, AP["burg_void"])
        vline(bg, x + 23, 0, H, AP["black"])
        vline(bg, x + 1, 0, H, AP["wood_dark"])
    # Subtle drop shadow of unrolled parchment scroll onto the oak table
    rect(bg, 26, 0, VIEW_W - 22, H, (9, 10, 20, 175))
    # Crisp unrolled vertical parchment sheet (x=30..306) with hand-inked torn/aged vertical edges!
    px0, px1 = 30, VIEW_W - 30
    rect(bg, px0, 0, px1, H, AP["tan_dark"])
    rect(bg, px0 + 3, 0, px1 - 3, H, AP["parch_mid"])
    rect(bg, px0 + 8, 0, px1 - 8, H, AP["parch_hi"])
    # Subtle deckled parchment notches along left & right edges (pure crisp pixel art!)
    for y in range(0, H, 16):
        notch = (y // 16 * 7 + 3) % 4
        if notch == 0:
            rect(bg, px0, y, px0 + 3, y + 5, AP["burg_void"])
            rect(bg, px0 + 3, y, px0 + 5, y + 5, AP["tan_dark"])
        elif notch == 2:
            rect(bg, px1 - 3, y + 4, px1, y + 9, AP["burg_void"])
            rect(bg, px1 - 5, y + 4, px1 - 3, y + 9, AP["tan_dark"])
    # Double inked cartographer border line inside scroll
    vline(bg, px0 + 11, 0, H, AP["tan_dark"])
    vline(bg, px1 - 12, 0, H, AP["tan_dark"])
    vline(bg, px0 + 14, 0, H, AP["parch_mid"])
    vline(bg, px1 - 15, 0, H, AP["parch_mid"])
    # Subtle cartographer compass ticks & inked grid crosshairs (clean, zero clutter!)
    for gy in range(32, H, 64):
        hline(bg, px0 + 14, px0 + 24, gy, AP["tan_dark"])
        hline(bg, px1 - 24, px1 - 14, gy, AP["tan_dark"])
        for gx in [98, 168, 238]:
            hline(bg, gx - 3, gx + 4, gy, AP["parch_mid"])
            vline(bg, gx, gy - 3, gy + 4, AP["parch_mid"])
    # Act I inked banner stamp cleanly at bottom-right of parchment (zero overlap!)
    frame_box(bg, px1 - 114, H - 23, px1 - 18, H - 7, AP["brown_dark"], AP["parch_mid"])
    draw_text(bg, px1 - 66, H - 20, "ACT I: TAVERN", 16, "#4d2b32", shadow=None, align="center")
    return bg


def bg_theme_C_tavern_carpet(sprites):
    """C: Warm Medieval Tavern Hall floor — dark timber planks + royal crimson carpet runner + tables & candles!"""
    bg = new_img(VIEW_W, H, AP["wood_void"])
    # Warm horizontal oak floorboards with staggered plank seams
    plank_h = 18
    for row, y in enumerate(range(0, H, plank_h)):
        col_main = AP["wood_dark"] if row % 2 == 0 else AP["burg_void"]
        col_hi = AP["brown_dark"] if row % 2 == 0 else AP["wood_dark"]
        rect(bg, 0, y, VIEW_W, y + plank_h, col_main)
        hline(bg, 0, VIEW_W, y, AP["black"])
        hline(bg, 0, VIEW_W, y + 1, col_hi)
        off = (row * 53) % 88
        for x in range(off, VIEW_W, 88):
            vline(bg, x, y, y + plank_h, AP["black"])
            # Tiny wood nail dots
            rect(bg, x + 3, y + 4, x + 5, y + 6, AP["black"])
            rect(bg, x + 3, y + plank_h - 6, x + 5, y + plank_h - 4, AP["black"])

    # Royal embroidered crimson tavern carpet runner climbing up the center (x=66..270)!
    cx0, cx1 = 66, VIEW_W - 66
    rect(bg, cx0 - 3, 0, cx1 + 3, H, AP["black"])
    rect(bg, cx0, 0, cx1, H, AP["crimson"])
    rect(bg, cx0 + 4, 0, cx1 - 4, H, AP["gold_mid"])
    rect(bg, cx0 + 6, 0, cx1 - 6, H, AP["crimson_dk"])
    # Subtle woven diamond pattern down the crimson carpet
    for y in range(0, H + 32, 32):
        for dx in range(-2, 3):
            dcx = VIEW_W // 2 + dx * 36
            for d in range(10):
                rect(bg, dcx - d, y - 10 + d, dcx - d + 1, y - 9 + d, AP["crimson"])
                rect(bg, dcx + d, y - 10 + d, dcx + d + 1, y - 9 + d, AP["crimson"])
                rect(bg, dcx - d, y + 10 - d, dcx - d + 1, y + 11 - d, AP["crimson"])
                rect(bg, dcx + d, y + 10 - d, dcx + d + 1, y + 11 - d, AP["crimson"])

    # Clean top-down medieval tavern props tucked neatly along left & right aisles (zero overlap with nodes!)
    # Wooden barrels & round tavern tables with warm candle glow!
    for tx, ty in [(26, 224), (308, 178), (28, 92), (306, 46)]:
        # Round tavern table
        ellipse(bg, tx, ty + 2, 20, 20, AP["black"])
        ellipse(bg, tx, ty, 19, 19, AP["brown_mid"])
        ellipse(bg, tx, ty, 16, 16, AP["brown_dark"])
        # Warm glowing tabletop candle
        ellipse(bg, tx + 4, ty - 4, 8, 8, AP["amber_dark"])
        rect(bg, tx + 2, ty - 6, tx + 6, ty - 2, AP["parch_hi"])
        rect(bg, tx + 3, ty - 5, tx + 5, ty - 3, AP["gold_hi"])
    # Wooden ale barrels in corners
    for bx, by in [(24, 152), (310, 250)]:
        ellipse(bg, bx, by + 2, 13, 13, AP["black"])
        ellipse(bg, bx, by, 12, 12, AP["slate_dark"])
        ellipse(bg, bx, by, 10, 10, AP["wood_dark"])
        hline(bg, bx - 8, bx + 9, by - 3, AP["black"])
        hline(bg, bx - 8, bx + 9, by + 3, AP["black"])

    # Wooden staircase steps peeking at the very top (hinting the climb to Floor II!)
    for s in range(4):
        sy = s * 5
        rect(bg, 118, sy, 218, sy + 4, AP["brown_mid"] if s % 2 == 0 else AP["wood_dark"])
        hline(bg, 118, 218, sy, AP["tan_dark"])
        hline(bg, 118, 218, sy + 4, AP["black"])

    frame_box(bg, VIEW_W - 116, H - 23, VIEW_W - 10, H - 7, AP["gold_mid"], AP["burg_void"])
    draw_text(bg, VIEW_W - 63, H - 20, "FLOOR I: HALL", 16, "#e8c170", align="center")
    return bg


def bg_theme_D_snowy_lantern_trail(sprites):
    """D: Crisp Shovel-Knight / Loop-Hero pixel-art snowy night trail with warm glowing lanterns & dark pines!"""
    bg = new_img(VIEW_W, H, AP["bg_deep"])
    # Deep winter night ground gradient bands (clean Apollo-47 blues, zero noise!)
    rect(bg, 0, 0, VIEW_W, H, AP["navy_dark"])
    rect(bg, 28, 0, VIEW_W - 28, H, AP["navy_mid"])

    # Clean winding cobblestone / cleared winter trail climbing bottom-to-top
    trail_pts = [(168, 296), (112, 232), (226, 164), (116, 94), (218, 22), (168, -20)]
    for i in range(len(trail_pts) - 1):
        x0, y0 = trail_pts[i]
        x1, y1 = trail_pts[i + 1]
        steps = 40
        for s in range(steps + 1):
            t = s / float(steps)
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            ellipse(bg, cx, cy, 34, 24, AP["blue_dark"])
    for i in range(len(trail_pts) - 1):
        x0, y0 = trail_pts[i]
        x1, y1 = trail_pts[i + 1]
        steps = 40
        for s in range(steps + 1):
            t = s / float(steps)
            cx = int(round(x0 + (x1 - x0) * t))
            cy = int(round(y0 + (y1 - y0) * t))
            ellipse(bg, cx, cy, 24, 16, AP["slate_dark"])
    # Subtle snow banks / stepping stones along path
    for sx, sy in [(144, 260), (168, 200), (178, 128), (156, 58)]:
        ellipse(bg, sx, sy, 9, 5, AP["slate_mid"])
        ellipse(bg, sx - 1, sy - 1, 7, 3, AP["slate_lt"])

    # Layered crisp pixel-art winter pine trees framing left and right edges!
    def draw_pine(tx, ty, sc=1.0):
        # Trunk
        rect(bg, tx - 3, ty + int(10 * sc), tx + 4, ty + int(18 * sc), AP["burg_void"])
        # 3 crisp triangular foliage tiers with snow highlight tips
        for tier, (w_t, h_t, dy) in enumerate([(14, 14, -18), (19, 15, -6), (23, 15, 6)]):
            wt = int(w_t * sc)
            ht = int(h_t * sc)
            y_top = ty + int(dy * sc)
            for row in range(ht):
                hw = max(1, int(wt * (row + 1) / float(ht)))
                col = AP["moss_void"] if row > ht - 4 else (AP["green_dark"] if row > 3 else AP["blue_mid"])
                hline(bg, tx - hw, tx + hw + 1, y_top + row, col)
                if row < 3:
                    hline(bg, tx - hw, tx + hw + 1, y_top + row, AP["steel_hi"])

    for px_t, py_t, sc in [
        (24, 248, 1.0), (312, 244, 1.05), (308, 134, 0.95),
        (26, 136, 1.0), (22, 34, 1.05), (310, 32, 0.95),
    ]:
        draw_pine(px_t, py_t, sc)

    # Warm glowing roadside trail lanterns (properly alpha-composited warm amber halos!)
    glow_layer = new_img(VIEW_W, H)
    for lx, ly in [(74, 204), (266, 128), (68, 56)]:
        ellipse(glow_layer, lx, ly - 6, 20, 20, (222, 158, 65, 34))
        ellipse(glow_layer, lx, ly - 6, 11, 11, (232, 193, 112, 62))
    blit(bg, glow_layer, 0, 0)
    for lx, ly in [(74, 204), (266, 128), (68, 56)]:
        vline(bg, lx, ly - 10, ly + 8, AP["black"])
        vline(bg, lx + 1, ly - 10, ly + 8, AP["slate_mid"])
        rect(bg, lx - 3, ly - 12, lx + 4, ly - 4, AP["black"])
        rect(bg, lx - 2, ly - 11, lx + 3, ly - 5, AP["orange"])
        rect(bg, lx - 1, ly - 10, lx + 2, ly - 6, AP["gold_hi"])

    # Gentle crisp falling snow dots (1px & 2px)
    snow_pts = [(56, 32), (144, 18), (242, 42), (282, 86), (48, 118), (192, 92), (82, 168), (268, 212), (148, 244), (58, 272)]
    for sx, sy in snow_pts:
        rect(bg, sx, sy, sx + 2, sy + 2, AP["silver"])

    frame_box(bg, VIEW_W - 126, H - 23, VIEW_W - 12, H - 7, AP["blue_lt"], AP["bg_deep"])
    draw_text(bg, VIEW_W - 69, H - 20, "ACT I: OUTSKIRTS", 16, "#a4dddb", align="center")
    return bg


# ==============================================================================
# FOREGROUND: SPACIOUS VERTICAL SCROLL PATH + RIVAL MEDALLIONS + RIGHT SIDEBAR
# ==============================================================================

def draw_winding_path(img, nodes, active_idx, light_bg=False):
    """Draw a bold, clean dashed stone/gold progression path between the visible vertical-scroll nodes."""
    for i in range(len(nodes) - 1):
        x0, y0 = nodes[i]["x"], nodes[i]["y"]
        x1, y1 = nodes[i + 1]["x"], nodes[i + 1]["y"]
        cleared = i < active_idx
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(4, int(dist // 11))
        for s in range(1, steps):
            t = s / float(steps)
            # Gentle S-curve bow between points
            bow = math.sin(t * math.pi) * (10 if i % 2 == 0 else -10)
            px_c = int(round(x0 + (x1 - x0) * t + bow))
            py_c = int(round(y0 + (y1 - y0) * t))
            if cleared:
                rect(img, px_c - 3, py_c - 3, px_c + 4, py_c + 4, AP["black"])
                rect(img, px_c - 2, py_c - 2, px_c + 3, py_c + 3, AP["gold_mid"])
                rect(img, px_c - 1, py_c - 1, px_c + 2, py_c + 1, AP["gold_hi"])
            else:
                border = AP["brown_dark"] if light_bg else AP["black"]
                fill = AP["tan_dark"] if light_bg else AP["slate_mid"]
                rect(img, px_c - 3, py_c - 3, px_c + 4, py_c + 4, border)
                rect(img, px_c - 2, py_c - 2, px_c + 3, py_c + 3, fill)


def draw_stage_node(img, node, portraits_small, sprites, light_bg=False):
    """Draw a large, crisp rival medallion node (44x44) with portrait, stage number, name plate & state."""
    cx, cy = node["x"], node["y"]
    state = node["state"]   # "cleared", "active", "locked"
    is_boss = node.get("boss", False)
    size = 46 if is_boss else 42
    half = size // 2
    x0, y0 = cx - half, cy - half
    x1, y1 = x0 + size, y0 + size

    # Subtle grounded drop shadow
    rect(img, x0 + 3, y0 + 3, x1 + 3, y1 + 3, (9, 10, 20, 150))

    if state == "active":
        # Outer glowing golden selection halo (pulsing target!)
        frame_box(img, x0 - 4, y0 - 4, x1 + 4, y1 + 4, AP["gold_hi"], None, thickness=2)
        frame_box(img, x0 - 2, y0 - 2, x1 + 2, y1 + 2, AP["black"], None, thickness=2)
        border = AP["gold_mid"]
        bg_col = AP["blue_dark"]
    elif state == "cleared":
        frame_box(img, x0 - 1, y0 - 1, x1 + 1, y1 + 1, AP["black"], None, thickness=1)
        border = AP["green_lt"]
        bg_col = AP["moss_void"]
    else:
        frame_box(img, x0 - 1, y0 - 1, x1 + 1, y1 + 1, AP["black"], None, thickness=1)
        border = AP["red_mid"] if is_boss else AP["slate_mid"]
        bg_col = AP["burg_void"] if is_boss else AP["bg_deep"]

    frame_box(img, x0, y0, x1, y1, border, bg_col, thickness=2)

    # Rival Portrait inside medallion!
    p = portraits_small[node["portrait"]].copy()
    if state == "locked":
        # Dim locked upcoming boss/rival subtly so active node pops!
        p_dim = p.copy()
        m = p_dim[..., 3] > 0
        p_dim[m, :3] = (p_dim[m, :3].astype(np.float32) * 0.65).astype(np.uint8)
        p = p_dim
    blit(img, p, cx - p.shape[1] // 2, y1 - 2 - p.shape[0])

    # Stage number pill at top-left corner of medallion
    num_w = 18 if node["stage"] >= 10 else 14
    frame_box(img, x0 - 4, y0 - 4, x0 - 4 + num_w, y0 + 10, AP["black"], AP["gold_mid"] if state == "active" else (AP["green_mid"] if state == "cleared" else AP["burg_dark"]))
    draw_text(img, x0 - 4 + num_w // 2, y0 - 3, str(node["stage"]), 16, "#090a14" if state == "active" else "#ebede9", shadow=None, align="center")

    # Status badge at top-right corner (real Mines Leader lantern for cleared, boss crown for boss!)
    if state == "cleared":
        frame_box(img, x1 - 11, y0 - 5, x1 + 4, y0 + 11, AP["black"], AP["green_dark"])
        blit(img, sprites["lantern"], x1 - 8, y0 - 3)
    elif is_boss:
        frame_box(img, x1 - 11, y0 - 5, x1 + 5, y0 + 9, AP["black"], AP["crimson"])
        draw_crown_pixel(img, x1 - 3, y0 + 2)

    # Clean Nameplate directly below the medallion (high contrast on both light parchment and dark bg!)
    name_surf = render_text(node["name"], 16, "#e8c170" if state == "active" else "#ebede9", "#090a14")
    nw = max(44, name_surf.shape[1] + 10)
    nx0, ny0 = cx - nw // 2, y1 + 2
    frame_box(img, nx0, ny0, nx0 + nw, ny0 + 13, AP["gold_mid"] if state == "active" else AP["slate_mid"], AP["bg_deep"])
    blit(img, name_surf, cx - name_surf.shape[1] // 2, ny0 + 1)

    # Pack milestone floating badge to the side if this stage grants a Card Pack!
    if node.get("pack", False):
        side = 1 if cx < VIEW_W // 2 else -1
        bx = cx + side * 60
        by = cy
        # Connector dotted bar
        hline(img, min(cx + side * (half + 2), bx - side * 28), max(cx + side * (half + 2), bx - side * 28), by, AP["gold_mid"] if state != "locked" else AP["slate_mid"])
        draw_pack_badge(img, bx, by, sprites, claimed=(state == "cleared"))


def draw_scroll_chrome(img):
    """Top soft vignette + clean non-overlapping scroll-up pill at top-left showing stages 5..15 continue upward."""
    for dy in range(16):
        a = int(150 * (1.0 - dy / 16.0))
        overlay = new_img(VIEW_W, 1, (9, 10, 20, a))
        blit(img, overlay, 0, dy)
    # Clean compact scroll-up cue tucked neatly in top-left open space (zero overlap with Gorn or Pack!)
    bx0, by0, bx1, by1 = 20, 6, 134, 21
    frame_box(img, bx0, by0, bx1, by1, AP["gold_mid"], AP["bg_deep"])
    for r in range(4):
        hline(img, bx0 + 10 - r, bx0 + 11 + r, by0 + 5 + r, AP["gold_hi"])
    draw_text(img, bx0 + 20, by0 + 2, "MORE UP (5-15)", 16, "#e8c170")


def draw_right_battle_sidebar(img, portraits_large, sprites, active_stage=3):
    """
    Right Pinned Sidebar (x=336..512, 176x288) in Mines Leader's authentic Menu_Play.png / layout.webp style!
    - Left edge (x=341..353): Full 15-Stage Vertical Tower Progress Bar & Scroll Viewport Bracket (Stages 1..4)!
    - Main column (x=358..506): Selected Stage Battle Info (Stage 3/15, Portrait, Name, Role, Enemy HP,
      3 REAL Game Card Icons from client/Assets/Art/Cards/Icons/, Reward preview, PLAY button).
    """
    sx0, sx1 = SIDE_X, W
    rect(img, sx0, 0, sx1, H, AP["black"])
    rect(img, sx0 + 2, 2, sx1 - 2, H - 2, AP["navy_dark"])
    vline(img, sx0 + 1, 0, H, AP["slate_mid"])
    vline(img, sx0 + 2, 0, H, AP["black"])

    # --- 1. 15-STAGE VERTICAL TOWER TRACKER + SCROLL BRACKET (x=342..354) ---
    tx = sx0 + 11
    ty_top, ty_bot = 20, H - 18
    vline(img, tx, ty_top, ty_bot, AP["slate_dark"])
    vline(img, tx + 1, ty_top, ty_bot, AP["slate_dark"])
    # Highlight viewport window covering Stages 1..4 at the bottom of the 15-stage tower!
    def stage_y(s):
        return int(round(ty_bot - (s - 1) / 14.0 * (ty_bot - ty_top)))

    vp_y1 = stage_y(1) + 6
    vp_y0 = stage_y(4) - 8
    vp_tint = new_img(12, vp_y1 - vp_y0, (222, 158, 65, 42))
    blit(img, vp_tint, tx - 5, vp_y0)
    frame_box(img, tx - 5, vp_y0, tx + 7, vp_y1, AP["gold_hi"], None, thickness=1)

    for s in range(1, 16):
        sy = stage_y(s)
        is_boss = s in (5, 10, 15)
        r = 3 if is_boss else 2
        if s < active_stage:
            col = AP["green_lt"]
        elif s == active_stage:
            col = AP["gold_hi"]
        elif is_boss:
            col = AP["red_mid"] if s < 15 else AP["violet_hi"]
        else:
            col = AP["slate_mid"]
        rect(img, tx - r, sy - r, tx + r + 1, sy + r + 1, AP["black"])
        rect(img, tx - r + 1, sy - r + 1, tx + r, sy + r, col)

    # --- 2. SELECTED RIVAL & BATTLE INFO PANEL (x=360..505) ---
    px0, px1 = sx0 + 24, sx1 - 7
    pw = px1 - px0  # 145px

    # Header Plaque: "STAGE 3/15" + "ACT I"
    frame_box(img, px0, 7, px1, 25, AP["gold_mid"], AP["bg_deep"])
    hline(img, px0 + 1, px1 - 1, 8, AP["gold_hi"])
    draw_text(img, px0 + 6, 10, "STAGE 3/15", 16, "#e8c170")
    draw_text(img, px1 - 6, 10, "ACT I", 16, "#819796", align="right")

    # Rival Portrait Card (clean Menu_Play.png framed style + moss corner accent!)
    port_x0, port_y0, port_x1, port_y1 = px0, 31, px1, 126
    frame_box(img, port_x0, port_y0, port_x1, port_y1, AP["gold_mid"], AP["bg_deep"], thickness=2)
    # Inner portrait backdrop (deep slate-blue vignette)
    rect(img, port_x0 + 3, port_y0 + 3, port_x1 - 3, port_y1 - 22, AP["blue_dark"])
    rect(img, port_x0 + 6, port_y0 + 6, port_x1 - 6, port_y1 - 22, AP["navy_mid"])
    # Crisp 68x68 Wulf portrait centered!
    wulf_big = portraits_large["wulf"]
    blit(img, wulf_big, (port_x0 + port_x1) // 2 - wulf_big.shape[1] // 2, port_y1 - 22 - wulf_big.shape[0])
    # Name & Archetype strip at bottom of portrait card
    rect(img, port_x0 + 2, port_y1 - 21, port_x1 - 2, port_y1 - 2, AP["bg_deep"])
    hline(img, port_x0 + 2, port_x1 - 2, port_y1 - 21, AP["gold_mid"])
    draw_text(img, (port_x0 + port_x1) // 2, port_y1 - 18, "RANGER WULF", 16, "#ebede9", align="center")
    # Tiny moss accent on top-right corner of portrait card (signature Mines Leader touch!)
    draw_moss_cluster(img, port_x1 - 1, port_y0 - 2, flip=True)

    # Battle Stats Block: HP Hearts + Style Tag
    st_y0, st_y1 = 132, 160
    frame_box(img, px0, st_y0, px1, st_y1, AP["slate_mid"], AP["bg_deep"])
    draw_text(img, px0 + 6, st_y0 + 4, "HP", 16, "#a8b5b2")
    for h_i in range(3):
        draw_heart_crisp(img, px0 + 34 + h_i * 16, st_y0 + 10, filled=True)
    draw_text(img, px1 - 6, st_y0 + 4, "SCOUT", 16, "#73bed3", align="right")
    draw_text(img, px0 + 6, st_y0 + 16, "FAST BOARD REVEAL", 16, "#819796")

    # Key Deck Cards Block: 3 REAL Mines Leader Card Icons!
    cd_y0, cd_y1 = 166, 214
    frame_box(img, px0, cd_y0, px1, cd_y1, AP["slate_mid"], AP["bg_deep"])
    draw_text(img, px0 + 6, cd_y0 + 3, "KEY CARDS", 16, "#a8b5b2")
    card_icons = ["Trebuchet", "Adrenaline", "Shield"]
    slot_w, slot_h = 40, 28
    gap = 5
    start_x = px0 + (pw - (3 * slot_w + 2 * gap)) // 2
    for idx, cname in enumerate(card_icons):
        sx = start_x + idx * (slot_w + gap)
        sy = cd_y0 + 16
        frame_box(img, sx, sy, sx + slot_w, sy + slot_h, AP["amber_dark"], AP["navy_dark"])
        ic = sprites[f"icon_{cname}"]
        # Fit crisp inside 34x22 inner box
        ih, iw, _ = ic.shape
        if iw > 34 or ih > 22:
            sc = min(34.0 / iw, 22.0 / ih)
            ic = block_medoid_downsample(ic, max(1, int(round(iw * sc))), max(1, int(round(ih * sc))))
        blit(img, ic, sx + (slot_w - ic.shape[1]) // 2, sy + (slot_h - ic.shape[0]) // 2)

    # Next Milestone / Reward Strip
    rw_y0, rw_y1 = 220, 244
    frame_box(img, px0, rw_y0, px1, rw_y1, AP["slate_mid"], AP["navy_mid"])
    draw_text(img, px0 + 6, rw_y0 + 6, "WIN: UNLOCK #4", 16, "#e8c170")
    cb_tiny = block_medoid_downsample(sprites["card_back_red"], 12, 16)
    blit(img, cb_tiny, px1 - 18, rw_y0 + 4)

    # Big Crisp Green FIGHT / PLAY Button (Menu_Play style, integer 2x pixel font = zero distortion!)
    bt_y0, bt_y1 = 250, 281
    rect(img, px0 + 2, bt_y0 + 2, px1 + 2, bt_y1 + 2, AP["black"])
    frame_box(img, px0, bt_y0, px1, bt_y1, AP["green_hi"], AP["green_mid"], thickness=1)
    rect(img, px0 + 1, bt_y1 - 5, px1 - 1, bt_y1 - 1, AP["green_dark"])
    hline(img, px0 + 1, px1 - 1, bt_y0 + 1, AP["lime_pale"])
    # Crisp 2x integer pixel-scaled FIGHT label (32pt = exact 2x of m5x7 native 16pt!)
    draw_text(img, (px0 + px1) // 2 + 6, bt_y0 + 5, "FIGHT", 32, "#ebede9", "#090a14", align="center")
    # Small gold play arrow left of FIGHT
    ax, ay = (px0 + px1) // 2 - 36, (bt_y0 + bt_y1) // 2 - 1
    for r in range(-5, 6):
        hline(img, ax, ax + max(1, 6 - abs(r)), ay + r, AP["gold_hi"])


def compose_variant(bg_fn, sprites, portraits_small, portraits_large, light_bg=False):
    frame = new_img(W, H, AP["black"])
    bg = bg_fn(sprites)

    # Visible window of the vertical 15-stage scroll:
    # Bottom of tower (Stages 1, 2, 3 clearly visible + Stage 4 Boss-preview peeking in at the top!)
    # Notice: plenty of breathing room (~75-85px between nodes!), ZERO cramming 15 stages in 1 screen!
    nodes = [
        {"stage": 1, "name": "BRUNO", "portrait": "bruno", "x": 106, "y": 240, "state": "cleared", "pack": False},
        {"stage": 2, "name": "LUCA",  "portrait": "luca",  "x": 224, "y": 178, "state": "cleared", "pack": True},
        {"stage": 3, "name": "WULF",  "portrait": "wulf",  "x": 108, "y": 114, "state": "active",  "pack": False},
        {"stage": 4, "name": "GORN",  "portrait": "gorn",  "x": 224, "y": 46,  "state": "locked",  "pack": True, "boss": True},
    ]

    draw_winding_path(bg, nodes, active_idx=2, light_bg=light_bg)
    for node in nodes:
        draw_stage_node(bg, node, portraits_small, sprites, light_bg=light_bg)
    draw_scroll_chrome(bg)

    frame[0:H, 0:VIEW_W] = bg
    draw_right_battle_sidebar(frame, portraits_large, sprites, active_stage=3)
    return frame


def main():
    sprites = load_game_sprites()
    portraits_small, portraits_large = extract_rival_portraits()

    variants = [
        ("A_native_slate_moss",   bg_theme_A_native_slate,        False),
        ("B_tournament_scroll",   bg_theme_B_parchment_scroll,    True),
        ("C_tavern_carpet_floor", bg_theme_C_tavern_carpet,       False),
        ("D_snowy_lantern_trail", bg_theme_D_snowy_lantern_trail, False),
    ]

    for name, fn, is_light in variants:
        native = compose_variant(fn, sprites, portraits_small, portraits_large, light_bg=is_light)
        # Save crisp 2x nearest-neighbor (1024x576) — razor sharp native 512x288 pixel art!
        up2 = scale_nn(native, 2)
        out_path = os.path.join(OUT_DIR, f"{name}.png")
        save_png(out_path, up2)
        print("Saved:", out_path)


if __name__ == "__main__":
    main()
