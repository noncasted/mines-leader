#!/usr/bin/env python3
"""
Iteration 3 — Full 15-Stage 3-Act Vertical-Scroll Campaign Map (Theme A — Native Mines Leader Style).
Native 512x288 resolution, Apollo-47 palette, real Menu_Backgrounds diamond tiles for all 3 acts:
- Act I  (Stages 1-5):  bg_tile_green  + dark timber rails, brass rivets, hanging green moss
- Act II (Stages 6-10): bg_tile_burg   + mahogany/bronze rails, warm glowing iron lanterns
- Act III(Stages 11-15):bg_tile_violet + obsidian/iron rails, hanging chains, violet seal runes

Outputs (exported 2x nearest-neighbor to 1024x576):
1. A1_act1_tavern_hall.png      — Act I viewport (Stages 1-4, active Stage 3 Ranger Wulf)
2. A2_act2_upper_hall.png       — Act I->II Cutscene II divider + Act II (inspecting Stage 7 Spark Vex)
3. A3_act3_cursed_sanctum.png   — Act III summit (Stages 12-15, inspecting Final Boss Stage 15 Innkeeper)
4. A4_full_scroll_1_to_15.mp4   — Smooth bottom-to-top animated scroll from Stage 1 to Stage 15
5. A4_full_scroll_1_to_15.gif   — Palette-optimized crisp pixel-art GIF of the scroll
"""

import math
import os
import subprocess
import sys
import numpy as np

W, H = 512, 288
VIEW_W = 336   # Left scrollable 3-act tower viewport (336x288)
SIDE_X = 336   # Right pinned 15-stage vertical rail + Battle Info sidebar (176x288)
TOWER_H = 1480 # Full 15-stage 3-act vertical tower height (336x1480)

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/campaign_tower_v3"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"
SCR_REF = os.path.join(ART_DIR, "scratch/ref_menu")
FONT_M5X7 = "/projects/mines-leader/client/Assets/Art/Fonts/m5x7.ttf"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"

sys.path.insert(0, SLICE_DIR)
from pipeline_processor import load_rgba_via_magick, save_png, chroma_key_magenta, block_medoid_downsample

os.makedirs(OUT_DIR, exist_ok=True)

# Real Mines Leader Apollo-47 Palette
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

# Act boundary Y coordinates in tower space (y=0 top, y=1480 bottom)
ACT3_END_Y = 472   # Act III: y = 0..472
DIV23_Y0, DIV23_Y1 = 472, 532   # Act II -> III Cutscene III divider
ACT2_END_Y = 948   # Act II:  y = 532..948
DIV12_Y0, DIV12_Y1 = 948, 1008  # Act I -> II Cutscene II divider
# Act I:  y = 1008..1480

# Full 15-Stage Roster (synced with campaign_15_rivals.md)
STAGES = [
    # ACT I — Tavern Hall (Stages 1..5)
    {
        "stage": 1, "act": 1, "key": "bruno", "short": "BRUNO", "full": "BRUNO SIMPLE",
        "role": "BRAWLER", "role_col": "#a8ca58", "hint": "STEADY SAFE OPENS",
        "hp": 3, "cards": ["Adrenaline", "Focus", "Shield"],
        "pack": False, "boss": False, "reward": "WIN: UNLOCK #2",
        "x": 110, "y": 1372, "state": "cleared",
    },
    {
        "stage": 2, "act": 1, "key": "luca", "short": "LUCA", "full": "LUCA CHEAT",
        "role": "GAMBLER", "role_col": "#e8c170", "hint": "LUCKY COIN TRICKS",
        "hp": 3, "cards": ["CoinToss", "MysticDraw", "FortuneCookie"],
        "pack": True, "boss": False, "reward": "WIN: +1 CARD PACK",
        "x": 224, "y": 1296, "state": "cleared",
    },
    {
        "stage": 3, "act": 1, "key": "wulf", "short": "WULF", "full": "RANGER WULF",
        "role": "SCOUT", "role_col": "#73bed3", "hint": "FAST BOARD REVEAL",
        "hp": 3, "cards": ["MinefieldScout", "Sonar", "Trebuchet"],
        "pack": False, "boss": False, "reward": "WIN: UNLOCK #4",
        "x": 110, "y": 1220, "state": "active",
    },
    {
        "stage": 4, "act": 1, "key": "gryz", "short": "GRYZ", "full": "JUNKMAN GRYZ",
        "role": "SCAVENGER", "role_col": "#da863e", "hint": "RECYCLES PLAYED CARDS",
        "hp": 3, "cards": ["Scavenger", "Recycler", "Shield"],
        "pack": True, "boss": False, "reward": "WIN: +1 CARD PACK",
        "x": 224, "y": 1144, "state": "locked",
    },
    {
        "stage": 5, "act": 1, "key": "gorn", "short": "GORN", "full": "SMITH GORN",
        "role": "ACT I BOSS", "role_col": "#cf573c", "hint": "HEAVY SIEGE BLASTS",
        "hp": 4, "cards": ["Trebuchet", "Excavator", "Shield"],
        "pack": False, "boss": True, "reward": "WIN: CUTSCENE + ACT II",
        "x": 168, "y": 1062, "state": "locked",
    },

    # ACT II — Upper Hall (Stages 6..10)
    {
        "stage": 6, "act": 2, "key": "mara", "short": "MARA", "full": "HERBALIST MARA",
        "role": "ALCHEMIST", "role_col": "#75a743", "hint": "SMOKE CLOUD & HEAL",
        "hp": 3, "cards": ["Smoke", "ChaosFog", "Medic"],
        "pack": False, "boss": False, "reward": "WIN: UNLOCK #7",
        "x": 224, "y": 896, "state": "locked",
    },
    {
        "stage": 7, "act": 2, "key": "vex", "short": "VEX", "full": "SPARK VEX",
        "role": "LIGHTNING", "role_col": "#73bed3", "hint": "ZAP BURST & BLACKOUT",
        "hp": 3, "cards": ["ZipZap", "Overclock", "Blackout"],
        "pack": True, "boss": False, "reward": "WIN: +1 CARD PACK",
        "x": 110, "y": 820, "state": "locked",
    },
    {
        "stage": 8, "act": 2, "key": "widow", "short": "WIDOW", "full": "FROST WIDOW",
        "role": "FROST", "role_col": "#a4dddb", "hint": "FREEZES BOARD CELLS",
        "hp": 3, "cards": ["Frost", "ThermalVision", "Lockdown"],
        "pack": False, "boss": False, "reward": "WIN: UNLOCK #9",
        "x": 224, "y": 744, "state": "locked",
    },
    {
        "stage": 9, "act": 2, "key": "vesper", "short": "VESPER", "full": "SHADOW VESPER",
        "role": "THIEF", "role_col": "#c65197", "hint": "STEALS & RIGS HAND",
        "hp": 3, "cards": ["CardThief", "SabotageDeck", "OpponentFlagReshuffle"],
        "pack": True, "boss": False, "reward": "WIN: +1 CARD PACK",
        "x": 110, "y": 668, "state": "locked",
    },
    {
        "stage": 10, "act": 2, "key": "kald", "short": "KALD", "full": "JUDGE KALD",
        "role": "ACT II BOSS", "role_col": "#cf573c", "hint": "TAXES & LOCKS PLAYS",
        "hp": 4, "cards": ["Embargo", "Lockdown", "Siphon"],
        "pack": False, "boss": True, "reward": "WIN: TWIST + ACT III",
        "x": 168, "y": 586, "state": "locked",
    },

    # ACT III — Cursed Sanctum (Stages 11..15)
    {
        "stage": 11, "act": 3, "key": "zola", "short": "ZOLA", "full": "SAPPER ZOLA",
        "role": "BOMBER", "role_col": "#da863e", "hint": "CARPET MINE BARRAGE",
        "hp": 4, "cards": ["CarpetBomb", "MineCluster", "OpponentBomb"],
        "pack": False, "boss": False, "reward": "WIN: UNLOCK #12",
        "x": 224, "y": 420, "state": "locked",
    },
    {
        "stage": 12, "act": 3, "key": "mort", "short": "MORT", "full": "DIGGER MORT",
        "role": "NECRO", "role_col": "#a8ca58", "hint": "BLOOD PACT & REVIVE",
        "hp": 4, "cards": ["Gravedigger", "BloodPact", "SoulLink"],
        "pack": True, "boss": False, "reward": "WIN: +1 CARD PACK",
        "x": 110, "y": 344, "state": "locked",
    },
    {
        "stage": 13, "act": 3, "key": "orin", "short": "ORIN", "full": "WEAVER ORIN",
        "role": "ASTRAL", "role_col": "#e8c170", "hint": "RIFTS & CHAIN CHAOS",
        "hp": 4, "cards": ["DimensionRift", "ChainReaction", "ChaosDiamond"],
        "pack": False, "boss": False, "reward": "WIN: UNLOCK #14",
        "x": 224, "y": 268, "state": "locked",
    },
    {
        "stage": 14, "act": 3, "key": "mirror", "short": "MIRROR", "full": "YOUR MIRROR",
        "role": "DOPPEL", "role_col": "#c65197", "hint": "COPIES YOUR DECK",
        "hp": 4, "cards": ["MirrorMatch", "HandScramble", "CardThief"],
        "pack": True, "boss": False, "reward": "WIN: +1 CARD PACK",
        "x": 110, "y": 192, "state": "locked",
    },
    {
        "stage": 15, "act": 3, "key": "innkeeper", "short": "INNKEEPER", "full": "THE INNKEEPER",
        "role": "FINAL BOSS", "role_col": "#c65197", "hint": "CURSED TAVERN MASTER",
        "hp": 5, "cards": ["ChainReaction", "DimensionRift", "SoulLink"],
        "pack": False, "boss": True, "final": True, "reward": "WIN: CURSED CUP!",
        "x": 168, "y": 108, "state": "locked",
    },
]


# ==============================================================================
# LOW-LEVEL PIXEL DRAWING HELPERS
# ==============================================================================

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
    dh, dw, _ = dst.shape
    sh, sw, _ = src.shape
    sx0, sy0 = max(0, -dx), max(0, -dy)
    sx1, sy1 = min(sw, dw - dx), min(sh, dh - dy)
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
    key = (text, pointsize, color, shadow)
    if key in _TEXT_CACHE:
        return _TEXT_CACHE[key]
    tmp = os.path.join(SCR_REF, "_tmp_txt_v3.png")
    cmd = [
        "magick", "-background", "none", "-fill", color,
        "-font", FONT_M5X7, "-pointsize", str(pointsize), "+antialias",
        f"label:{text}", f"PNG32:{tmp}",
    ]
    subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fg = load_rgba_via_magick(tmp)
    fg[..., 3] = np.where(fg[..., 3] >= 128, 255, 0).astype(np.uint8)
    fg = trim_alpha(fg, pad=0)
    if shadow:
        sr, sg, sb = int(shadow[1:3], 16), int(shadow[3:5], 16), int(shadow[5:7], 16)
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


def chroma_key_cyan(rgba, tol_cyan=72.0):
    """Remove solid neon cyan (#00FFFF) background cleanly + defringe cyan spill."""
    out = rgba.copy()
    r = out[..., 0].astype(np.float32)
    g = out[..., 1].astype(np.float32)
    b = out[..., 2].astype(np.float32)

    cyan_score = np.minimum(g, b) - r
    dist_cyan = np.sqrt(r ** 2 + (255.0 - g) ** 2 + (255.0 - b) ** 2)

    bg_mask = (dist_cyan < 130.0) | ((cyan_score > tol_cyan) & (r < 115.0))
    out[bg_mask, 3] = 0

    spill = (~bg_mask) & (cyan_score > 18.0) & (g > 100.0) & (b > 100.0)
    if np.any(spill):
        avg_gb = (g[spill] + b[spill]) * 0.5
        excess = np.maximum(0.0, avg_gb - r[spill] - 12.0)
        out[..., 1][spill] = np.clip(g[spill] - excess * 0.75, 0, 255).astype(np.uint8)
        out[..., 2][spill] = np.clip(b[spill] - excess * 0.75, 0, 255).astype(np.uint8)
    return out


def find_quarter_splits(cut_rgba):
    """Find exact clean empty-column X splits near 25%, 50%, 75% of a 4-bust spritesheet."""
    h, w, _ = cut_rgba.shape
    col_counts = (cut_rgba[..., 3] > 128).sum(axis=0)
    splits = [0]
    for frac in (0.25, 0.50, 0.75):
        lo = int(w * (frac - 0.08))
        hi = int(w * (frac + 0.08))
        seg = col_counts[lo:hi]
        # Pick midpoint of the widest zero-count (or minimum-count) gap
        min_v = seg.min()
        zeros = np.where(seg <= min_v + 2)[0]
        mid = lo + int(round(zeros.mean())) if len(zeros) > 0 else int(w * frac)
        splits.append(mid)
    splits.append(w)
    return splits


def extract_all_portraits():
    """Extract all 15 rivals + Uncle Mentor from the 4 spritesheets into crisp 28x28, 36x36, 44x44 & 68x68 busts."""
    sheets = [
        ("tavern_opponents_chunky_spritesheet_1798018419694.jpg", "magenta", ["bruno", "luca", "wulf", "gorn"]),
        ("character_portraits_spritesheet_v2_1798092558782.jpg",  "magenta", ["gryz", "mara", "vex", "widow"]),
        ("medieval_portraits_sheet_v3_1798092575631.jpg",         "magenta", ["vesper", "kald", "zola", "mort"]),
        ("medieval_character_busts_spritesheet_clean_1798092525453.jpg", "cyan", ["orin", "mirror", "innkeeper", "mentor"]),
    ]
    sizes = [26, 36, 44, 68]
    portraits = {sz: {} for sz in sizes}

    for fname, key_type, names in sheets:
        raw = load_rgba_via_magick(os.path.join(ART_DIR, fname))
        cut_full = chroma_key_magenta(raw, tol_pink=76.0) if key_type == "magenta" else chroma_key_cyan(raw, tol_cyan=72.0)
        splits = find_quarter_splits(cut_full)
        for i, name in enumerate(names):
            cell = cut_full[:, splits[i]:splits[i + 1]].copy()
            trimmed = trim_alpha(cell, pad=1)
            th, tw, _ = trimmed.shape
            for sz in sizes:
                sc = min(sz / float(tw), sz / float(th))
                nw = max(1, int(round(tw * sc)))
                nh = max(1, int(round(th * sc)))
                ds = block_medoid_downsample(trimmed, nw, nh)
                ds = map_to_apollo(ds)
                canvas = new_img(sz, sz)
                ox = (sz - nw) // 2
                oy = sz - nh  # bottom-aligned bust!
                blit(canvas, ds, ox, oy)
                portraits[sz][name] = canvas
    return portraits


def load_game_sprites():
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
        "lantern":        cells[499:510, 3:12].copy(),
        "crown_red":      cells[485:492, 35:44].copy(),
        "flag_menu":      mp[325:352, 39:58].copy(),
    }

    # Load every card icon referenced in STAGES
    needed_icons = sorted({c for st in STAGES for c in st["cards"]})
    for icon in needed_icons:
        p = os.path.join(SCR_REF, "icons", f"{icon}.png")
        ic = load_rgba_via_magick(p)
        sprites[f"icon_{icon}"] = trim_alpha(ic, pad=0)
    return sprites


# ==============================================================================
# PIXEL PROPS & EMBLEMS
# ==============================================================================

def draw_moss_cluster(img, x, y, flip=False):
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


def draw_wall_lantern(img, glow_layer, x, y, on_right=False):
    """Mounted iron tavern wall lantern with warm amber halo (Act II rails)."""
    bx = x - 8 if on_right else x + 8
    # Iron bracket from rail
    hline(img, min(x, bx), max(x, bx) + 1, y - 4, AP["black"])
    hline(img, min(x, bx), max(x, bx) + 1, y - 3, AP["slate_mid"])
    # Lantern housing
    rect(img, bx - 4, y - 2, bx + 5, y + 8, AP["black"])
    rect(img, bx - 3, y - 1, bx + 4, y + 7, AP["amber_dark"])
    rect(img, bx - 2, y, bx + 3, y + 6, AP["orange"])
    rect(img, bx - 1, y + 1, bx + 2, y + 4, AP["gold_hi"])
    hline(img, bx - 4, bx + 5, y - 3, AP["slate_mid"])
    hline(img, bx - 3, bx + 4, y + 8, AP["slate_dark"])
    # Warm composited halo on separate transparent layer
    ellipse(glow_layer, bx, y + 3, 24, 24, (222, 158, 65, 28))
    ellipse(glow_layer, bx, y + 3, 13, 13, (232, 193, 112, 48))


def draw_cursed_chain(img, x, y0, length):
    """Hanging iron chain links along Act III obsidian rails."""
    for dy in range(0, length, 6):
        cy = y0 + dy
        if (dy // 6) % 2 == 0:
            rect(img, x - 2, cy, x + 3, cy + 5, AP["black"])
            rect(img, x - 1, cy + 1, x + 2, cy + 4, AP["slate_mid"])
            rect(img, x, cy + 2, x + 1, cy + 3, AP["bg_deep"])
        else:
            rect(img, x - 1, cy, x + 2, cy + 5, AP["black"])
            rect(img, x, cy + 1, x + 1, cy + 4, AP["steel"])


def draw_violet_rune(img, glow_layer, cx, cy):
    """Small glowing violet arcane seal rune etched onto Act III rails/walls."""
    ellipse(glow_layer, cx, cy, 14, 14, (162, 62, 140, 34))
    ellipse(glow_layer, cx, cy, 7, 7, (198, 81, 151, 56))
    # Tiny pixel diamond rune
    for d in range(4):
        rect(img, cx - d, cy - 3 + d, cx - d + 1, cy - 2 + d, AP["pink"])
        rect(img, cx + d, cy - 3 + d, cx + d + 1, cy - 2 + d, AP["pink"])
        rect(img, cx - d, cy + 3 - d, cx - d + 1, cy + 4 - d, AP["violet_hi"])
        rect(img, cx + d, cy + 3 - d, cx + d + 1, cy + 4 - d, AP["violet_hi"])
    rect(img, cx, cy - 1, cx + 1, cy + 2, AP["white"])


def draw_heart_crisp(img, cx, cy, filled=True):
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
                px, py = cx - 5 + dx, cy - 5 + dy
                rect(img, px, py + 1, px + 1, py + 2, AP["black"])
                rect(img, px, py, px + 1, py + 1, hi if ch == "H" else base)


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


def draw_padlock_pixel(img, cx, cy):
    pat = [
        "  OOOO  ",
        " O    O ",
        " O    O ",
        "OOOOOOOO",
        "OOOHHOOO",
        "OOOHHOOO",
        "OOOOOOOO",
        " OOOOOO ",
    ]
    for dy, r in enumerate(pat):
        for dx, c in enumerate(r):
            if c != " ":
                rect(img, cx - 4 + dx, cy - 4 + dy, cx - 3 + dx, cy - 3 + dy,
                     AP["black"] if c == "H" else AP["steel_hi"])


def draw_cursed_cup(img, glow_layer, cx, cy):
    """Golden goblet with eerie violet arcane flame for the Finale Summit Crest."""
    ellipse(glow_layer, cx, cy - 2, 24, 18, (162, 62, 140, 42))
    ellipse(glow_layer, cx, cy - 4, 12, 10, (232, 193, 112, 55))
    # Violet flame rising from goblet
    flame = [
        "    P    ",
        "   PPP   ",
        "  PVWVP  ",
        "  PPWPP  ",
        "   PPP   ",
    ]
    for dy, r in enumerate(flame):
        for dx, c in enumerate(r):
            if c != " ":
                col = AP["white"] if c == "W" else (AP["pink"] if c == "P" else AP["violet_hi"])
                rect(img, cx - 4 + dx, cy - 13 + dy, cx - 3 + dx, cy - 12 + dy, col)
    # Golden chalice silhouette
    cup = [
        " GGGGGGGGG ",
        "OGHHHHHHGGO",
        "OGGGGGGGGGO",
        "  GGGGGGG  ",
        "   GGGGG   ",
        "    GGG    ",
        "    GGG    ",
        "  GGGGGGG  ",
        " GGGGGGGGG ",
    ]
    for dy, r in enumerate(cup):
        for dx, c in enumerate(r):
            if c != " ":
                col = AP["gold_hi"] if c == "H" else (AP["amber_dark"] if c == "O" else AP["gold_mid"])
                rect(img, cx - 5 + dx, cy - 8 + dy, cx - 4 + dx, cy - 7 + dy, col)


def draw_pack_badge(img, cx, cy, sprites, claimed=False):
    w, h = 56, 28
    x0, y0 = cx - w // 2, cy - h // 2
    border = AP["green_lt"] if claimed else AP["gold_mid"]
    fill = AP["moss_void"] if claimed else AP["navy_dark"]
    sh = new_img(w, h, (9, 10, 20, 140))
    blit(img, sh, x0 + 2, y0 + 2)
    frame_box(img, x0, y0, x0 + w, y0 + h, border, fill, thickness=1)
    cb = block_medoid_downsample(sprites["card_back_grn"] if claimed else sprites["card_back_red"], 16, 22)
    blit(img, cb, x0 + 4, y0 + 3)
    draw_text(img, x0 + 24, y0 + 4, "PACK" if not claimed else "GOT!", 16, "#e8c170" if not claimed else "#a8ca58")
    draw_text(img, x0 + 24, y0 + 15, "+1" if not claimed else "OK", 16, "#ebede9")


# ==============================================================================
# BUILD FULL 3-ACT VERTICAL TOWER CANVAS (336 x 1480)
# ==============================================================================

def build_full_tower(sprites, portraits):
    tower = new_img(VIEW_W, TOWER_H, AP["bg_deep"])
    glow_layer = new_img(VIEW_W, TOWER_H)

    # --- 1. TILE THE 3 NATIVE MINES LEADER DIAMOND TAPESTRIES PER ACT ---
    def fill_region_tile(y_start, y_end, tile):
        th, tw = tile.shape[0], tile.shape[1]
        for y in range(y_start, y_end, th):
            for x in range(0, VIEW_W, tw):
                sub_h = min(th, y_end - y)
                sub_w = min(tw, VIEW_W - x)
                tower[y:y + sub_h, x:x + sub_w] = tile[:sub_h, :sub_w]

    fill_region_tile(0, ACT3_END_Y, sprites["bg_tile_violet"])
    fill_region_tile(DIV23_Y1, ACT2_END_Y, sprites["bg_tile_burg"])
    fill_region_tile(DIV12_Y1, TOWER_H, sprites["bg_tile_green"])

    # --- 2. ACT-THEMED ARCHITECTURAL SIDE RAILS (x=0..12, x=324..336) ---
    # Act I: Dark timber rails + brass rivets + hanging green moss
    for sx, is_r in [(0, False), (VIEW_W - 12, True)]:
        rect(tower, sx, DIV12_Y1, sx + 12, TOWER_H, AP["black"])
        rect(tower, sx + 2, DIV12_Y1, sx + 10, TOWER_H, AP["burg_void"])
        vline(tower, sx + (2 if is_r else 9), DIV12_Y1, TOWER_H, AP["wood_dark"])
    for ry in range(DIV12_Y1 + 22, TOWER_H - 12, 48):
        for rx in (4, VIEW_W - 8):
            rect(tower, rx, ry, rx + 4, ry + 4, AP["amber_dark"])
            rect(tower, rx + 1, ry, rx + 3, ry + 2, AP["gold_hi"])
    for my, is_r in [(1034, False), (1108, True), (1192, False), (1268, True), (1344, False), (1412, True)]:
        draw_moss_cluster(tower, VIEW_W - 12 if is_r else 12, my, flip=is_r)

    # Act II: Deep mahogany & bronze rails + mounted warm glowing wall lanterns
    for sx, is_r in [(0, False), (VIEW_W - 12, True)]:
        rect(tower, sx, DIV23_Y1, sx + 12, ACT2_END_Y, AP["black"])
        rect(tower, sx + 2, DIV23_Y1, sx + 10, ACT2_END_Y, AP["crimson_dk"])
        vline(tower, sx + (2 if is_r else 9), DIV23_Y1, ACT2_END_Y, AP["brown_dark"])
    for ry in range(DIV23_Y1 + 26, ACT2_END_Y - 14, 52):
        for rx in (4, VIEW_W - 8):
            rect(tower, rx, ry, rx + 4, ry + 4, AP["brown_mid"])
            rect(tower, rx + 1, ry, rx + 3, ry + 2, AP["gold_mid"])
    for ly, is_r in [(584, False), (584, True), (702, False), (778, True), (866, False), (912, True)]:
        draw_wall_lantern(tower, glow_layer, VIEW_W - 12 if is_r else 12, ly, on_right=is_r)

    # Act III: Obsidian iron rails + hanging chains + glowing violet runes
    for sx, is_r in [(0, False), (VIEW_W - 12, True)]:
        rect(tower, sx, 0, sx + 12, ACT3_END_Y, AP["black"])
        rect(tower, sx + 2, 0, sx + 10, ACT3_END_Y, AP["plum_dark"])
        vline(tower, sx + (2 if is_r else 9), 0, ACT3_END_Y, AP["violet_dk"])
    for cy_c, is_r, clen in [(18, False, 52), (18, True, 52), (156, True, 44), (242, False, 48), (336, True, 42)]:
        draw_cursed_chain(tower, VIEW_W - 17 if is_r else 17, cy_c, clen)
    for ry, is_r in [(108, False), (108, True), (224, True), (308, False), (398, False), (398, True)]:
        draw_violet_rune(tower, glow_layer, VIEW_W - 22 if is_r else 22, ry)

    # --- 3. ARCHITECTURAL ACT DIVIDERS & CUTSCENE MILESTONES ---
    # Act I -> II Divider (Carved timber/stone floor lintel + Cutscene II Mentor badge)
    rect(tower, 0, DIV12_Y0, VIEW_W, DIV12_Y1, AP["black"])
    rect(tower, 2, DIV12_Y0 + 3, VIEW_W - 2, DIV12_Y1 - 3, AP["burg_void"])
    hline(tower, 2, VIEW_W - 2, DIV12_Y0 + 3, AP["gold_mid"])
    hline(tower, 2, VIEW_W - 2, DIV12_Y0 + 5, AP["brown_dark"])
    hline(tower, 2, VIEW_W - 2, DIV12_Y1 - 4, AP["wood_dark"])
    hline(tower, 2, VIEW_W - 2, DIV12_Y1 - 2, AP["black"])
    # Subtle stone brick rhythm across divider
    for bx in range(16, VIEW_W - 16, 32):
        vline(tower, bx, DIV12_Y0 + 6, DIV12_Y1 - 5, AP["wood_void"])
    # Act II header tag on right, Act I cleared tag on left
    draw_text(tower, 18, DIV12_Y0 + 10, "ACT II", 16, "#e8c170")
    draw_text(tower, 18, DIV12_Y0 + 22, "UPPER", 16, "#da863e")
    draw_text(tower, 18, DIV12_Y0 + 34, "HALL", 16, "#da863e")
    # Center Cutscene II medallion with Uncle Mentor!
    mx0, my0, mx1, my1 = 84, DIV12_Y0 + 10, 296, DIV12_Y1 - 10
    frame_box(tower, mx0, my0, mx1, my1, AP["gold_mid"], AP["bg_deep"], thickness=2)
    frame_box(tower, mx0 + 4, my0 + 4, mx0 + 36, my1 - 4, AP["amber_dark"], AP["navy_dark"])
    mp = portraits[26]["mentor"]
    blit(tower, mp, mx0 + 20 - mp.shape[1] // 2, my1 - 5 - mp.shape[0])
    draw_text(tower, mx0 + 44, my0 + 7, "CUTSCENE II", 16, "#e8c170")
    draw_text(tower, mx0 + 44, my0 + 20, "HIGHER STAKES", 16, "#c7cfcc")

    # Act II -> III Divider (Iron grate + Cursed Violet Seal + Cutscene III Twist badge!)
    rect(tower, 0, DIV23_Y0, VIEW_W, DIV23_Y1, AP["black"])
    rect(tower, 2, DIV23_Y0 + 3, VIEW_W - 2, DIV23_Y1 - 3, AP["plum_dark"])
    hline(tower, 2, VIEW_W - 2, DIV23_Y0 + 3, AP["violet_hi"])
    hline(tower, 2, VIEW_W - 2, DIV23_Y0 + 5, AP["violet_dk"])
    hline(tower, 2, VIEW_W - 2, DIV23_Y1 - 4, AP["crimson"])
    hline(tower, 2, VIEW_W - 2, DIV23_Y1 - 2, AP["black"])
    for bx in range(20, VIEW_W - 16, 20):
        vline(tower, bx, DIV23_Y0 + 6, DIV23_Y1 - 5, AP["black"])
    draw_text(tower, 16, DIV23_Y0 + 10, "ACT III", 16, "#c65197")
    draw_text(tower, 16, DIV23_Y0 + 22, "CURSED", 16, "#a23e8c")
    draw_text(tower, 16, DIV23_Y0 + 34, "SANCTUM", 16, "#a23e8c")
    mx0, my0, mx1, my1 = 84, DIV23_Y0 + 10, 296, DIV23_Y1 - 10
    ellipse(glow_layer, (mx0 + mx1) // 2, (my0 + my1) // 2, 110, 28, (162, 62, 140, 36))
    frame_box(tower, mx0, my0, mx1, my1, AP["violet_hi"], AP["bg_deep"], thickness=2)
    frame_box(tower, mx0 + 4, my0 + 4, mx0 + 36, my1 - 4, AP["pink"], AP["plum_dark"])
    blit(tower, mp, mx0 + 20 - mp.shape[1] // 2, my1 - 5 - mp.shape[0])
    draw_text(tower, mx0 + 44, my0 + 7, "CUTSCENE III", 16, "#c65197")
    draw_text(tower, mx0 + 44, my0 + 20, "THE VIOLET SEAL", 16, "#ebede9")

    # --- 4. BOTTOM START PLAQUE (TAVERN ENTRANCE) & TOP SUMMIT CREST (CURSED CUP) ---
    # Bottom Tavern Entrance footer
    fx0, fy0, fx1, fy1 = 44, TOWER_H - 42, VIEW_W - 44, TOWER_H - 12
    frame_box(tower, fx0, fy0, fx1, fy1, AP["green_lt"], AP["bg_deep"], thickness=1)
    blit(tower, sprites["lantern"], fx0 + 10, fy0 + 9)
    draw_text(tower, VIEW_W // 2 + 4, fy0 + 4, "ACT I: TAVERN HALL", 16, "#a8ca58", align="center")
    draw_text(tower, VIEW_W // 2 + 4, fy0 + 16, "INTRO & TUTORIAL CLEAR", 16, "#819796", align="center")

    # Top Finale Summit Crest (above Stage 15 The Innkeeper!)
    sx0, sy0, sx1, sy1 = 56, 14, VIEW_W - 56, 56
    frame_box(tower, sx0, sy0, sx1, sy1, AP["gold_mid"], AP["bg_deep"], thickness=2)
    hline(tower, sx0 + 2, sx1 - 2, sy0 + 2, AP["violet_hi"])
    draw_cursed_cup(tower, glow_layer, sx0 + 26, sy0 + 26)
    draw_text(tower, sx0 + 50, sy0 + 8, "FINALE REWARD", 16, "#e8c170")
    draw_text(tower, sx0 + 50, sy0 + 22, "THE CURSED CUP", 16, "#c65197")

    # Composite all warm lantern / violet seal glows cleanly before foreground path & medallions!
    blit(tower, glow_layer, 0, 0)

    # --- 5. WINDING PROGRESSION PATH FROM STAGE 1 ALL THE WAY TO SUMMIT ---
    # Connect start -> 1 -> 2 -> ... -> 5 -> Div12 -> 6 -> ... -> 10 -> Div23 -> 11 -> ... -> 15 -> Summit
    waypoints = [(168, TOWER_H - 44, True)]
    for st in STAGES:
        waypoints.append((st["x"], st["y"], st["state"] == "cleared"))
        if st["stage"] == 5:
            waypoints.append((190, DIV12_Y1 + 2, False))
            waypoints.append((190, DIV12_Y0 - 2, False))
        elif st["stage"] == 10:
            waypoints.append((190, DIV23_Y1 + 2, False))
            waypoints.append((190, DIV23_Y0 - 2, False))
    waypoints.append((168, 58, False))

    for i in range(len(waypoints) - 1):
        x0, y0, cl0 = waypoints[i]
        x1, y1, cl1 = waypoints[i + 1]
        # Skip drawing dots straight through the solid divider banner boxes
        if abs(y1 - y0) <= 68 and (y0 == DIV12_Y1 + 2 or y0 == DIV23_Y1 + 2):
            continue
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(3, int(dist // 11))
        for s in range(1, steps):
            t = s / float(steps)
            bow = math.sin(t * math.pi) * (8 if i % 2 == 0 else -8) if abs(x1 - x0) > 25 else 0
            px = int(round(x0 + (x1 - x0) * t + bow))
            py = int(round(y0 + (y1 - y0) * t))
            if cl0 and (cl1 or i <= 2):
                rect(tower, px - 3, py - 3, px + 4, py + 4, AP["black"])
                rect(tower, px - 2, py - 2, px + 3, py + 3, AP["gold_mid"])
                rect(tower, px - 1, py - 1, px + 2, py + 1, AP["gold_hi"])
            else:
                # Subtle act-tinted stepping stones for upcoming path
                fill = AP["violet_dk"] if py < ACT3_END_Y else (AP["brown_dark"] if py < ACT2_END_Y else AP["slate_mid"])
                rect(tower, px - 3, py - 3, px + 4, py + 4, AP["black"])
                rect(tower, px - 2, py - 2, px + 3, py + 3, fill)

    # --- 6. DRAW ALL 15 RIVAL MEDALLIONS & PACK MILESTONE BADGES ---
    for st in STAGES:
        cx, cy = st["x"], st["y"]
        state = st["state"]
        is_boss = st.get("boss", False)
        is_final = st.get("final", False)
        size = 50 if is_final else (46 if is_boss else 42)
        half = size // 2
        x0, y0, x1, y1 = cx - half, cy - half, cx + half, cy + half

        # Soft grounded shadow
        sh = new_img(size, size, (9, 10, 20, 145))
        blit(tower, sh, x0 + 3, y0 + 3)

        if state == "active":
            frame_box(tower, x0 - 4, y0 - 4, x1 + 4, y1 + 4, AP["gold_hi"], None, thickness=2)
            frame_box(tower, x0 - 2, y0 - 2, x1 + 2, y1 + 2, AP["black"], None, thickness=2)
            border, bg_col = AP["gold_mid"], AP["blue_dark"]
        elif state == "cleared":
            frame_box(tower, x0 - 1, y0 - 1, x1 + 1, y1 + 1, AP["black"], None, thickness=1)
            border, bg_col = AP["green_lt"], AP["moss_void"]
        elif is_final:
            frame_box(tower, x0 - 3, y0 - 3, x1 + 3, y1 + 3, AP["pink"], None, thickness=1)
            frame_box(tower, x0 - 2, y0 - 2, x1 + 2, y1 + 2, AP["black"], None, thickness=2)
            border, bg_col = AP["gold_mid"], AP["plum_dark"]
        elif is_boss:
            frame_box(tower, x0 - 2, y0 - 2, x1 + 2, y1 + 2, AP["black"], None, thickness=2)
            border, bg_col = AP["red_hi"], AP["burg_void"]
        else:
            frame_box(tower, x0 - 1, y0 - 1, x1 + 1, y1 + 1, AP["black"], None, thickness=1)
            border = AP["violet_hi"] if st["act"] == 3 else (AP["tan_dark"] if st["act"] == 2 else AP["slate_lt"])
            bg_col = AP["plum_dark"] if st["act"] == 3 else (AP["wood_void"] if st["act"] == 2 else AP["bg_deep"])

        frame_box(tower, x0, y0, x1, y1, border, bg_col, thickness=2)

        # Rival portrait (keep vibrant & legible even on locked upcoming nodes — 0.88 dim!)
        psz = 44 if is_final else 36
        p = portraits[psz][st["key"]].copy()
        if state == "locked" and not is_boss:
            m = p[..., 3] > 0
            p[m, :3] = (p[m, :3].astype(np.float32) * 0.88).astype(np.uint8)
        blit(tower, p, cx - p.shape[1] // 2, y1 - 2 - p.shape[0])

        # Stage number pill at top-left
        num_str = str(st["stage"])
        num_w = 18 if st["stage"] >= 10 else 14
        pill_bg = AP["gold_mid"] if state == "active" else (
            AP["green_mid"] if state == "cleared" else (
                AP["violet_mid"] if is_final else (AP["crimson"] if is_boss else AP["slate_dark"])
            )
        )
        frame_box(tower, x0 - 4, y0 - 4, x0 - 4 + num_w, y0 + 10, AP["black"], pill_bg)
        draw_text(tower, x0 - 4 + num_w // 2, y0 - 3, num_str, 16,
                  "#090a14" if state == "active" else "#ebede9", shadow=None, align="center")

        # Status badge at top-right (Lantern for cleared, Crown for bosses)
        if state == "cleared":
            frame_box(tower, x1 - 11, y0 - 5, x1 + 4, y0 + 11, AP["black"], AP["green_dark"])
            blit(tower, sprites["lantern"], x1 - 8, y0 - 3)
        elif is_boss:
            frame_box(tower, x1 - 12, y0 - 5, x1 + 5, y0 + 9, AP["black"], AP["violet_mid"] if is_final else AP["crimson"])
            draw_crown_pixel(tower, x1 - 3, y0 + 2)

        # Nameplate cleanly spaced below medallion (zero clash with selection border!)
        name_col = "#e8c170" if (state == "active" or is_boss) else "#ebede9"
        name_surf = render_text(st["short"], 16, name_col, "#090a14")
        nw = max(46, name_surf.shape[1] + 10)
        nx0, ny0 = cx - nw // 2, y1 + 5
        nborder = AP["gold_mid"] if state == "active" else (AP["pink"] if is_final else (AP["red_mid"] if is_boss else AP["slate_mid"]))
        frame_box(tower, nx0, ny0, nx0 + nw, ny0 + 13, nborder, AP["bg_deep"])
        blit(tower, name_surf, cx - name_surf.shape[1] // 2, ny0 + 1)

        # Floating +1 PACK milestone badge
        if st["pack"]:
            side = 1 if cx < VIEW_W // 2 else -1
            bx = cx + side * 64
            by = cy
            hline(tower, min(cx + side * (half + 2), bx - side * 28),
                  max(cx + side * (half + 2), bx - side * 28), by,
                  AP["green_lt"] if state == "cleared" else AP["gold_mid"])
            draw_pack_badge(tower, bx, by, sprites, claimed=(state == "cleared"))

    return tower


# ==============================================================================
# VIEWPORT COMPOSITING + DYNAMIC RIGHT SIDEBAR & 15-STAGE SCROLL RAIL
# ==============================================================================

def draw_selection_reticle(img, cx, cy, size, is_active=False, pack_side=0):
    """Crisp inward-pointing selection chevrons flanking the inspected stage (skips pack-badge connector side)."""
    half = size // 2 + 3
    x0, y0, x1, y1 = cx - half, cy - half, cx + half, cy + half
    col = AP["gold_hi"] if is_active else AP["ice"]
    sides = (-1, 1) if pack_side == 0 else (-pack_side,)
    for side in sides:
        # Left side (-1): arrow points RIGHT toward medallion; Right side (+1): arrow points LEFT toward medallion
        base_x = (x0 - 8) if side == -1 else (x1 + 8)
        for dy in range(-4, 5):
            span = 4 - abs(dy)
            tip_x = base_x - side * span
            # Draw filled crisp triangle chevron with dark 1px shadow
            x_lo, x_hi = min(base_x, tip_x), max(base_x, tip_x) + 1
            rect(img, x_lo + 1, cy + dy + 1, x_hi + 1, cy + dy + 2, AP["black"])
            rect(img, x_lo, cy + dy, x_hi, cy + dy + 1, col)
    # Clean bottom accent tick under medallion (above nameplate at y1+2)
    hline(img, cx - 12, cx + 13, y1 + 1, AP["black"])
    hline(img, cx - 11, cx + 12, y1, col)


def draw_scroll_chrome(img, scroll_y):
    """Dynamic compact top/bottom scroll cues tucked in the left gutter (x=16..60 — zero node overlap at any scroll_y!)."""
    max_scroll = TOWER_H - H
    if scroll_y > 6:
        for dy in range(12):
            a = int(130 * (1.0 - dy / 12.0))
            blit(img, new_img(VIEW_W, 1, (9, 10, 20, a)), 0, dy)
        bx0, by0, bx1, by1 = 16, 6, 58, 20
        frame_box(img, bx0, by0, bx1, by1, AP["gold_mid"], AP["bg_deep"])
        for r in range(4):
            hline(img, bx0 + 8 - r, bx0 + 9 + r, by0 + 4 + r, AP["gold_hi"])
        draw_text(img, bx0 + 17, by0 + 1, "UP", 16, "#e8c170")

    if scroll_y < max_scroll - 6:
        for dy in range(12):
            a = int(125 * (1.0 - dy / 12.0))
            blit(img, new_img(VIEW_W, 1, (9, 10, 20, a)), 0, H - 1 - dy)
        bx0, by0, bx1, by1 = 16, H - 20, 62, H - 6
        frame_box(img, bx0, by0, bx1, by1, AP["slate_lt"], AP["bg_deep"])
        for r in range(4):
            hline(img, bx0 + 5 + r, bx0 + 12 - r, by0 + 5 + r, AP["silver"])
        draw_text(img, bx0 + 17, by0 + 1, "DOWN", 16, "#c7cfcc")


def draw_right_sidebar(frame, portraits, sprites, scroll_y, selected_stage_num):
    """Dynamic pinned Right Sidebar (x=336..512): 15-stage vertical progress rail + selected rival battle card."""
    st = STAGES[selected_stage_num - 1]
    sx0, sx1 = SIDE_X, W
    rect(frame, sx0, 0, sx1, H, AP["black"])
    rect(frame, sx0 + 2, 2, sx1 - 2, H - 2, AP["navy_dark"])
    vline(frame, sx0 + 1, 0, H, AP["slate_mid"])
    vline(frame, sx0 + 2, 0, H, AP["black"])

    # --- 1. CONTINUOUS 15-STAGE VERTICAL PROGRESS & VIEWPORT RAIL (x=341..353) ---
    tx = sx0 + 11
    ty_top, ty_bot = 14, H - 14
    rail_h = ty_bot - ty_top
    vline(frame, tx, ty_top, ty_bot, AP["slate_dark"])
    vline(frame, tx + 1, ty_top, ty_bot, AP["slate_dark"])

    # Act divider ticks on the rail
    for div_y in (DIV23_Y0 + 30, DIV12_Y0 + 30):
        ry = ty_top + int(round((div_y / float(TOWER_H)) * rail_h))
        hline(frame, tx - 4, tx + 6, ry, AP["slate_mid"])

    # Live golden viewport bracket tracking exact scroll_y!
    vp_y0 = ty_top + int(round((scroll_y / float(TOWER_H)) * rail_h))
    vp_y1 = ty_top + int(round(((scroll_y + H) / float(TOWER_H)) * rail_h))
    vp_y0 = max(ty_top - 2, vp_y0)
    vp_y1 = min(ty_bot + 2, max(vp_y0 + 12, vp_y1))
    blit(frame, new_img(12, vp_y1 - vp_y0, (222, 158, 65, 48)), tx - 5, vp_y0)
    frame_box(frame, tx - 5, vp_y0, tx + 7, vp_y1, AP["gold_hi"], None, thickness=1)

    # All 15 stage markers positioned faithfully by their real tower Y!
    for node in STAGES:
        sy = ty_top + int(round((node["y"] / float(TOWER_H)) * rail_h))
        is_b = node.get("boss", False)
        is_sel = node["stage"] == selected_stage_num
        r = 3 if (is_b or is_sel) else 2
        if is_sel:
            col = AP["ice"] if node["state"] != "active" else AP["gold_hi"]
        elif node["state"] == "cleared":
            col = AP["green_lt"]
        elif node["state"] == "active":
            col = AP["gold_hi"]
        elif node.get("final", False):
            col = AP["pink"]
        elif is_b:
            col = AP["red_hi"]
        else:
            col = AP["slate_mid"]
        rect(frame, tx - r, sy - r, tx + r + 1, sy + r + 1, AP["black"])
        rect(frame, tx - r + 1, sy - r + 1, tx + r, sy + r, col)

    # --- 2. SELECTED STAGE BATTLE INFO COLUMN (x=360..505) ---
    px0, px1 = sx0 + 24, sx1 - 7
    pw = px1 - px0  # 145px

    act_roman = {1: "ACT I", 2: "ACT II", 3: "ACT III"}[st["act"]]
    act_col = {1: "#a8ca58", 2: "#da863e", 3: "#c65197"}[st["act"]]
    hdr_border = AP["pink"] if st.get("final") else (AP["red_hi"] if st["boss"] else AP["gold_mid"])

    # Header Plaque: STAGE X/15 + ACT
    frame_box(frame, px0, 7, px1, 25, hdr_border, AP["bg_deep"])
    hline(frame, px0 + 1, px1 - 1, 8, AP["gold_hi"] if not st.get("final") else AP["pink"])
    draw_text(frame, px0 + 6, 10, f"STAGE {st['stage']}/15", 16, "#e8c170")
    draw_text(frame, px1 - 6, 10, act_roman, 16, act_col, align="right")

    # Rival Portrait Card
    port_x0, port_y0, port_x1, port_y1 = px0, 31, px1, 126
    frame_box(frame, port_x0, port_y0, port_x1, port_y1, hdr_border, AP["bg_deep"], thickness=2)
    in_bg1 = AP["violet_dk"] if st["act"] == 3 else (AP["crimson_dk"] if st["act"] == 2 else AP["blue_dark"])
    in_bg2 = AP["plum_dark"] if st["act"] == 3 else (AP["burg_void"] if st["act"] == 2 else AP["navy_mid"])
    rect(frame, port_x0 + 3, port_y0 + 3, port_x1 - 3, port_y1 - 22, in_bg1)
    rect(frame, port_x0 + 6, port_y0 + 6, port_x1 - 6, port_y1 - 22, in_bg2)

    big_p = portraits[68][st["key"]]
    blit(frame, big_p, (port_x0 + port_x1) // 2 - big_p.shape[1] // 2, port_y1 - 22 - big_p.shape[0])

    # Name strip at bottom of portrait card
    rect(frame, port_x0 + 2, port_y1 - 21, port_x1 - 2, port_y1 - 2, AP["bg_deep"])
    hline(frame, port_x0 + 2, port_x1 - 2, port_y1 - 21, hdr_border)
    draw_text(frame, (port_x0 + port_x1) // 2, port_y1 - 18, st["full"], 16, "#ebede9", align="center")
    # Act accent on portrait card corner
    if st["act"] == 1:
        draw_moss_cluster(frame, port_x1 - 1, port_y0 - 2, flip=True)
    elif st["boss"]:
        frame_box(frame, port_x1 - 17, port_y0 + 2, port_x1 - 2, port_y0 + 15, AP["black"],
                  AP["violet_mid"] if st.get("final") else AP["crimson"])
        draw_crown_pixel(frame, port_x1 - 9, port_y0 + 8)

    # Battle Stats Block: HP Hearts (3..5) + Archetype Tag + Tactic Hint
    st_y0, st_y1 = 132, 160
    frame_box(frame, px0, st_y0, px1, st_y1, AP["slate_mid"], AP["bg_deep"])
    draw_text(frame, px0 + 5, st_y0 + 4, "HP", 16, "#a8b5b2")
    heart_start = px0 + (22 if st["hp"] >= 5 else 26)
    heart_step = 11 if st["hp"] >= 5 else 13
    for h_i in range(st["hp"]):
        draw_heart_crisp(frame, heart_start + h_i * heart_step, st_y0 + 10, filled=True)
    draw_text(frame, px1 - 5, st_y0 + 4, st["role"], 16, st["role_col"], align="right")
    draw_text(frame, px0 + 5, st_y0 + 16, st["hint"], 16, "#819796")

    # Key Deck Cards Block: 3 REAL Mines Leader Card Icons!
    cd_y0, cd_y1 = 166, 214
    frame_box(frame, px0, cd_y0, px1, cd_y1, AP["slate_mid"], AP["bg_deep"])
    draw_text(frame, px0 + 6, cd_y0 + 3, "KEY CARDS", 16, "#a8b5b2")
    slot_w, slot_h, gap = 40, 28, 5
    start_x = px0 + (pw - (3 * slot_w + 2 * gap)) // 2
    for idx, cname in enumerate(st["cards"]):
        sx = start_x + idx * (slot_w + gap)
        sy = cd_y0 + 16
        slot_b = AP["violet_hi"] if st["act"] == 3 else AP["amber_dark"]
        frame_box(frame, sx, sy, sx + slot_w, sy + slot_h, slot_b, AP["navy_dark"])
        ic = sprites[f"icon_{cname}"]
        ih, iw, _ = ic.shape
        if iw > 34 or ih > 22:
            sc = min(34.0 / iw, 22.0 / ih)
            ic = block_medoid_downsample(ic, max(1, int(round(iw * sc))), max(1, int(round(ih * sc))))
        blit(frame, ic, sx + (slot_w - ic.shape[1]) // 2, sy + (slot_h - ic.shape[0]) // 2)

    # Reward Strip
    rw_y0, rw_y1 = 220, 244
    rw_border = AP["gold_mid"] if (st["pack"] or st["boss"]) else AP["slate_mid"]
    frame_box(frame, px0, rw_y0, px1, rw_y1, rw_border, AP["navy_mid"])
    draw_text(frame, px0 + 6, rw_y0 + 6, st["reward"], 16, "#e8c170")
    if st["pack"]:
        cb_tiny = block_medoid_downsample(sprites["card_back_red"], 12, 16)
        blit(frame, cb_tiny, px1 - 17, rw_y0 + 4)
    elif st["boss"]:
        draw_crown_pixel(frame, px1 - 11, rw_y0 + 12)

    # Action Button: FIGHT (active), REPLAY (cleared), LOCKED (previewing future stage!)
    bt_y0, bt_y1 = 250, 281
    rect(frame, px0 + 2, bt_y0 + 2, px1 + 2, bt_y1 + 2, AP["black"])
    if st["state"] == "active":
        frame_box(frame, px0, bt_y0, px1, bt_y1, AP["green_hi"], AP["green_mid"], thickness=1)
        rect(frame, px0 + 1, bt_y1 - 5, px1 - 1, bt_y1 - 1, AP["green_dark"])
        hline(frame, px0 + 1, px1 - 1, bt_y0 + 1, AP["lime_pale"])
        draw_text(frame, (px0 + px1) // 2 + 6, bt_y0 + 5, "FIGHT", 32, "#ebede9", "#090a14", align="center")
        ax, ay = (px0 + px1) // 2 - 36, (bt_y0 + bt_y1) // 2 - 1
        for r in range(-5, 6):
            hline(frame, ax, ax + max(1, 6 - abs(r)), ay + r, AP["gold_hi"])
    elif st["state"] == "cleared":
        frame_box(frame, px0, bt_y0, px1, bt_y1, AP["green_lt"], AP["moss_void"], thickness=1)
        rect(frame, px0 + 1, bt_y1 - 5, px1 - 1, bt_y1 - 1, AP["bg_deep"])
        draw_text(frame, (px0 + px1) // 2, bt_y0 + 5, "REPLAY", 32, "#a8ca58", "#090a14", align="center")
    else:
        frame_box(frame, px0, bt_y0, px1, bt_y1, AP["slate_lt"], AP["slate_dark"], thickness=1)
        rect(frame, px0 + 1, bt_y1 - 5, px1 - 1, bt_y1 - 1, AP["bg_deep"])
        draw_text(frame, (px0 + px1) // 2 + 8, bt_y0 + 5, "LOCKED", 32, "#819796", "#090a14", align="center")
        draw_padlock_pixel(frame, (px0 + px1) // 2 - 44, (bt_y0 + bt_y1) // 2)


def render_viewport_frame(tower, portraits, sprites, scroll_y, selected_stage_num):
    """Render one crisp 512x288 frame at exact integer scroll_y."""
    sy = int(np.clip(round(scroll_y), 0, TOWER_H - H))
    frame = new_img(W, H, AP["black"])
    vp = tower[sy:sy + H, 0:VIEW_W].copy()

    # Draw selection chevrons if the selected stage is visible in this viewport
    st = STAGES[selected_stage_num - 1]
    rel_y = st["y"] - sy
    if -30 <= rel_y <= H + 30:
        sz = 50 if st.get("final") else (46 if st["boss"] else 42)
        pside = (1 if st["x"] < VIEW_W // 2 else -1) if st["pack"] else 0
        draw_selection_reticle(vp, st["x"], rel_y, sz, is_active=(st["state"] == "active"), pack_side=pside)

    draw_scroll_chrome(vp, sy)
    frame[0:H, 0:VIEW_W] = vp
    draw_right_sidebar(frame, portraits, sprites, sy, selected_stage_num)
    return frame


def ease_in_out(t):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, t)))


def main():
    sprites = load_game_sprites()
    portraits = extract_all_portraits()
    tower = build_full_tower(sprites, portraits)

    # Save full tower strip for inspection/debugging (not shown directly in Lightbox)
    save_png(os.path.join(OUT_DIR, "_debug_full_tower_336x1480.png"), tower)

    # --- 1. RENDER 3 CRISP ACT KEYFRAMES (2x NN = 1024x576) ---
    keyframes = [
        # Act I: Bottom of tower (Stages 1..3 + Start footer cleanly framed, active Stage 3 Ranger Wulf)
        ("A1_act1_tavern_hall.png",     1192, 3),
        # Act I->II Transition & Act II: Cutscene II divider + Stages 6..8, inspecting Stage 7 Spark Vex
        ("A2_act2_upper_hall.png",       744, 7),
        # Act III Summit: Stages 12..15 + Finale Cursed Cup crest, inspecting Final Boss Stage 15 Innkeeper
        ("A3_act3_cursed_sanctum.png",     0, 15),
    ]
    for fname, sy, sel in keyframes:
        f = render_viewport_frame(tower, portraits, sprites, sy, sel)
        out_p = os.path.join(OUT_DIR, fname)
        save_png(out_p, scale_nn(f, 2))
        print("Saved keyframe:", out_p)

    # --- 2. RENDER SMOOTH BOTTOM-TO-TOP ANIMATED SCROLL VIDEO (1024x576, 30fps, ~12.5s) ---
    # Timeline segments: (duration_sec, scroll_y_start, scroll_y_end, selected_stage)
    timeline = [
        (1.6, 1192, 1192, 3),   # Hold at bottom Act I (Stage 1 Bruno, 2 Luca, 3 Wulf active)
        (1.8, 1192,  950, 5),   # Scroll up to Act I Boss Gorn & Cutscene II divider
        (1.2,  950,  950, 5),   # Brief inspect Boss Gorn
        (2.0,  950,  710, 7),   # Cross into Act II Upper Hall (Mara, Vex, Widow)
        (1.2,  710,  710, 7),   # Brief inspect Spark Vex (+1 Pack)
        (1.8,  710,  465, 10),  # Scroll up to Act II Boss Judge Kald & Cutscene III: The Seal
        (1.2,  465,  465, 10),  # Brief inspect Boss Judge Kald
        (2.2,  465,  210, 12),  # Cross into Act III Cursed Sanctum (Zola, Mort, Orin)
        (1.0,  210,  210, 12),  # Brief inspect Digger Mort
        (1.6,  210,    0, 15),  # Final climb to Summit: Mirror, The Innkeeper & Cursed Cup!
        (2.2,    0,    0, 15),  # Hold at Summit Final Boss
    ]

    fps = 30
    mp4_path = os.path.join(OUT_DIR, "A4_full_scroll_1_to_15.mp4")
    gif_path = os.path.join(OUT_DIR, "A4_full_scroll_1_to_15.gif")

    # Pipe raw RGB24 frames (1024x576) directly into ffmpeg — zero temp PNG clutter & super fast!
    ff_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W * 2}x{H * 2}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        "-movflags", "+faststart",
        mp4_path,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    total_frames = 0
    for dur, y0, y1, sel in timeline:
        n = max(1, int(round(dur * fps)))
        for k in range(n):
            t = ease_in_out(k / float(max(1, n - 1))) if y0 != y1 else 0.0
            sy = y0 + (y1 - y0) * t
            fr = render_viewport_frame(tower, portraits, sprites, sy, sel)
            up2_rgb = scale_nn(fr, 2)[..., :3].copy()
            proc.stdin.write(up2_rgb.tobytes())
            total_frames += 1

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg mp4 failed with exit code {ret}")
    print(f"Saved scroll video ({total_frames} frames, {total_frames / fps:.1f}s):", mp4_path)

    # Also build crisp pixel-art GIF (15fps, 512x288 native or 1024x576) for easy previewing/sharing
    gif_cmd = [
        "ffmpeg", "-y", "-i", mp4_path,
        "-vf", "fps=15,scale=1024:576:flags=neighbor,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=none",
        gif_path,
    ]
    subprocess.check_call(gif_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Saved scroll GIF:", gif_path)


if __name__ == "__main__":
    main()
