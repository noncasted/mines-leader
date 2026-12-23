#!/usr/bin/env python3
"""
Builds clean, zero-noise, modular 512x288 pixel-art layers for Campaign Scene 1 Shot 5 ("At the Table"),
using the exact color palette and visual language of Mines Leader (Game_Cells, Game_Cards, Game_UI_Plate, Game_UI_Portraits).

All scene layers are drawn UNLIT (flat neutral ambient) so lighting & VFX happen in Unity.
Also renders an animated engine-lighting simulation preview (Act 1 warm candle vs Act 3 cursed violet).
"""

import math
import os
import struct
import zlib
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
LAYERS_DIR = os.path.join(OUT_DIR, "layers")
FRAMES_DIR = os.path.join(OUT_DIR, "anim_frames")
os.makedirs(LAYERS_DIR, exist_ok=True)
os.makedirs(FRAMES_DIR, exist_ok=True)

# Native game screen resolution: 512x288 (16:9).
# Art pixel scale = 2 (each art pixel is a crisp 2x2 block on 512x288, matching the chunky feel of Game_UI_Portraits
# & Game_Cells while still allowing crisp 1px details on board/cards/props).
W, H = 512, 288
AW, AH = 256, 144  # base 2x2 art grid -> upscaled strictly nearest-neighbor to 512x288

# Exact Mines Leader palette (sampled from Game_Cells, Game_Cards, Game_UI_Plate, Game_UI_Portraits)
def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

PAL = {
    "void":        hex_rgba("#10131C"),
    "navy_deep":   hex_rgba("#151C2D"),
    "navy_mid":    hex_rgba("#233456"),
    "slate_dark":  hex_rgba("#2A3348"),
    "slate_mid":   hex_rgba("#424254"),
    "slate_light": hex_rgba("#65685D"),
    "moon_glass":  hex_rgba("#4E7770"),
    "moon_bright": hex_rgba("#6196B4"),

    "wood_void":   hex_rgba("#241214"),
    "wood_dark":   hex_rgba("#351716"),
    "wood_plum":   hex_rgba("#2E1927"),
    "wood_mid":    hex_rgba("#5B2A21"),
    "wood_warm":   hex_rgba("#754937"),
    "wood_light":  hex_rgba("#8A5130"),
    "wood_hi":     hex_rgba("#A86E48"),

    "coat_dark":   hex_rgba("#231D1A"),
    "coat_mid":    hex_rgba("#3D3028"),
    "coat_light":  hex_rgba("#59473A"),

    "fur_shadow":  hex_rgba("#3B332E"),
    "fur_mid":     hex_rgba("#615348"),
    "fur_light":   hex_rgba("#8A7866"),

    "skin_shadow": hex_rgba("#A36947"),
    "skin_mid":    hex_rgba("#D19465"),
    "skin_light":  hex_rgba("#E8B480"),
    "cheek":       hex_rgba("#C46657"),

    "beard_dark":  hex_rgba("#30211B"),
    "beard_mid":   hex_rgba("#52392D"),
    "beard_light": hex_rgba("#7A5844"),

    # Burgundy bottle & banner colors (kept for tavern props)
    "burg_dark":   hex_rgba("#3B1520"),
    "burg_mid":    hex_rgba("#5E1E2E"),
    "burg_light":  hex_rgba("#7E2E3E"),

    "green_void":  hex_rgba("#162B2E"),
    "green_dark":  hex_rgba("#1C4629"),
    "green_mid":   hex_rgba("#25532E"),
    "green_hi":    hex_rgba("#386E34"),
    "moss_mid":    hex_rgba("#5B5C2D"),
    "moss_light":  hex_rgba("#7E8A38"),

    "gold_dark":   hex_rgba("#8A5130"),
    "gold_mid":    hex_rgba("#C69B5F"),
    "gold_light":  hex_rgba("#EBD1AB"),
    "gold_bright": hex_rgba("#FFF2C6"),

    "wax_shadow":  hex_rgba("#B8A58B"),
    "wax_mid":     hex_rgba("#DECBAE"),
    "wax_light":   hex_rgba("#F2E6CF"),

    "steel_dark":  hex_rgba("#363D4A"),
    "steel_mid":   hex_rgba("#5B6575"),
    "steel_light": hex_rgba("#9AA3AD"),
    "bone":        hex_rgba("#DFDDD6"),

    "mine_dark":   hex_rgba("#7A2622"),
    "mine_red":    hex_rgba("#B83B2E"),
    "mine_orange": hex_rgba("#E36D36"),

    "flame_out":   hex_rgba("#E36D36"),
    "flame_mid":   hex_rgba("#F5B841"),
    "flame_core":  hex_rgba("#FFF7D6"),
}

def save_png(path, arr):
    """Write an (H, W, 4) uint8 RGBA array as a lossless PNG."""
    h, w, c = arr.shape
    assert c == 4
    raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

def upscale_2x(arr):
    return np.repeat(np.repeat(arr, 2, axis=0), 2, axis=1)

def new_canvas(w=AW, h=AH):
    return np.zeros((h, w, 4), dtype=np.uint8)

def rect(img, x0, y0, x1, y1, col):
    h, w, _ = img.shape
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = col

def px(img, x, y, col):
    h, w, _ = img.shape
    xi, yi = int(x), int(y)
    if 0 <= xi < w and 0 <= yi < h:
        img[yi, xi] = col

def ellipse(img, cx, cy, rx, ry, col):
    h, w, _ = img.shape
    y0, y1 = max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))
    x0, x1 = max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.ogrid[y0:y1, x0:x1]
    mask = ((xx - cx) / max(rx, 0.1)) ** 2 + ((yy - cy) / max(ry, 0.1)) ** 2 <= 1.0
    img[y0:y1, x0:x1][mask] = col

def hline(img, x0, x1, y, col):
    rect(img, x0, y, x1, y + 1, col)

def vline(img, x, y0, y1, col):
    rect(img, x, y0, x + 1, y1, col)

def alpha_over(dst, src):
    """Alpha composite src over dst (both float 0..1 or uint8 0..255)."""
    out = dst.astype(np.float32) / 255.0
    s = src.astype(np.float32) / 255.0
    sa = s[..., 3:4]
    da = out[..., 3:4]
    out_rgb = s[..., :3] * sa + out[..., :3] * (1.0 - sa)
    out_a = sa + da * (1.0 - sa)
    res = np.concatenate([out_rgb, out_a], axis=-1)
    return np.clip(np.round(res * 255.0), 0, 255).astype(np.uint8)

# -------------------------------------------------------------------------
# LAYER 0: TAVERN BACKGROUND (256x144 art grid -> 512x288) - UNLIT
# -------------------------------------------------------------------------
def build_layer0_bg():
    img = new_canvas(AW, AH)
    # Base dim stone wall
    rect(img, 0, 0, AW, AH, PAL["navy_deep"])

    # Subtle stone masonry blocks across wall (clean, flat, zero noise)
    brick_h = 8
    for row, y in enumerate(range(16, 108, brick_h)):
        offset = (row % 2) * 8
        hline(img, 0, AW, y, PAL["void"])
        for x in range(-offset, AW, 16):
            vline(img, x, y, y + brick_h, PAL["void"])
            # Subtle alternate stone tone for a few bricks
            if (row * 7 + (x // 16) * 13) % 5 == 0:
                rect(img, x + 1, y + 1, x + 15, y + brick_h - 1, PAL["slate_dark"])
            elif (row * 3 + (x // 16) * 5) % 7 == 0:
                rect(img, x + 1, y + 1, x + 15, y + brick_h - 1, PAL["navy_mid"])
            # Top 1px subtle stone edge
            hline(img, x + 1, x + 15, y + 1, PAL["slate_dark"])

    # Wooden ceiling (top planks)
    rect(img, 0, 0, AW, 16, PAL["wood_dark"])
    for y in [4, 9, 14]:
        hline(img, 0, AW, y, PAL["wood_void"])
    # Perspective ceiling beams
    for bx in [22, 68, 128, 188, 234]:
        rect(img, bx - 5, 0, bx + 5, 16, PAL["wood_mid"])
        vline(img, bx - 5, 0, 16, PAL["wood_void"])
        vline(img, bx + 4, 0, 16, PAL["wood_dark"])
        vline(img, bx - 4, 0, 15, PAL["wood_warm"])
    # Main horizontal lintel beam across room
    rect(img, 0, 15, AW, 23, PAL["wood_mid"])
    hline(img, 0, AW, 15, PAL["wood_warm"])
    hline(img, 0, AW, 22, PAL["wood_void"])
    hline(img, 0, AW, 23, PAL["void"])

    # Arched medieval night window on left wall (x=8..36, y=34..74)
    wx0, wx1, wy0, wy1 = 10, 34, 34, 72
    # Stone arch surround
    ellipse(img, 22, 46, 15, 14, PAL["slate_mid"])
    rect(img, 7, 46, 37, 74, PAL["slate_mid"])
    # Window glass opening (cold night sky)
    ellipse(img, 22, 46, 11, 10, PAL["navy_mid"])
    rect(img, 11, 46, 33, 70, PAL["navy_mid"])
    # Night sky stars / snow specs outside
    for sx, sy in [(15, 42), (27, 40), (19, 52), (29, 56), (16, 62), (25, 48)]:
        px(img, sx, sy, PAL["moon_bright"])
    # Distant snowy roof/hill silhouette in window
    rect(img, 11, 63, 33, 70, PAL["slate_dark"])
    hline(img, 11, 33, 63, PAL["moon_glass"])
    # Mullion bars
    vline(img, 22, 36, 70, PAL["void"])
    hline(img, 11, 33, 52, PAL["void"])
    hline(img, 11, 33, 61, PAL["void"])
    # Stone sill
    rect(img, 6, 70, 38, 74, PAL["slate_light"])
    hline(img, 6, 38, 74, PAL["void"])

    # Heavy vertical timber pillars framing the booth (left x=46..58, right x=198..210)
    for px0 in [46, 198]:
        rect(img, px0, 15, px0 + 12, 106, PAL["wood_mid"])
        vline(img, px0, 15, 106, PAL["wood_void"])
        vline(img, px0 + 1, 15, 106, PAL["wood_warm"])
        vline(img, px0 + 10, 15, 106, PAL["wood_dark"])
        vline(img, px0 + 11, 15, 106, PAL["wood_void"])
        # Wood plank joint notches
        for jy in [38, 66, 90]:
            hline(img, px0 + 2, px0 + 10, jy, PAL["wood_dark"])
        # Diagonal knee braces to top beam
        for i in range(10):
            # Left brace
            rect(img, px0 - 10 + i, 23 + i, px0 - 6 + i, 25 + i, PAL["wood_dark"])
            # Right brace
            rect(img, px0 + 12 + (9 - i), 23 + i, px0 + 16 + (9 - i), 25 + i, PAL["wood_dark"])

    # Wooden wainscoting / booth backrest behind mentor (x=58..198, y=72..106)
    rect(img, 58, 70, 198, 106, PAL["wood_dark"])
    hline(img, 58, 198, 70, PAL["wood_warm"])
    hline(img, 58, 198, 71, PAL["wood_mid"])
    for x in range(66, 198, 12):
        vline(img, x, 72, 106, PAL["wood_void"])

    # Background barrels & shelf on right wall (x=214..252)
    # Shelf
    rect(img, 214, 44, 254, 47, PAL["wood_mid"])
    hline(img, 214, 254, 44, PAL["wood_warm"])
    hline(img, 214, 254, 47, PAL["wood_void"])
    # Bottles on shelf (clean silhouettes)
    # Green bottle
    rect(img, 220, 36, 225, 44, PAL["green_dark"])
    rect(img, 221, 33, 224, 36, PAL["green_mid"])
    px(img, 221, 37, PAL["green_hi"])
    # Burgundy bottle
    rect(img, 229, 38, 234, 44, PAL["burg_mid"])
    rect(img, 230, 35, 233, 38, PAL["burg_light"])
    # Clay jug
    rect(img, 238, 37, 245, 44, PAL["wood_warm"])
    rect(img, 240, 35, 243, 37, PAL["wood_light"])

    # Large barrel in back-right corner (x=218..248, y=68..102)
    rect(img, 220, 68, 246, 102, PAL["wood_mid"])
    vline(img, 220, 68, 102, PAL["wood_void"])
    vline(img, 245, 68, 102, PAL["wood_void"])
    for sx in [226, 233, 240]:
        vline(img, sx, 68, 102, PAL["wood_dark"])
    # Iron barrel bands
    for by in [74, 94]:
        rect(img, 219, by, 247, by + 3, PAL["steel_dark"])
        hline(img, 220, 246, by, PAL["steel_mid"])

    # Distant tavern table & stool on far left below window
    rect(img, 4, 80, 42, 84, PAL["wood_mid"])
    hline(img, 4, 42, 80, PAL["wood_warm"])
    rect(img, 8, 84, 12, 104, PAL["wood_dark"])
    rect(img, 34, 84, 38, 104, PAL["wood_dark"])
    # Empty mug on far left table
    rect(img, 20, 74, 25, 80, PAL["steel_mid"])
    hline(img, 20, 25, 74, PAL["steel_light"])

    # Hanging wooden mugs from top beam (left)
    for mx in [64, 76]:
        rect(img, mx, 24, mx + 6, 31, PAL["steel_dark"])
        rect(img, mx + 1, 25, mx + 5, 30, PAL["steel_mid"])
        px(img, mx + 6, 26, PAL["steel_mid"])
        px(img, mx + 6, 28, PAL["steel_mid"])

    # Small framed coat-of-arms / tournament banner on back wall behind left shoulder
    rect(img, 162, 34, 184, 58, PAL["burg_dark"])
    rect(img, 164, 36, 182, 56, PAL["burg_mid"])
    # Tiny gold crown emblem on banner (clean!)
    rect(img, 169, 45, 177, 49, PAL["gold_mid"])
    px(img, 169, 43, PAL["gold_light"])
    px(img, 173, 42, PAL["gold_light"])
    px(img, 176, 43, PAL["gold_light"])
    # Banner rod
    hline(img, 160, 186, 33, PAL["wood_warm"])

    # Subtle moss tufts on stone wall corners (Mines Leader signature motif!)
    for mx, my in [(59, 23), (60, 24), (62, 23), (194, 23), (195, 24), (193, 23)]:
        rect(img, mx, my, mx + 3, my + 2, PAL["green_mid"])
        px(img, mx, my, PAL["moss_mid"])

    return upscale_2x(img)


# -------------------------------------------------------------------------
# LAYER 1: MENTOR BEHIND TABLE (placeholder matching Game_UI_Portraits style)
# Swappable 1:1 with Pixel Lab sprite!
# -------------------------------------------------------------------------
def build_layer1_mentor(frame="idle_0"):
    img = new_canvas(AW, AH)
    cx = 128
    bob = 1 if frame == "idle_1" else 0
    wink = (frame == "wink")
    cy = 48 + bob  # head center

    # Lower torso/coat extends down to y=104 so foreground table (y=88+) cleanly masks it!
    # Wide shoulders & heavy dark-brown leather/wool merchant coat with wolf/bear fur collar (0% Santa!)
    ellipse(img, cx, 94 + bob, 48, 30, PAL["coat_dark"])
    ellipse(img, cx, 92 + bob, 44, 26, PAL["coat_mid"])
    # Subtle highlight on upper shoulders
    ellipse(img, cx - 22, 82 + bob, 16, 10, PAL["coat_light"])
    ellipse(img, cx + 22, 82 + bob, 16, 10, PAL["coat_light"])

    # Inner dark-green medieval doublet / laced vest + heavy gold chain/clasp!
    rect(img, cx - 10, 68 + bob, cx + 10, 106, PAL["green_void"])
    rect(img, cx - 8, 70 + bob, cx + 8, 106, PAL["green_dark"])
    # Gold buttons & merchant medallion clasp
    for by in [74, 81, 88]:
        rect(img, cx - 1, by + bob, cx + 2, by + 2 + bob, PAL["gold_mid"])
        px(img, cx - 1, by + bob, PAL["gold_light"])
    # Gold clasp chain across fur collar
    hline(img, cx - 10, cx + 10, 72 + bob, PAL["gold_dark"])
    rect(img, cx - 2, 71 + bob, cx + 3, 74 + bob, PAL["gold_mid"])
    px(img, cx, 72 + bob, PAL["gold_bright"])

    # Fluffy cream fur collar (big, unmistakable silhouette!)
    ellipse(img, cx - 16, 70 + bob, 12, 13, PAL["fur_shadow"])
    ellipse(img, cx + 16, 70 + bob, 12, 13, PAL["fur_shadow"])
    ellipse(img, cx - 15, 68 + bob, 10, 11, PAL["fur_mid"])
    ellipse(img, cx + 15, 68 + bob, 10, 11, PAL["fur_mid"])
    ellipse(img, cx - 14, 65 + bob, 7, 6, PAL["fur_light"])
    ellipse(img, cx + 14, 65 + bob, 7, 6, PAL["fur_light"])
    # Fur lapels extending down coat front
    rect(img, cx - 16, 72 + bob, cx - 9, 104, PAL["fur_mid"])
    rect(img, cx + 9, 72 + bob, cx + 16, 104, PAL["fur_mid"])
    vline(img, cx - 16, 72 + bob, 104, PAL["fur_shadow"])
    vline(img, cx + 15, 72 + bob, 104, PAL["fur_shadow"])
    vline(img, cx - 11, 72 + bob, 104, PAL["fur_light"])
    vline(img, cx + 10, 72 + bob, 104, PAL["fur_light"])

    # Fur cuffs on sleeves
    # Right arm (viewer's right, resting near table)
    ellipse(img, cx + 30, 88 + bob, 11, 7, PAL["fur_shadow"])
    ellipse(img, cx + 30, 87 + bob, 9, 5, PAL["fur_mid"])
    # Gloved right hand resting on table edge
    ellipse(img, cx + 20, 89 + bob, 8, 5, PAL["wood_dark"])
    ellipse(img, cx + 19, 88 + bob, 6, 4, PAL["wood_warm"])

    # Left arm (viewer's left - gesturing invitingly toward the board when winking!)
    hy_off = -3 if wink else 0
    ellipse(img, cx - 28, 84 + bob + hy_off, 10, 7, PAL["fur_shadow"])
    ellipse(img, cx - 28, 83 + bob + hy_off, 8, 5, PAL["fur_mid"])
    # Open gesturing palm with clear pixel fingers
    ellipse(img, cx - 18, 85 + bob + hy_off, 6, 4.5, PAL["skin_shadow"])
    ellipse(img, cx - 18, 84 + bob + hy_off, 5, 3.5, PAL["skin_mid"])
    # Fingers pointing invitingly right/down toward the board
    rect(img, cx - 15, 81 + bob + hy_off, cx - 11, 83 + bob + hy_off, PAL["skin_light"])
    rect(img, cx - 14, 83 + bob + hy_off, cx - 10, 85 + bob + hy_off, PAL["skin_mid"])
    rect(img, cx - 15, 85 + bob + hy_off, cx - 12, 87 + bob + hy_off, PAL["skin_shadow"])
    # Thumb up
    rect(img, cx - 22, 80 + bob + hy_off, cx - 19, 83 + bob + hy_off, PAL["skin_light"])

    # Head (chunky, warm, expressive, lineless like Game_UI_Portraits!)
    # Ears
    rect(img, cx - 16, cy - 1, cx - 12, cy + 5, PAL["skin_shadow"])
    rect(img, cx + 12, cy - 1, cx + 16, cy + 5, PAL["skin_shadow"])
    # Face base
    ellipse(img, cx, cy + 2, 14, 15, PAL["skin_shadow"])
    ellipse(img, cx, cy + 1, 12, 13, PAL["skin_mid"])
    ellipse(img, cx, cy - 2, 9, 6, PAL["skin_light"])
    # Rosy cheeks
    rect(img, cx - 10, cy + 2, cx - 6, cy + 5, PAL["cheek"])
    rect(img, cx + 6, cy + 2, cx + 10, cy + 5, PAL["cheek"])

    # Bushy beard & mustache (clean layered clusters)
    ellipse(img, cx, cy + 13, 15, 11, PAL["beard_dark"])
    ellipse(img, cx, cy + 12, 13, 9, PAL["beard_mid"])
    ellipse(img, cx, cy + 11, 8, 5, PAL["beard_light"])
    # Sideburns
    rect(img, cx - 14, cy + 1, cx - 10, cy + 11, PAL["beard_dark"])
    rect(img, cx + 10, cy + 1, cx + 14, cy + 11, PAL["beard_dark"])
    # Mustache
    ellipse(img, cx - 5, cy + 7, 6, 3, PAL["beard_light"])
    ellipse(img, cx + 5, cy + 7, 6, 3, PAL["beard_light"])
    # Warm grin beneath mustache
    rect(img, cx - 4, cy + 9, cx + 4, cy + 11, PAL["wood_void"])
    hline(img, cx - 3, cx + 3, cy + 9, PAL["bone"])

    # Chunky nose
    rect(img, cx - 2, cy + 1, cx + 2, cy + 5, PAL["cheek"])
    rect(img, cx - 1, cy + 1, cx + 1, cy + 4, PAL["skin_light"])

    # Eyes & brows (super clean, readable 2-3 pixel expressions!)
    # Eyebrows
    rect(img, cx - 9, cy - 5, cx - 3, cy - 3, PAL["beard_dark"])
    rect(img, cx + 3, cy - 5, cx + 9, cy - 3, PAL["beard_dark"])
    if wink:
        # Left eye winking happily (^ shape)
        hline(img, cx - 8, cx - 4, cy - 1, PAL["wood_void"])
        px(img, cx - 9, cy, PAL["wood_void"])
        px(img, cx - 4, cy, PAL["wood_void"])
        # Right eye twinkling open
        rect(img, cx + 4, cy - 2, cx + 8, cy + 1, PAL["bone"])
        rect(img, cx + 5, cy - 2, cx + 7, cy + 1, PAL["void"])
        px(img, cx + 5, cy - 2, PAL["gold_bright"])
    else:
        for ex in [cx - 7, cx + 5]:
            rect(img, ex - 1, cy - 2, ex + 3, cy + 1, PAL["bone"])
            rect(img, ex, cy - 2, ex + 2, cy + 1, PAL["void"])
            px(img, ex, cy - 2, PAL["gold_bright"])

    # Messy dark-brown medieval merchant hair + tall dark wolf-fur boyar cap (or bare-headed roguish hair!)
    # Let's make him bare-headed with thick tousled chestnut hair + a small gold hoop earring -> zero Santa, 100% medieval tavern veteran!
    # Gold hoop earring on viewer's left ear
    rect(img, cx - 16, cy + 4, cx - 14, cy + 6, PAL["gold_mid"])
    px(img, cx - 16, cy + 4, PAL["gold_bright"])
    # Thick tousled hair
    ellipse(img, cx, cy - 11, 15, 7, PAL["beard_dark"])
    ellipse(img, cx - 2, cy - 12, 13, 5, PAL["beard_mid"])
    ellipse(img, cx - 4, cy - 14, 7, 2.5, PAL["beard_light"])
    # Messy hair locks on sides
    rect(img, cx - 16, cy - 10, cx - 12, cy - 1, PAL["beard_dark"])
    rect(img, cx + 12, cy - 10, cx + 16, cy - 1, PAL["beard_dark"])
    rect(img, cx - 12, cy - 10, cx - 6, cy - 7, PAL["beard_mid"])
    rect(img, cx + 5, cy - 10, cx + 11, cy - 7, PAL["beard_mid"])
    # Subtle scar over right eyebrow for tavern-veteran grit
    px(img, cx + 7, cy - 7, PAL["skin_shadow"])
    px(img, cx + 6, cy - 6, PAL["cheek"])

    return upscale_2x(img)


# -------------------------------------------------------------------------
# LAYER 2: FOREGROUND TAVERN TABLE (y=88..144 on art grid -> y=176..288 on 512x288)
# Sits IN FRONT OF character! Clean planks, zero noise.
# -------------------------------------------------------------------------
def build_layer2_table():
    img = new_canvas(AW, AH)
    top_y = 88
    # Top beveled edge of table (clean dark-to-warm oak)
    hline(img, 0, AW, top_y, PAL["wood_void"])
    hline(img, 0, AW, top_y + 1, PAL["wood_warm"])
    hline(img, 0, AW, top_y + 2, PAL["wood_light"])
    rect(img, 0, top_y + 3, AW, AH, PAL["wood_mid"])

    # Horizontal plank seams with subtle depth shading (clean pixel art!)
    planks = [(top_y + 3, 102), (103, 118), (119, 134), (135, AH)]
    for idx, (py0, py1) in enumerate(planks):
        base = PAL["wood_mid"] if idx % 2 == 0 else PAL["wood_warm"]
        rect(img, 0, py0, AW, py1, base)
        hline(img, 0, AW, py0, PAL["wood_light"] if idx % 2 else PAL["wood_warm"])
        hline(img, 0, AW, py1 - 1, PAL["wood_dark"])
        if py1 < AH:
            hline(img, 0, AW, py1, PAL["wood_void"])

    # Subtle vertical plank joins & iron studs
    joins = [(38, 91, 102), (212, 91, 102), (62, 103, 118), (198, 103, 118), (30, 119, 134), (226, 119, 134)]
    for jx, jy0, jy1 in joins:
        vline(img, jx, jy0, jy1, PAL["wood_dark"])
        # Two tiny iron nails near join
        px(img, jx - 2, jy0 + 3, PAL["steel_dark"])
        px(img, jx + 2, jy0 + 3, PAL["steel_dark"])
        px(img, jx - 2, jy1 - 4, PAL["steel_dark"])
        px(img, jx + 2, jy1 - 4, PAL["steel_dark"])

    # Subtle horizontal wood grain streaks (very clean, intentional, sparse!)
    streaks = [
        (10, 95, 28), (170, 94, 195), (218, 97, 245),
        (14, 110, 42), (206, 109, 238),
        (6, 126, 26), (220, 125, 250),
    ]
    for sx0, sy, sx1 in streaks:
        hline(img, sx0, sx1, sy, PAL["wood_dark"])

    return upscale_2x(img)


# -------------------------------------------------------------------------
# LAYER 3A: RAZOR-SHARP MINESWEEPER BOARD (native 512x288 for ultra-clean cells!)
# Uses EXACT Game_Cells colors, lantern flags, spiky mines, and mossy oak frame!
# -------------------------------------------------------------------------
def draw_mini_lantern_flag(img, cx, cy):
    """Draw the exact Mines Leader glowing lantern flag (from Game_Cells.aseprite) cleanly."""
    # Base & cap
    rect(img, cx - 4, cy + 5, cx + 5, cy + 7, PAL["steel_dark"])
    rect(img, cx - 3, cy + 4, cx + 4, cy + 5, PAL["steel_mid"])
    rect(img, cx - 5, cy - 6, cx + 6, cy - 4, PAL["steel_dark"])
    rect(img, cx - 4, cy - 7, cx + 5, cy - 6, PAL["steel_mid"])
    # Glass chamber
    rect(img, cx - 3, cy - 4, cx + 4, cy + 4, PAL["moon_bright"])
    vline(img, cx - 4, cy - 4, cy + 4, PAL["steel_dark"])
    vline(img, cx + 4, cy - 4, cy + 4, PAL["steel_dark"])
    # Warm candle core inside lantern
    rect(img, cx - 1, cy - 2, cx + 2, cy + 3, PAL["gold_mid"])
    rect(img, cx, cy - 3, cx + 1, cy + 1, PAL["gold_bright"])

def draw_mini_mine(img, cx, cy):
    """Draw the exact Mines Leader spiky iron/red mine cleanly."""
    # Spikes
    rect(img, cx - 6, cy - 1, cx + 7, cy + 2, PAL["bone"])
    rect(img, cx - 1, cy - 6, cx + 2, cy + 7, PAL["bone"])
    for dx, dy in [(-4, -4), (4, -4), (-4, 4), (4, 4)]:
        rect(img, cx + dx - 1, cy + dy - 1, cx + dx + 2, cy + dy + 2, PAL["steel_light"])
    # Spherical body
    ellipse(img, cx, cy, 4.8, 4.8, PAL["mine_dark"])
    ellipse(img, cx, cy - 1, 3.6, 3.6, PAL["mine_red"])
    rect(img, cx - 2, cy - 2, cx + 1, cy, PAL["mine_orange"])
    px(img, cx - 1, cy - 2, PAL["gold_bright"])

def draw_pixel_digit(img, cx, cy, digit, col):
    glyphs = {
        "1": [
            " 1 ",
            "11 ",
            " 1 ",
            " 1 ",
            "111",
        ],
        "2": [
            "111",
            "  1",
            "111",
            "1  ",
            "111",
        ],
    }
    g = glyphs[digit]
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            if ch == "1":
                rect(img, cx - 3 + c * 2, cy - 5 + r * 2, cx - 1 + c * 2, cy - 3 + r * 2, col)

def build_layer3_board():
    img = new_canvas(W, H)
    # Clean crisp 8x4 visible showcase grid on the table (centered at x=256, y=194..284)
    # Drawn with exact perspective-free or subtle beveled crisp pixel cells so ZERO aliasing/slop!
    cols, rows = 8, 4
    cell_w, cell_h = 22, 18
    bw = cols * cell_w
    bh = rows * cell_h
    bx0 = (W - bw) // 2
    by0 = 198
    bx1 = bx0 + bw
    by1 = by0 + bh

    # Drop shadow on table
    rect(img, bx0 - 10, by0 - 6, bx1 + 12, by1 + 12, (16, 19, 28, 130))

    # Carved dark-oak wooden frame (matching Game_UI_Plate!)
    rect(img, bx0 - 10, by0 - 10, bx1 + 10, by1 + 10, PAL["wood_void"])
    rect(img, bx0 - 8, by0 - 8, bx1 + 8, by1 + 8, PAL["wood_mid"])
    rect(img, bx0 - 6, by0 - 6, bx1 + 6, by1 + 6, PAL["wood_warm"])
    # Inner recess border
    rect(img, bx0 - 2, by0 - 2, bx1 + 2, by1 + 2, PAL["wood_void"])

    # Corner brass studs on frame
    for fx, fy in [(bx0 - 6, by0 - 6), (bx1 + 2, by0 - 6), (bx0 - 6, by1 + 2), (bx1 + 2, by1 + 2)]:
        rect(img, fx, fy, fx + 4, fy + 4, PAL["gold_mid"])
        rect(img, fx, fy, fx + 2, fy + 2, PAL["gold_light"])

    # Cells! (Exact Game_Cells palette: closed green #1C4629/#25532E, open brown #754937/#5B2A21)
    open_cells = {(2, 1): "1", (3, 1): "2", (4, 1): "1", (3, 2): "1", (4, 2): ""}
    flag_cells = {(2, 2), (5, 1)}
    mine_cells = {(1, 2), (6, 2)}

    for r in range(rows):
        for c in range(cols):
            x0 = bx0 + c * cell_w
            y0 = by0 + r * cell_h
            x1 = x0 + cell_w
            y1 = y0 + cell_h
            if (c, r) in open_cells:
                rect(img, x0, y0, x1, y1, PAL["wood_dark"])
                rect(img, x0 + 1, y0 + 1, x1 - 2, y1 - 2, PAL["wood_warm"])
                # Subtle corner rivets like Game_Cells open tile
                for rx, ry in [(x0 + 2, y0 + 2), (x1 - 4, y0 + 2), (x0 + 2, y1 - 4), (x1 - 4, y1 - 4)]:
                    rect(img, rx, ry, rx + 2, ry + 2, PAL["wood_mid"])
                num = open_cells[(c, r)]
                if num:
                    draw_pixel_digit(img, x0 + cell_w // 2, y0 + cell_h // 2, num, PAL["gold_light"])
            else:
                rect(img, x0, y0, x1, y1, PAL["green_void"])
                base_g = PAL["green_mid"] if (r + c) % 2 == 0 else PAL["green_dark"]
                rect(img, x0 + 1, y0 + 1, x1 - 2, y1 - 2, base_g)
                hline(img, x0 + 1, x1 - 2, y0 + 1, PAL["green_hi"])

            if (c, r) in flag_cells:
                draw_mini_lantern_flag(img, x0 + cell_w // 2, y0 + cell_h // 2 - 2)
            if (c, r) in mine_cells:
                draw_mini_mine(img, x0 + cell_w // 2, y0 + cell_h // 2)

    # Signature pixel moss tufts along frame corners (matching Game_UI_Plate!)
    moss_blobs = [
        (bx0 - 6, by1 + 2, 18, 6), (bx0 + 12, by1 + 4, 14, 5),
        (bx1 - 22, by0 - 8, 22, 6), (bx1 - 6, by0 - 4, 10, 8),
        (bx1 - 26, by1 + 3, 20, 5),
    ]
    for mx, my, mw, mh in moss_blobs:
        rect(img, mx, my, mx + mw, my + mh, PAL["green_dark"])
        rect(img, mx + 2, my, mx + mw - 4, my + mh - 2, PAL["moss_mid"])
        rect(img, mx + 4, my, mx + mw - 8, my + 2, PAL["moss_light"])

    return img


# -------------------------------------------------------------------------
# LAYER 3B: UNLIT CANDLE + SEPARATE 3-FRAME FLAME SPRITE (512x288)
# -------------------------------------------------------------------------
def build_layer3_candle_unlit():
    img = new_canvas(AW, AH)
    cx, base_y = 62, 104  # art grid -> (124, 208) on 512x288

    # Subtle contact shadow on table
    ellipse(img, cx, base_y + 1, 11, 3, (16, 19, 28, 120))
    # Brass saucer dish (flat shaded, NO glow!)
    ellipse(img, cx, base_y, 10, 3, PAL["gold_dark"])
    ellipse(img, cx, base_y - 1, 9, 2.5, PAL["gold_mid"])
    hline(img, cx - 5, cx + 5, base_y - 2, PAL["gold_light"])
    # Handle ring attached cleanly to left rim of saucer
    rect(img, cx - 12, base_y - 4, cx - 8, base_y, PAL["gold_dark"])
    rect(img, cx - 11, base_y - 4, cx - 8, base_y - 1, PAL["gold_mid"])
    rect(img, cx - 11, base_y - 3, cx - 9, base_y - 1, (0, 0, 0, 0))
    # Stem
    rect(img, cx - 2, base_y - 10, cx + 3, base_y - 1, PAL["gold_dark"])
    vline(img, cx - 1, base_y - 10, base_y - 1, PAL["gold_mid"])
    vline(img, cx, base_y - 9, base_y - 2, PAL["gold_light"])
    # Drip cup
    rect(img, cx - 5, base_y - 12, cx + 6, base_y - 10, PAL["gold_mid"])
    hline(img, cx - 4, cx + 5, base_y - 12, PAL["gold_light"])

    # Wax candle pillar (clean, unlit wax colors)
    rect(img, cx - 3, base_y - 26, cx + 4, base_y - 12, PAL["wax_shadow"])
    rect(img, cx - 2, base_y - 26, cx + 3, base_y - 12, PAL["wax_mid"])
    vline(img, cx - 1, base_y - 25, base_y - 13, PAL["wax_light"])
    # Melted wax drips
    rect(img, cx - 3, base_y - 24, cx - 2, base_y - 18, PAL["wax_light"])
    rect(img, cx + 2, base_y - 25, cx + 4, base_y - 20, PAL["wax_light"])
    # Dark wick
    vline(img, cx, base_y - 29, base_y - 26, PAL["void"])

    return upscale_2x(img)

def build_layer3_flame(frame_idx=0):
    """Pure flame sprite ONLY (no halo — lighting comes from the engine!)."""
    img = new_canvas(AW, AH)
    cx, wy = 62, 75  # right above wick at y=75 on 256x144 -> (124, 150) on 512x288
    sway = [-1, 0, 1][frame_idx % 3]
    tall = [0, 1, 0][frame_idx % 3]

    # Outer orange teardrop
    ellipse(img, cx, wy - 3, 2.6, 4.2 + tall, PAL["flame_out"])
    px(img, cx + sway, wy - 8 - tall, PAL["flame_out"])
    px(img, cx + sway, wy - 9 - tall, PAL["flame_mid"])
    # Mid yellow
    ellipse(img, cx, wy - 2, 1.8, 3.0, PAL["flame_mid"])
    # Bright core
    rect(img, cx, wy - 3, cx + 1, wy, PAL["flame_core"])
    px(img, cx, wy - 4, PAL["flame_core"])

    return upscale_2x(img)


# -------------------------------------------------------------------------
# LAYER 3C: WOODEN ALE MUG (movable prop on right side of table) - UNLIT
# -------------------------------------------------------------------------
def build_layer3_mug():
    img = new_canvas(AW, AH)
    cx, by = 198, 108  # art grid -> (396, 216) on 512x288

    # Contact shadow
    ellipse(img, cx, by + 1, 10, 3, (16, 19, 28, 120))
    # Handle on right
    rect(img, cx + 8, by - 16, cx + 14, by - 4, PAL["wood_dark"])
    rect(img, cx + 9, by - 15, cx + 13, by - 5, PAL["wood_warm"])
    rect(img, cx + 8, by - 13, cx + 11, by - 7, (0, 0, 0, 0))
    # Tankard wooden body
    rect(img, cx - 8, by - 20, cx + 9, by + 1, PAL["wood_dark"])
    rect(img, cx - 7, by - 20, cx + 8, by, PAL["wood_mid"])
    # Staves & highlight
    for sx in [cx - 4, cx, cx + 4]:
        vline(img, sx, by - 19, by, PAL["wood_dark"])
    vline(img, cx - 6, by - 19, by - 1, PAL["wood_warm"])
    vline(img, cx - 2, by - 19, by - 1, PAL["wood_warm"])
    # Iron bands
    for iy in [by - 15, by - 5]:
        rect(img, cx - 8, iy, cx + 9, iy + 3, PAL["steel_dark"])
        hline(img, cx - 7, cx + 8, iy, PAL["steel_mid"])
        hline(img, cx - 5, cx, iy, PAL["steel_light"])
    # Creamy ale foam spilling slightly
    ellipse(img, cx, by - 21, 8, 3, PAL["wax_shadow"])
    ellipse(img, cx, by - 22, 7, 2.5, PAL["wax_light"])
    rect(img, cx + 2, by - 20, cx + 5, by - 14, PAL["wax_light"])
    rect(img, cx + 3, by - 14, cx + 4, by - 12, PAL["wax_mid"])

    return upscale_2x(img)


# -------------------------------------------------------------------------
# LAYER 3D: FANNED MINES LEADER CARD BACKS + LOOSE MINE/LANTERN (512x288) - UNLIT
# -------------------------------------------------------------------------
def draw_card_back(img, x0, y0, variant="green"):
    """Draw a crisp miniature Mines Leader card back (28x38 px on 512x288)."""
    cw, ch = 28, 38
    border = PAL["wood_warm"] if variant == "green" else PAL["mine_red"]
    inner = PAL["green_dark"] if variant == "green" else PAL["navy_deep"]
    lattice = PAL["green_mid"] if variant == "green" else PAL["burg_dark"]
    ring = PAL["gold_mid"] if variant == "green" else PAL["mine_red"]

    # Shadow
    rect(img, x0 + 2, y0 + 2, x0 + cw + 2, y0 + ch + 2, (16, 19, 28, 120))
    # Outer wood/red border
    rect(img, x0, y0, x0 + cw, y0 + ch, PAL["wood_void"])
    rect(img, x0 + 2, y0 + 2, x0 + cw - 2, y0 + ch - 2, border)
    rect(img, x0 + 4, y0 + 4, x0 + cw - 4, y0 + ch - 4, inner)
    # Diamond lattice pattern
    for yy in range(y0 + 6, y0 + ch - 6, 4):
        for xx in range(x0 + 6, x0 + cw - 6, 4):
            if ((xx + yy) // 4) % 2 == 0:
                rect(img, xx, yy, xx + 2, yy + 2, lattice)
    # Center emblem medallion
    mcx, mcy = x0 + cw // 2, y0 + ch // 2
    ellipse(img, mcx, mcy, 7, 7, ring)
    ellipse(img, mcx, mcy, 5, 5, inner)
    ellipse(img, mcx, mcy, 3, 3, PAL["gold_light"] if variant == "green" else PAL["mine_orange"])

def build_layer3_cards():
    img = new_canvas(W, H)
    # 3 crisp fanned Mines Leader cards on left side of table
    draw_card_back(img, 36, 224, "navy")
    draw_card_back(img, 54, 232, "green")
    draw_card_back(img, 74, 240, "green")
    # One spare spiky mine & lantern prop resting beside the board
    draw_mini_mine(img, 420, 248)
    draw_mini_lantern_flag(img, 446, 242)
    return img


# -------------------------------------------------------------------------
# ENGINE LIGHTING SIMULATION (simulates lightweight Unity 2D pixel light shader!)
# -------------------------------------------------------------------------
def apply_engine_lighting(scene_rgb, mode="act1_warm", flicker=0.0, flame_img=None):
    """
    Takes the composited UNLIT scene (512x288x4) and applies lightweight engine lighting:
    - Ambient tint
    - Stepped pixel radial candle light (warm amber in Act 1, eerie violet-emerald in Act 3)
    - Cool moonlight spill from left arched window
    - Emissive flame layer added cleanly on top (unaffected by dark ambient!)
    """
    h, w, _ = scene_rgb.shape
    base = scene_rgb[..., :3].astype(np.float32) / 255.0

    # Quantized pixel coordinates (stepped on 2x2 grid for authentic pixel-art light rings!)
    yy, xx = np.mgrid[0:h, 0:w]
    qx = (xx // 2) * 2
    qy = (yy // 2) * 2

    # Candle position on 512x288
    lx, ly = 124.0, 146.0
    dist = np.sqrt((qx - lx) ** 2 + ((qy - ly) * 1.15) ** 2)

    # Window moonlight spill from left (x=44, y=105)
    wx, wy = 44.0, 105.0
    wdist = np.sqrt(((qx - wx) * 0.9) ** 2 + (qy - wy) ** 2)
    # Subtle 2x2 Bayer ordered dither on the 2x2 pixel grid for authentic retro pixel lighting!
    bayer2 = np.array([[0.0, 0.5], [0.75, 0.25]], dtype=np.float32)
    dither = bayer2[(yy // 2) % 2, (xx // 2) % 2] - 0.375

    def quant_band(val, steps):
        return np.clip(np.floor(val * steps + dither * 0.7) / steps, 0.0, 1.0)

    moon = quant_band(np.clip(1.0 - wdist / 150.0, 0.0, 1.0), 5.0)

    if mode == "act1_warm":
        ambient = np.array([0.36, 0.37, 0.48], dtype=np.float32)
        radius = 250.0 + flicker * 14.0
        falloff = np.clip(1.0 - dist / radius, 0.0, 1.0) ** 1.35
        bands = quant_band(falloff, 9.0)
        light_col = np.array([1.22, 0.90, 0.50], dtype=np.float32) * (1.0 + flicker * 0.08)
        moon_col = np.array([0.16, 0.28, 0.42], dtype=np.float32)
        board_dist = np.sqrt(((qx - 256.0) * 0.75) ** 2 + (qy - 210.0) ** 2)
        board_fill = quant_band(np.clip(1.0 - board_dist / 195.0, 0.0, 1.0), 5.0)
        light_map = ambient + bands[..., None] * light_col + moon[..., None] * moon_col + board_fill[..., None] * np.array([0.28, 0.22, 0.14])
        glow_col = np.array([1.0, 0.72, 0.32], dtype=np.float32)
    else:  # act3_cursed (exact same unlit sprites, cursed tavern mood!)
        ambient = np.array([0.24, 0.22, 0.38], dtype=np.float32)
        radius = 245.0 + flicker * 16.0
        falloff = np.clip(1.0 - dist / radius, 0.0, 1.0) ** 1.35
        bands = quant_band(falloff, 9.0)
        light_col = np.array([0.85, 0.48, 1.35], dtype=np.float32) * (1.0 + flicker * 0.10)
        moon_col = np.array([0.10, 0.32, 0.30], dtype=np.float32)
        board_dist = np.sqrt(((qx - 256.0) * 0.75) ** 2 + (qy - 210.0) ** 2)
        board_fill = quant_band(np.clip(1.0 - board_dist / 195.0, 0.0, 1.0), 5.0)
        light_map = ambient + bands[..., None] * light_col + moon[..., None] * moon_col + board_fill[..., None] * np.array([0.14, 0.32, 0.26])
        glow_col = np.array([0.65, 0.35, 1.0], dtype=np.float32)

    lit = base * light_map

    # Tiny crisp additive bloom right around candle flame (engine additive sprite)
    bloom = np.clip(1.0 - dist / (46.0 + flicker * 4.0), 0.0, 1.0) ** 2.0
    bloom = np.floor(bloom * 4.0) / 4.0 * 0.32
    lit = lit + bloom[..., None] * glow_col

    # Vignette edges softly
    vx = (qx - w * 0.5) / (w * 0.5)
    vy = (qy - h * 0.5) / (h * 0.5)
    vig = 1.0 - np.clip((vx * vx + vy * vy - 0.55) * 0.45, 0.0, 0.55)
    lit = np.clip(lit * vig[..., None], 0.0, 1.0)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(lit * 255.0).astype(np.uint8)
    out[..., 3] = 255

    # Composite emissive candle flame ON TOP of lighting (so flame always glows bright!)
    if flame_img is not None:
        if mode == "act3_cursed":
            # Shift flame to eerie arcane violet-cyan in Act 3!
            fl = flame_img.copy()
            mask = fl[..., 3] > 0
            r, g, b = fl[..., 0].copy(), fl[..., 1].copy(), fl[..., 2].copy()
            fl[..., 0][mask] = np.clip(b[mask] * 0.8 + 110, 0, 255).astype(np.uint8)
            fl[..., 1][mask] = np.clip(g[mask] * 0.75 + 40, 0, 255).astype(np.uint8)
            fl[..., 2][mask] = np.clip(r[mask], 0, 255).astype(np.uint8)
            out = alpha_over(out, fl)
        else:
            out = alpha_over(out, flame_img)

    return out


def compose_scene(bg, mentor, table, board, candle, mug, cards):
    c = bg.copy()
    c = alpha_over(c, mentor)
    c = alpha_over(c, table)
    c = alpha_over(c, board)
    c = alpha_over(c, candle)
    c = alpha_over(c, mug)
    c = alpha_over(c, cards)
    return c


def main():
    print("Building clean 512x288 modular layers...")
    l0_bg = build_layer0_bg()
    l1_idle0 = build_layer1_mentor("idle_0")
    l1_idle1 = build_layer1_mentor("idle_1")
    l1_wink = build_layer1_mentor("wink")
    l2_table = build_layer2_table()
    l3_board = build_layer3_board()
    l3_candle = build_layer3_candle_unlit()
    l3_flames = [build_layer3_flame(i) for i in range(3)]
    l3_mug = build_layer3_mug()
    l3_cards = build_layer3_cards()

    # Save every individual unlit layer cleanly at native 512x288!
    save_png(os.path.join(LAYERS_DIR, "00_tavern_bg_unlit.png"), l0_bg)
    save_png(os.path.join(LAYERS_DIR, "01_mentor_idle_0.png"), l1_idle0)
    save_png(os.path.join(LAYERS_DIR, "01_mentor_idle_1.png"), l1_idle1)
    save_png(os.path.join(LAYERS_DIR, "01_mentor_wink.png"), l1_wink)
    save_png(os.path.join(LAYERS_DIR, "02_table_fg_unlit.png"), l2_table)
    save_png(os.path.join(LAYERS_DIR, "03_board_unlit.png"), l3_board)
    save_png(os.path.join(LAYERS_DIR, "04_candle_unlit.png"), l3_candle)
    for i, fl in enumerate(l3_flames):
        save_png(os.path.join(LAYERS_DIR, f"04_candle_flame_{i}.png"), fl)
    save_png(os.path.join(LAYERS_DIR, "05_mug_unlit.png"), l3_mug)
    save_png(os.path.join(LAYERS_DIR, "06_cards_props_unlit.png"), l3_cards)

    # Save static previews (unlit vs Act 1 lit vs Act 3 cursed)
    unlit_comp = compose_scene(l0_bg, l1_wink, l2_table, l3_board, l3_candle, l3_mug, l3_cards)
    unlit_with_flame = alpha_over(unlit_comp, l3_flames[1])
    save_png(os.path.join(OUT_DIR, "preview_unlit_512x288.png"), unlit_with_flame)

    act1_lit = apply_engine_lighting(unlit_comp, "act1_warm", 0.0, l3_flames[1])
    save_png(os.path.join(OUT_DIR, "preview_act1_lit_512x288.png"), act1_lit)

    act3_lit = apply_engine_lighting(unlit_comp, "act3_cursed", 0.0, l3_flames[1])
    save_png(os.path.join(OUT_DIR, "preview_act3_cursed_512x288.png"), act3_lit)

    # Build 24 frames (3 seconds @ 8fps) of live animation: breathing, winking, flickering candle & light!
    mentor_seq = (
        [l1_idle0] * 4 + [l1_idle1] * 4 +
        [l1_wink] * 8 +
        [l1_idle0] * 4 + [l1_idle1] * 4
    )
    flicker_seq = [0.0, 0.35, -0.25, 0.15, 0.5, -0.15, 0.25, -0.35] * 3
    for i in range(24):
        comp = compose_scene(l0_bg, mentor_seq[i], l2_table, l3_board, l3_candle, l3_mug, l3_cards)
        lit = apply_engine_lighting(comp, "act1_warm", flicker_seq[i], l3_flames[i % 3])
        save_png(os.path.join(FRAMES_DIR, f"frame_{i:02d}.png"), lit)

    # Build a clean 2x2 layer breakdown sheet (upscaled crisp for inspection)
    # Top-left: BG only | Top-right: BG + Mentor | Bottom-left: + Table + Props (unlit) | Bottom-right: + Engine 2D Light
    step1 = l0_bg
    step2 = alpha_over(l0_bg, l1_wink)
    step3 = unlit_with_flame
    step4 = act1_lit
    grid = np.zeros((H * 2 + 8, W * 2 + 8, 4), dtype=np.uint8)
    grid[:, :] = PAL["void"]
    grid[0:H, 0:W] = step1
    grid[0:H, W + 8:W * 2 + 8] = step2
    grid[H + 8:H * 2 + 8, 0:W] = step3
    grid[H + 8:H * 2 + 8, W + 8:W * 2 + 8] = step4
    save_png(os.path.join(OUT_DIR, "layers_progression_4step.png"), grid)

    print("Done! Saved all layers & previews to", OUT_DIR)

if __name__ == "__main__":
    main()
