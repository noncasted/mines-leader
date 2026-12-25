#!/usr/bin/env python3
"""
Clean modular 512x288 pixel-art layers + animated engine-lighting previews for
Scene 1 Shot 1 ("Snowy Night Tavern Exterior") and Shot 2 ("Tournament Poster at the Door").
Reuses the exact Mines Leader palette and non-Santa medieval Mentor from build_slice.py.
"""

import math
import os
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
sys.path.insert(0, OUT_DIR)
from build_slice import (
    W, H, AW, AH, PAL, hex_rgba,
    save_png, upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
)

# Extra snow/winter & gold accents strictly harmonized with the Mines Leader palette
XPAL = {
    "snow_deep":   hex_rgba("#2B3D5C"),
    "snow_mid":    hex_rgba("#5A7496"),
    "snow_light":  hex_rgba("#99B3CC"),
    "snow_bright": hex_rgba("#D6E2EC"),
    "cloak_dark":  hex_rgba("#1A2438"),
    "cloak_mid":   hex_rgba("#2A3D59"),
    "cloak_hi":    hex_rgba("#415C7E"),
    "parch_dark":  hex_rgba("#9E8360"),
    "parch_mid":   hex_rgba("#D4BC94"),
    "parch_light": hex_rgba("#EBD9B5"),
    "bubble_edge": hex_rgba("#1E2436"),
    "bubble_fill": hex_rgba("#F2EBD9"),
    "violet_dark": hex_rgba("#4A257A"),
    "violet_mid":  hex_rgba("#8A4CE0"),
    "violet_hi":   hex_rgba("#C79BFF"),
    "teal_glow":   hex_rgba("#3CE08C"),
}

def line(img, x0, y0, x1, y1, col, thick=1):
    steps = max(abs(int(x1 - x0)), abs(int(y1 - y0)), 1)
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        if thick == 1:
            px(img, x, y, col)
        else:
            rect(img, x, y, x + thick, y + thick, col)

def bayer_quant(val, steps, yy, xx):
    bayer2 = np.array([[0.0, 0.5], [0.75, 0.25]], dtype=np.float32)
    dither = bayer2[(yy // 2) % 2, (xx // 2) % 2] - 0.375
    return np.clip(np.floor(val * steps + dither * 0.7) / steps, 0.0, 1.0)


# =========================================================================
# SHOT 1: SNOWY NIGHT TAVERN EXTERIOR (512x288)
# =========================================================================
def s1_layer0_sky_forest():
    img = new_canvas(AW, AH)
    # Midnight sky gradient in 4 crisp horizontal bands
    rect(img, 0, 0, AW, 28, PAL["void"])
    rect(img, 0, 28, AW, 58, PAL["navy_deep"])
    rect(img, 0, 58, AW, 90, PAL["slate_dark"])
    rect(img, 0, 90, AW, AH, XPAL["snow_deep"])

    # Crescent moon in upper-left sky
    ellipse(img, 42, 22, 7, 7, XPAL["snow_bright"])
    ellipse(img, 45, 20, 6, 6, PAL["void"])

    # Crisp pixel stars
    stars = [(16, 12), (66, 14), (92, 8), (118, 22), (146, 10), (186, 16), (218, 12), (240, 24), (80, 32), (26, 40)]
    for sx, sy in stars:
        px(img, sx, sy, XPAL["snow_light"])

    # Distant dark pine tree silhouettes across horizon
    pines = [
        (10, 88, 26), (26, 86, 32), (44, 90, 24), (62, 87, 30),
        (82, 91, 22), (102, 89, 26), (218, 88, 30), (236, 85, 34), (250, 90, 24)
    ]
    for tx, ty, th in pines:
        for row in range(th):
            half_w = max(1, (row * 10) // th + (row % 5 == 0))
            hline(img, tx - half_w, tx + half_w + 1, ty - th + row, PAL["void"])
            if row % 6 == 2 and half_w > 2:
                hline(img, tx - half_w + 1, tx + half_w - 1, ty - th + row, XPAL["snow_deep"])

    # Rolling snowy ground & winding trodden path toward tavern door (x=154, y=104)
    ellipse(img, 50, 128, 95, 36, XPAL["snow_mid"])
    ellipse(img, 195, 132, 105, 38, XPAL["snow_mid"])
    ellipse(img, 130, 136, 145, 28, XPAL["snow_light"])
    # Path leading from bottom-left (x=40, y=144) up to tavern steps (x=154, y=105)
    for i in range(42):
        t = i / 41.0
        px_c = int(38 + t * 116 + math.sin(t * 3.1) * 10)
        py_c = int(143 - t * 38)
        pw = int(18 - t * 8)
        hline(img, px_c - pw, px_c + pw, py_c, XPAL["snow_mid"])
        hline(img, px_c - pw + 2, px_c + pw - 2, py_c, XPAL["snow_deep"])

    # Bare gnarled winter tree on far left framing composition
    rect(img, 4, 40, 14, 118, PAL["wood_void"])
    vline(img, 12, 42, 116, PAL["wood_dark"])
    line(img, 12, 54, 40, 34, PAL["wood_void"], 2)
    line(img, 24, 44, 34, 24, PAL["wood_void"], 1)
    line(img, 12, 66, 36, 56, PAL["wood_void"], 1)
    # Snow cap on left branches
    line(img, 12, 53, 39, 33, XPAL["snow_light"], 1)

    return upscale_2x(img)


def s1_layer1_tavern():
    img = new_canvas(AW, AH)
    # Two-story medieval stone-and-timber tavern (x=126..232, y=32..106)
    # Stone foundation & first floor wall
    rect(img, 134, 72, 224, 106, PAL["slate_dark"])
    # Foundation stones
    rect(img, 132, 96, 226, 106, PAL["slate_mid"])
    for sx in range(134, 226, 10):
        vline(img, sx, 96, 106, PAL["void"])
    hline(img, 132, 226, 96, PAL["void"])
    hline(img, 132, 226, 101, PAL["void"])

    # Side gable / right wing wall (slightly darker for 3D depth)
    rect(img, 190, 72, 224, 106, PAL["navy_deep"])
    rect(img, 190, 96, 226, 106, PAL["slate_dark"])

    # Second floor plaster & timber overhang (slightly wider!)
    rect(img, 130, 50, 192, 74, PAL["wax_shadow"])
    rect(img, 192, 54, 226, 74, PAL["slate_light"])
    # Timber beams (half-timber medieval framing)
    for tx in [130, 146, 174, 190, 223]:
        rect(img, tx, 50, tx + 3, 105, PAL["wood_dark"])
        vline(img, tx + 1, 50, 105, PAL["wood_mid"])
    for ty in [50, 72, 95]:
        rect(img, 129, ty, 226, ty + 3, PAL["wood_dark"])
        hline(img, 130, 225, ty + 1, PAL["wood_mid"])
    # Diagonal half-timber braces on upper front gable
    line(img, 132, 71, 146, 53, PAL["wood_dark"], 2)
    line(img, 190, 71, 176, 53, PAL["wood_dark"], 2)

    # Front triangular gable peak (x=128..194, apex at x=161, y=28)
    for row in range(24):
        y = 28 + row
        hw = int((row / 23.0) * 33)
        hline(img, 161 - hw, 161 + hw + 1, y, PAL["wax_shadow"])
    # Stone chimney rising from roof (x=184..198, y=18..48)
    rect(img, 184, 20, 198, 48, PAL["slate_mid"])
    rect(img, 182, 18, 200, 22, PAL["slate_light"])
    for cy in [26, 32, 38]:
        hline(img, 184, 198, cy, PAL["void"])
    hline(img, 183, 199, 17, XPAL["snow_bright"])

    # Heavy snow-covered pitched roofs (front gable + right side roof)
    # Right side roof slope
    for row in range(26):
        y = 32 + row
        x0 = 164 + row // 2
        x1 = 216 + row // 2
        hline(img, x0, x1, y, XPAL["snow_mid"])
        if row < 16:
            hline(img, x0 + 2, x1 - 4, y, XPAL["snow_light"])
        if row < 6:
            hline(img, x0 + 2, x1 - 6, y, XPAL["snow_bright"])
    # Front gable roof eaves (thick dark wood + fluffy snow cap)
    for row in range(28):
        y = 24 + row
        hw = int((row / 27.0) * 39)
        rect(img, 161 - hw - 2, y, 161 - hw + 3, y + 3, PAL["wood_void"])
        rect(img, 161 + hw - 2, y, 161 + hw + 3, y + 3, PAL["wood_void"])
        rect(img, 161 - hw - 1, y - 3, 161 - hw + 3, y + 1, XPAL["snow_light"])
        rect(img, 161 + hw - 2, y - 3, 161 + hw + 2, y + 1, XPAL["snow_bright"])
    # Icicles hanging from roof eaves
    for ix, ilen in [(126, 5), (132, 3), (194, 6), (204, 4), (222, 5)]:
        vline(img, ix, 56, 56 + ilen, XPAL["snow_bright"])

    # Heavy oak front door (x=151..169, y=79..104) + stone steps
    rect(img, 151, 79, 169, 104, PAL["wood_void"])
    rect(img, 153, 81, 167, 104, PAL["wood_mid"])
    for dx in [156, 160, 164]:
        vline(img, dx, 81, 104, PAL["wood_dark"])
    # Iron hinges & handle
    rect(img, 153, 86, 159, 88, PAL["steel_dark"])
    rect(img, 153, 96, 159, 98, PAL["steel_dark"])
    rect(img, 164, 92, 166, 94, PAL["gold_mid"])
    # Steps
    rect(img, 148, 104, 172, 107, PAL["slate_light"])
    rect(img, 146, 107, 174, 109, XPAL["snow_light"])

    # Warm-paned mullioned windows (flat warm interior glass — engine adds the glow!)
    windows = [
        (154, 54, 168, 67),  # upper front
        (174, 80, 186, 92),  # lower right-front
        (202, 80, 214, 92),  # lower side wing
        (203, 57, 213, 67),  # upper side wing
    ]
    for wx0, wy0, wx1, wy1 in windows:
        rect(img, wx0 - 1, wy0 - 1, wx1 + 1, wy1 + 1, PAL["wood_void"])
        rect(img, wx0, wy0, wx1, wy1, PAL["gold_mid"])
        rect(img, wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, PAL["gold_light"])
        # Mullion cross
        vline(img, (wx0 + wx1) // 2, wy0, wy1, PAL["wood_dark"])
        hline(img, wx0, wx1, (wy0 + wy1) // 2, PAL["wood_dark"])
        # Snow sill
        hline(img, wx0 - 1, wx1 + 1, wy1 + 1, XPAL["snow_bright"])

    # Iron sign bracket sticking out left from upper tavern wall (x=108..131, y=56)
    hline(img, 108, 131, 56, PAL["void"])
    line(img, 120, 56, 130, 64, PAL["void"], 1)

    return upscale_2x(img)


def s1_layer2_sign(swing=0):
    """Separate swinging tavern sign (golden crown over spiky iron mine)."""
    img = new_canvas(AW, AH)
    cx = 116 + swing
    # Chains
    vline(img, cx - 5, 57, 61, PAL["steel_mid"])
    vline(img, cx + 5, 57, 61, PAL["steel_mid"])
    # Wooden sign board
    rect(img, cx - 9, 61, cx + 10, 81, PAL["wood_void"])
    rect(img, cx - 8, 62, cx + 9, 80, PAL["wood_mid"])
    hline(img, cx - 7, cx + 8, 62, PAL["wood_warm"])
    # Tiny golden crown at top of sign
    rect(img, cx - 4, 66, cx + 5, 69, PAL["gold_mid"])
    px(img, cx - 4, 64, PAL["gold_light"])
    px(img, cx, 63, PAL["gold_light"])
    px(img, cx + 4, 64, PAL["gold_light"])
    # Tiny spiky iron mine beneath crown
    ellipse(img, cx, 74, 3.2, 3.2, PAL["steel_dark"])
    ellipse(img, cx, 74, 2.0, 2.0, PAL["steel_mid"])
    for dx, dy in [(-4, 0), (4, 0), (0, -4), (0, 4), (-3, -3), (3, -3), (-3, 3), (3, 3)]:
        px(img, cx + dx, 74 + dy, PAL["bone"])
    px(img, cx - 1, 73, PAL["gold_bright"])
    return upscale_2x(img)


def s1_layer3_walkers(step=0, x_shift=0):
    """Hooded player + non-Santa medieval fur-coated Mentor holding brass lantern (walking!)."""
    img = new_canvas(AW, AH)
    bob_m = 1 if step % 2 == 1 else 0
    bob_p = 1 if step % 2 == 0 else 0
    stride = [-2, 0, 2, 0][step % 4]

    # --- PLAYER (hooded navy traveler on left) ---
    px0 = 58 + x_shift
    py0 = 122 + bob_p
    # Shadow
    ellipse(img, px0, 126, 9, 2.5, (16, 19, 28, 120))
    # Legs/boots walking
    rect(img, px0 - 3 - stride // 2, py0 - 6, px0 - 1 - stride // 2, py0 + 3, PAL["wood_void"])
    rect(img, px0 + 1 + stride // 2, py0 - 6, px0 + 4 + stride // 2, py0 + 3, PAL["wood_dark"])
    # Cloak body
    rect(img, px0 - 6, py0 - 20, px0 + 6, py0 - 4, XPAL["cloak_dark"])
    rect(img, px0 - 4, py0 - 19, px0 + 5, py0 - 5, XPAL["cloak_mid"])
    vline(img, px0 + 4, py0 - 18, py0 - 6, XPAL["cloak_hi"])
    # Leather backpack
    rect(img, px0 - 9, py0 - 18, px0 - 4, py0 - 9, PAL["wood_mid"])
    rect(img, px0 - 8, py0 - 17, px0 - 5, py0 - 11, PAL["wood_warm"])
    # Hooded head (facing right)
    ellipse(img, px0 + 1, py0 - 25, 5.5, 5.5, XPAL["cloak_dark"])
    ellipse(img, px0 + 1, py0 - 25, 4.5, 4.5, XPAL["cloak_mid"])
    # Profile face peeking right
    rect(img, px0 + 3, py0 - 27, px0 + 6, py0 - 22, PAL["skin_mid"])
    px(img, px0 + 5, py0 - 26, PAL["void"])

    # --- FAT MENTOR (non-Santa: dark leather/wolf-fur coat, brown hair/beard, green vest, lantern!) ---
    mx0 = 88 + x_shift
    my0 = 122 + bob_m
    # Shadow
    ellipse(img, mx0, 126, 13, 3, (16, 19, 28, 125))
    # Boots walking
    rect(img, mx0 - 6 + stride // 2, my0 - 6, mx0 - 2 + stride // 2, my0 + 3, PAL["wood_void"])
    rect(img, mx0 + 2 - stride // 2, my0 - 6, mx0 + 6 - stride // 2, my0 + 3, PAL["wood_dark"])
    # Bulky dark-brown coat with bear/wolf fur trim
    ellipse(img, mx0, my0 - 14, 12, 12, PAL["coat_dark"])
    ellipse(img, mx0, my0 - 15, 10, 10, PAL["coat_mid"])
    # Green vest stripe & fur trim along hem
    rect(img, mx0 + 1, my0 - 20, mx0 + 5, my0 - 7, PAL["green_dark"])
    hline(img, mx0 - 10, mx0 + 10, my0 - 5, PAL["fur_mid"])
    hline(img, mx0 - 9, mx0 + 9, my0 - 6, PAL["fur_shadow"])
    # Fluffy wolf-fur collar
    ellipse(img, mx0, my0 - 24, 10, 4.5, PAL["fur_shadow"])
    ellipse(img, mx0, my0 - 25, 8.5, 3.5, PAL["fur_mid"])
    # Head (facing 3/4 right toward tavern, bare-headed chestnut hair + bushy dark-brown beard!)
    ellipse(img, mx0 + 1, my0 - 30, 6, 6, PAL["skin_mid"])
    ellipse(img, mx0 + 1, my0 - 27, 6.5, 4.5, PAL["beard_mid"])
    ellipse(img, mx0, my0 - 34, 6.5, 3.2, PAL["beard_dark"])
    px(img, mx0 + 4, my0 - 31, PAL["void"])
    px(img, mx0 - 4, my0 - 29, PAL["gold_bright"])  # tiny gold earring!
    # Extended right arm holding brass lantern up!
    rect(img, mx0 + 7, my0 - 22, mx0 + 16, my0 - 17, PAL["coat_mid"])
    rect(img, mx0 + 14, my0 - 22, mx0 + 17, my0 - 17, PAL["fur_mid"])
    # Brass lantern hanging from hand (x=mx0+18, y=my0-17..my0-8)
    lx, ly = mx0 + 18, my0 - 14
    rect(img, lx - 3, ly - 4, lx + 4, ly - 2, PAL["gold_dark"])
    rect(img, lx - 3, ly + 4, lx + 4, ly + 6, PAL["gold_dark"])
    rect(img, lx - 2, ly - 2, lx + 3, ly + 4, PAL["gold_light"])
    rect(img, lx - 1, ly - 1, lx + 2, ly + 3, PAL["gold_bright"])
    vline(img, lx - 3, ly - 2, ly + 4, PAL["void"])
    vline(img, lx + 3, ly - 2, ly + 4, PAL["void"])

    return upscale_2x(img), (lx * 2, ly * 2)


def s1_layer4_fg_fence():
    img = new_canvas(AW, AH)
    # Snowy rustic fence posts in bottom-left and bottom-right foreground for depth
    # Left fence
    for fx, fy in [(10, 118), (32, 124)]:
        rect(img, fx, fy, fx + 5, fy + 24, PAL["wood_dark"])
        vline(img, fx + 1, fy, fy + 24, PAL["wood_mid"])
        rect(img, fx - 1, fy - 2, fx + 6, fy + 1, XPAL["snow_bright"])
    line(img, 0, 124, 34, 131, PAL["wood_dark"], 3)
    line(img, 0, 123, 34, 130, XPAL["snow_light"], 1)
    # Right fence + snow mound
    ellipse(img, 236, 144, 38, 16, XPAL["snow_mid"])
    ellipse(img, 240, 142, 30, 12, XPAL["snow_light"])
    for fx, fy in [(182, 130), (208, 122), (234, 116)]:
        rect(img, fx, fy, fx + 5, fy + 28, PAL["wood_dark"])
        vline(img, fx + 1, fy, fy + 28, PAL["wood_mid"])
        rect(img, fx - 1, fy - 2, fx + 6, fy + 1, XPAL["snow_bright"])
    line(img, 180, 138, 255, 118, PAL["wood_dark"], 3)
    line(img, 180, 137, 255, 117, XPAL["snow_light"], 1)
    return upscale_2x(img)


def s1_apply_lighting_and_snow(comp, lantern_xy, frame_idx):
    h, w, _ = comp.shape
    base = comp[..., :3].astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    qx, qy = (xx // 2) * 2, (yy // 2) * 2

    ambient = np.array([0.46, 0.52, 0.68], dtype=np.float32)  # crisp snowy night moonlight
    light_map = np.broadcast_to(ambient, (h, w, 3)).copy()

    # Warm amber lantern pool around Mentor's moving lantern
    lx, ly = lantern_xy
    flick = math.sin(frame_idx * 1.7) * 6.0
    ldist = np.sqrt((qx - lx) ** 2 + (qy - ly) ** 2)
    lband = bayer_quant(np.clip(1.0 - ldist / (110.0 + flick), 0.0, 1.0) ** 1.3, 6.0, yy, xx)
    light_map += lband[..., None] * np.array([1.05, 0.78, 0.36], dtype=np.float32)

    # Warm amber window glow pools around tavern windows
    win_centers = [(322, 121, 90.0), (360, 172, 95.0), (416, 172, 85.0), (416, 124, 65.0)]
    for wx, wy, wr in win_centers:
        wd = np.sqrt((qx - wx) ** 2 + (qy - wy) ** 2)
        wb = bayer_quant(np.clip(1.0 - wd / wr, 0.0, 1.0) ** 1.4, 5.0, yy, xx)
        light_map += wb[..., None] * np.array([0.85, 0.60, 0.25], dtype=np.float32)

    lit = np.clip(base * light_map, 0.0, 1.0)

    # Crisp falling pixel snow particles (engine ParticleSystem simulation!)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(lit * 255.0).astype(np.uint8)
    out[..., 3] = 255

    # Chimney smoke puffs drifting up-right (clean translucent alpha_over!)
    smoke_layer = new_canvas(w, h)
    for k in range(5):
        sy = (34 - ((frame_idx * 4 + k * 14) % 44))
        sx = 382 + ((frame_idx * 2 + k * 9) % 36)
        if sy > 2:
            ellipse(smoke_layer, sx, sy, 7 + k, 4 + k // 2, (110, 130, 160, 85 - k * 12))
    out = alpha_over(out, smoke_layer)

    # Falling snow (45 crisp 2x2 pixel flakes)
    rng = np.random.RandomState(42)
    sx0 = rng.randint(0, w, 55)
    sy0 = rng.randint(0, h, 55)
    spd = rng.randint(6, 14, 55)
    for i in range(55):
        fx = (sx0[i] + frame_idx * (spd[i] // 2)) % w
        fy = (sy0[i] + frame_idx * spd[i]) % h
        fx, fy = (fx // 2) * 2, (fy // 2) * 2
        rect(out, fx, fy, fx + 2, fy + 2, XPAL["snow_bright"])

    return out


# =========================================================================
# SHOT 2: TOURNAMENT POSTER AT THE DOOR (512x288)
# =========================================================================
def s2_layer0_wall_door():
    img = new_canvas(AW, AH)
    # Right side night sky peek
    rect(img, 0, 0, AW, AH, PAL["navy_deep"])
    for sx, sy in [(206, 16), (228, 12), (242, 26), (218, 36), (246, 48), (196, 22)]:
        px(img, sx, sy, XPAL["snow_light"])

    # Tavern exterior timber wall (x=0..186) + stone base (y=118..144)
    rect(img, 0, 0, 184, 120, PAL["wood_mid"])
    for x in range(0, 184, 14):
        vline(img, x, 0, 120, PAL["wood_dark"])
        vline(img, x + 1, 0, 120, PAL["wood_warm"])
    # Heavy oak door on far left (x=0..44)
    rect(img, 0, 12, 44, 144, PAL["wood_dark"])
    rect(img, 42, 10, 47, 144, PAL["wood_void"])
    for dx in [12, 26]:
        vline(img, dx, 14, 144, PAL["wood_void"])
    # Iron door hinges & handle
    for hy in [38, 102]:
        rect(img, 0, hy, 40, hy + 6, PAL["steel_dark"])
        hline(img, 0, 39, hy, PAL["steel_mid"])
        for rx in [10, 22, 34]:
            rect(img, rx, hy + 2, rx + 2, hy + 4, PAL["steel_light"])
    rect(img, 32, 70, 38, 84, PAL["steel_mid"])
    rect(img, 34, 73, 36, 81, PAL["wood_dark"])

    # Timber framing & snowy roof eave at top-right of wall
    rect(img, 174, 0, 186, 144, PAL["wood_dark"])
    vline(img, 176, 0, 144, PAL["wood_warm"])
    line(img, 140, 0, 196, 36, PAL["wood_void"], 5)
    line(img, 142, 0, 198, 34, XPAL["snow_bright"], 3)

    # Stone base & snow ledge
    rect(img, 46, 118, 184, 144, PAL["slate_dark"])
    for sx in range(48, 184, 18):
        vline(img, sx, 118, 144, PAL["void"])
    hline(img, 46, 184, 130, PAL["void"])
    rect(img, 46, 114, 176, 119, XPAL["snow_light"])
    hline(img, 46, 175, 114, XPAL["snow_bright"])

    # Iron wall torch sconce (x=104, y=42..68) - cleanly separated from player & bubble
    rect(img, 96, 52, 102, 62, PAL["steel_dark"])
    rect(img, 102, 55, 108, 58, PAL["steel_mid"])
    rect(img, 106, 44, 112, 60, PAL["wood_dark"])
    rect(img, 104, 40, 114, 46, PAL["steel_dark"])
    hline(img, 104, 114, 40, PAL["steel_mid"])

    return upscale_2x(img)


def s2_layer1_poster():
    """Ragged parchment tournament poster pinned with a dagger: Trophy + Coin Sack + 12 dots (0 text!)."""
    img = new_canvas(AW, AH)
    x0, y0, x1, y1 = 56, 36, 98, 98
    # Drop shadow
    rect(img, x0 + 2, y0 + 2, x1 + 2, y1 + 2, (16, 19, 28, 120))
    # Parchment body
    rect(img, x0, y0, x1, y1, XPAL["parch_dark"])
    rect(img, x0 + 2, y0 + 2, x1 - 2, y1 - 2, XPAL["parch_mid"])
    rect(img, x0 + 4, y0 + 4, x1 - 4, y1 - 4, XPAL["parch_light"])
    # Dagger pinned through top of poster!
    line(img, 78, 42, 92, 28, PAL["steel_light"], 2)
    line(img, 88, 30, 94, 36, PAL["gold_mid"], 2)
    line(img, 92, 28, 98, 22, PAL["wood_dark"], 3)

    # Golden Trophy Goblet icon (centered x=77, y=46..58)
    cx = 77
    rect(img, cx - 5, 45, cx + 6, 51, PAL["gold_mid"])
    rect(img, cx - 4, 46, cx + 4, 50, PAL["gold_light"])
    rect(img, cx - 7, 46, cx - 5, 49, PAL["gold_dark"])
    rect(img, cx + 6, 46, cx + 8, 49, PAL["gold_dark"])
    rect(img, cx - 1, 51, cx + 2, 55, PAL["gold_dark"])
    rect(img, cx - 4, 55, cx + 5, 57, PAL["gold_mid"])

    # Coin Sack + 2 gold coins (y=61..74)
    ellipse(img, cx - 2, 69, 6, 5.5, PAL["wood_warm"])
    ellipse(img, cx - 2, 68, 4.5, 4, PAL["wood_light"])
    rect(img, cx - 4, 62, cx + 1, 64, PAL["wood_dark"])
    ellipse(img, cx + 5, 72, 2.5, 1.5, PAL["gold_mid"])
    ellipse(img, cx + 6, 70, 2.5, 1.5, PAL["gold_light"])

    # 12 tournament dots (4x3 grid representing 12 rivals!)
    for r in range(3):
        for c in range(4):
            dx = x0 + 9 + c * 7
            dy = 79 + r * 5
            rect(img, dx, dy, dx + 3, dy + 3, PAL["wood_dark"])
            px(img, dx, dy, PAL["mine_red"] if (r == 2 and c == 3) else PAL["wood_mid"])

    return upscale_2x(img)


def s2_layer2_characters(point_phase=0):
    """Slender hooded traveler on left looking at poster; non-Santa Mentor on right pointing eagerly."""
    img = new_canvas(AW, AH)
    # --- PLAYER (profile looking left at poster, x=112..156, y=46..144) ---
    # Cloak & shoulders (connected smoothly to hood!)
    ellipse(img, 136, 124, 26, 38, XPAL["cloak_dark"])
    ellipse(img, 136, 122, 22, 34, XPAL["cloak_mid"])
    rect(img, 124, 80, 148, 100, XPAL["cloak_dark"])
    rect(img, 126, 80, 146, 100, XPAL["cloak_mid"])
    vline(img, 124, 86, 144, XPAL["cloak_hi"])
    # Hooded head in profile
    ellipse(img, 135, 68, 17, 19, XPAL["cloak_dark"])
    ellipse(img, 137, 68, 14, 16, XPAL["cloak_mid"])
    # Profile face peeking left
    rect(img, 117, 62, 125, 76, PAL["skin_mid"])
    px(img, 116, 68, PAL["skin_light"])  # nose
    rect(img, 119, 65, 121, 67, PAL["void"])  # eye looking at poster
    rect(img, 117, 58, 125, 63, PAL["beard_dark"])  # hair tuft under hood

    # --- NON-SANTA MENTOR (right side, x=166..256, y=42..144, hand on player's shoulder + pointing!) ---
    mx, my = 202, 64
    bob = 1 if point_phase == 1 else 0
    # Massive bear-fur coat torso
    ellipse(img, mx + 6, 124 + bob, 44, 42, PAL["coat_dark"])
    ellipse(img, mx + 6, 122 + bob, 38, 38, PAL["coat_mid"])
    # Green vest front + fur collar
    rect(img, mx - 8, 92 + bob, mx + 8, 144, PAL["green_dark"])
    ellipse(img, mx, 88 + bob, 26, 14, PAL["fur_shadow"])
    ellipse(img, mx, 86 + bob, 22, 11, PAL["fur_mid"])
    ellipse(img, mx - 4, 83 + bob, 14, 6, PAL["fur_light"])

    # Mentor's head (looking left-down toward player with big charismatic grin!)
    ellipse(img, mx, my + bob, 16, 17, PAL["skin_shadow"])
    ellipse(img, mx - 1, my - 1 + bob, 14, 15, PAL["skin_mid"])
    rect(img, mx - 10, my + 2 + bob, mx - 5, my + 5 + bob, PAL["cheek"])
    # Tousled dark-brown hair + scar + gold earring (0% Santa!)
    ellipse(img, mx + 1, my - 12 + bob, 16, 8, PAL["beard_dark"])
    ellipse(img, mx, my - 13 + bob, 13, 6, PAL["beard_mid"])
    rect(img, mx + 14, my + 2 + bob, mx + 16, my + 5 + bob, PAL["gold_bright"])
    # Bushy dark-brown beard & happy grin
    ellipse(img, mx - 2, my + 12 + bob, 15, 11, PAL["beard_dark"])
    ellipse(img, mx - 2, my + 11 + bob, 12, 8, PAL["beard_mid"])
    rect(img, mx - 8, my + 7 + bob, mx, my + 10 + bob, PAL["wood_void"])
    hline(img, mx - 7, mx - 1, my + 7 + bob, PAL["bone"])
    # Expressive eyes glancing left at poster/player
    rect(img, mx - 10, my - 5 + bob, mx - 4, my - 3 + bob, PAL["beard_dark"])
    rect(img, mx + 1, my - 5 + bob, mx + 7, my - 3 + bob, PAL["beard_dark"])
    rect(img, mx - 9, my - 2 + bob, mx - 5, my + 1 + bob, PAL["bone"])
    rect(img, mx - 9, my - 2 + bob, mx - 7, my + 1 + bob, PAL["void"])
    rect(img, mx + 1, my - 2 + bob, mx + 5, my + 1 + bob, PAL["bone"])
    rect(img, mx + 1, my - 2 + bob, mx + 3, my + 1 + bob, PAL["void"])

    # Mentor's hand resting warmly on player's shoulder
    ellipse(img, 148, 92 + bob, 8, 6, PAL["coat_dark"])
    ellipse(img, 146, 92 + bob, 6, 4.5, PAL["skin_mid"])

    # Mentor's pointing arm extending left toward the poster!
    px_shift = -3 if point_phase == 1 else 0
    rect(img, 164 + px_shift, 96 + bob, 198, 108 + bob, PAL["coat_mid"])
    rect(img, 160 + px_shift, 95 + bob, 168 + px_shift, 109 + bob, PAL["fur_mid"])
    # Pointing hand & index finger
    ellipse(img, 154 + px_shift, 101 + bob, 6, 5, PAL["skin_mid"])
    rect(img, 141 + px_shift, 98 + bob, 152 + px_shift, 101 + bob, PAL["skin_light"])

    return upscale_2x(img)


def s2_layer3_bubbles(show_mentor=True, show_player=False):
    """Crisp pixel-art thought/emote bubbles (zero words!)."""
    img = new_canvas(AW, AH)
    if show_mentor:
        bx, by = 214, 24
        # Cloud bubble
        ellipse(img, bx, by, 20, 12, XPAL["bubble_edge"])
        ellipse(img, bx, by, 18, 10, XPAL["bubble_fill"])
        # Trailing dots
        rect(img, bx - 10, by + 13, bx - 6, by + 16, XPAL["bubble_edge"])
        rect(img, bx - 9, by + 14, bx - 7, by + 15, XPAL["bubble_fill"])
        # Golden trophy icon inside bubble!
        rect(img, bx - 9, by - 5, bx - 1, by + 1, PAL["gold_mid"])
        rect(img, bx - 8, by - 4, bx - 2, by, PAL["gold_light"])
        rect(img, bx - 6, by + 1, bx - 4, by + 4, PAL["gold_dark"])
        rect(img, bx - 8, by + 4, bx - 2, by + 6, PAL["gold_mid"])
        # Plus golden coin stack beside it
        ellipse(img, bx + 7, by + 3, 4, 2, PAL["gold_dark"])
        ellipse(img, bx + 7, by + 1, 4, 2, PAL["gold_mid"])
        ellipse(img, bx + 7, by - 1, 4, 2, PAL["gold_light"])
        px(img, bx + 12, by - 5, PAL["gold_bright"])  # sparkle!

    if show_player:
        bx, by = 148, 30
        ellipse(img, bx, by, 12, 9, XPAL["bubble_edge"])
        ellipse(img, bx, by, 10, 7, XPAL["bubble_fill"])
        # Crisp pixel '?' inside
        rect(img, bx - 2, by - 4, bx + 3, by - 2, PAL["void"])
        rect(img, bx + 1, by - 2, bx + 3, by, PAL["void"])
        rect(img, bx - 1, by, bx + 1, by + 2, PAL["void"])
        rect(img, bx - 1, by + 4, bx + 1, by + 6, PAL["void"])

    return upscale_2x(img)


def s2_torch_flame(frame_idx=0):
    img = new_canvas(AW, AH)
    cx, wy = 109, 39
    sway = [-1, 0, 1][frame_idx % 3]
    ellipse(img, cx, wy - 4, 4, 6, PAL["flame_out"])
    px(img, cx + sway, wy - 11, PAL["flame_out"])
    ellipse(img, cx, wy - 3, 2.5, 4, PAL["flame_mid"])
    rect(img, cx - 1, wy - 4, cx + 1, wy, PAL["flame_core"])
    return upscale_2x(img)


def s2_apply_lighting(comp, flame_img, frame_idx):
    h, w, _ = comp.shape
    base = comp[..., :3].astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    qx, qy = (xx // 2) * 2, (yy // 2) * 2

    ambient = np.array([0.40, 0.46, 0.62], dtype=np.float32)
    flick = math.sin(frame_idx * 1.9) * 10.0
    tx, ty = 218.0, 72.0
    dist = np.sqrt((qx - tx) ** 2 + (qy - ty) ** 2)
    bands = bayer_quant(np.clip(1.0 - dist / (255.0 + flick), 0.0, 1.0) ** 1.25, 8.0, yy, xx)
    light_map = ambient + bands[..., None] * np.array([1.12, 0.82, 0.42], dtype=np.float32)

    lit = np.clip(base * light_map, 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(lit * 255.0).astype(np.uint8)
    out[..., 3] = 255
    out = alpha_over(out, flame_img)

    # Gentle snow flakes
    rng = np.random.RandomState(102)
    sx0 = rng.randint(0, w, 28)
    sy0 = rng.randint(0, h, 28)
    for i in range(28):
        fx = ((sx0[i] + frame_idx * 4) % w // 2) * 2
        fy = ((sy0[i] + frame_idx * 7) % h // 2) * 2
        rect(out, fx, fy, fx + 2, fy + 2, XPAL["snow_bright"])
    return out


def main():
    s1_dir = os.path.join(OUT_DIR, "shot1_exterior")
    s2_dir = os.path.join(OUT_DIR, "shot2_poster")
    for d in [s1_dir, os.path.join(s1_dir, "layers"), os.path.join(s1_dir, "frames"),
              s2_dir, os.path.join(s2_dir, "layers"), os.path.join(s2_dir, "frames")]:
        os.makedirs(d, exist_ok=True)

    # --- SHOT 1 ---
    l0 = s1_layer0_sky_forest()
    l1 = s1_layer1_tavern()
    l2_0, l2_1, l2_2 = s1_layer2_sign(-1), s1_layer2_sign(0), s1_layer2_sign(1)
    l4 = s1_layer4_fg_fence()
    w0, _ = s1_layer3_walkers(0, 0)

    save_png(os.path.join(s1_dir, "layers/00_sky_forest_bg.png"), l0)
    save_png(os.path.join(s1_dir, "layers/01_tavern_unlit.png"), l1)
    save_png(os.path.join(s1_dir, "layers/02_sign_unlit.png"), l2_1)
    save_png(os.path.join(s1_dir, "layers/03_walkers_unlit.png"), w0)
    save_png(os.path.join(s1_dir, "layers/04_fg_fence_unlit.png"), l4)

    signs = [l2_0, l2_1, l2_2, l2_1]
    for f in range(24):
        w_img, lxy = s1_layer3_walkers(f // 2, x_shift=int(f * 1.0))
        comp = alpha_over(alpha_over(alpha_over(alpha_over(l0, l1), signs[(f // 3) % 4]), w_img), l4)
        lit = s1_apply_lighting_and_snow(comp, lxy, f)
        save_png(os.path.join(s1_dir, f"frames/frame_{f:02d}.png"), lit)
        if f == 10:
            save_png(os.path.join(s1_dir, "preview_shot1.png"), lit)

    # --- SHOT 2 ---
    w_bg = s2_layer0_wall_door()
    poster = s2_layer1_poster()
    ch0 = s2_layer2_characters(0)
    ch1 = s2_layer2_characters(1)
    bub_m = s2_layer3_bubbles(True, False)
    bub_both = s2_layer3_bubbles(True, True)
    flames = [s2_torch_flame(i) for i in range(3)]

    save_png(os.path.join(s2_dir, "layers/00_wall_door_unlit.png"), w_bg)
    save_png(os.path.join(s2_dir, "layers/01_poster_unlit.png"), poster)
    save_png(os.path.join(s2_dir, "layers/02_characters_unlit.png"), ch1)
    save_png(os.path.join(s2_dir, "layers/03_bubbles.png"), bub_both)
    save_png(os.path.join(s2_dir, "layers/04_torch_flame.png"), flames[1])

    for f in range(24):
        ch = ch1 if (6 <= f <= 18) else ch0
        comp = alpha_over(alpha_over(w_bg, poster), ch)
        lit = s2_apply_lighting(comp, flames[f % 3], f)
        # Emote bubbles drawn crisp on top of lighting (UI layer!)
        if f >= 6 and f < 14:
            lit = alpha_over(lit, bub_m)
        elif f >= 14:
            lit = alpha_over(lit, bub_both)
        save_png(os.path.join(s2_dir, f"frames/frame_{f:02d}.png"), lit)
        if f == 16:
            save_png(os.path.join(s2_dir, "preview_shot2.png"), lit)

    print("Built Shot 1 & Shot 2 cleanly!")

if __name__ == "__main__":
    main()
