#!/usr/bin/env python3
"""
Unified 256x144 Native Art-Grid Cutscene Pipeline (upscaled 2x nearest-neighbor to 512x288 for 1:1 Unity screen):
- ZERO MIXELS: Background, Goofy Rustic Mentor, Table, Board, Cards, Candle, Mug, and Lighting all share
  the EXACT SAME 256x144 pixel grid (matching Mines Leader's chunky indie portrait & tile feel).
- Strict curated Mines Leader Master Palette + orphan-pixel despeckle + chroma-key defringe.
"""

import math
import os
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/unified_256x144"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"

sys.path.insert(0, SLICE_DIR)
from build_slice import (
    AW, AH, PAL,
    upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
)
from build_shots_1_2 import XPAL, line
from pipeline_processor import (
    load_rgba_via_magick, save_png, chroma_key_magenta,
    block_medoid_downsample, map_to_palette, despeckle_orphans, split_horizontal_sprites,
)

for d in [
    OUT_DIR,
    os.path.join(OUT_DIR, "scene1a_layers"),
    os.path.join(OUT_DIR, "scene1a_frames"),
    os.path.join(OUT_DIR, "scene1b_layers"),
    os.path.join(OUT_DIR, "scene1b_frames"),
]:
    os.makedirs(d, exist_ok=True)


def bayer_1x(val, steps, yy, xx):
    bayer2 = np.array([[0.0, 0.5], [0.75, 0.25]], dtype=np.float32)
    dither = bayer2[yy % 2, xx % 2] - 0.375
    return np.clip(np.floor(val * steps + dither * 0.7) / steps, 0.0, 1.0)


def paste_centered(canvas, sprite, cx, bottom_y):
    sh, sw, _ = sprite.shape
    ch, cw, _ = canvas.shape
    x0 = int(cx - sw // 2)
    y0 = int(bottom_y - sh)
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    cw_c = min(sw - sx0, cw - dx0)
    ch_c = min(sh - sy0, ch - dy0)
    if cw_c > 0 and ch_c > 0:
        canvas[dy0:dy0 + ch_c, dx0:dx0 + cw_c] = alpha_over(
            canvas[dy0:dy0 + ch_c, dx0:dx0 + cw_c],
            sprite[sy0:sy0 + ch_c, sx0:sx0 + cw_c],
        )


def clean_bg_256(raw_path):
    raw = load_rgba_via_magick(raw_path)
    ds = block_medoid_downsample(raw, AW, AH)
    mapped = map_to_palette(ds)
    cleaned = despeckle_orphans(mapped, passes=2)
    cleaned[..., 3] = 255
    return cleaned


def extract_mentor_256(raw_sheet_path, pose_h=78):
    raw = load_rgba_via_magick(raw_sheet_path)
    keyed = chroma_key_magenta(raw)
    raw_sprites = split_horizontal_sprites(keyed, min_gap=2)
    assert len(raw_sprites) == 3, f"Expected 3 poses, got {len(raw_sprites)}"
    poses = []
    for sp in raw_sprites:
        sh, sw, _ = sp.shape
        tw = max(1, int(round(sw * (pose_h / sh))))
        ds = block_medoid_downsample(sp, tw, pose_h)
        ds = chroma_key_magenta(ds, tol_pink=40.0)
        mapped = map_to_palette(ds)
        poses.append(mapped)
    return poses


# -------------------------------------------------------------------------
# UNIFIED 256x144 CRISP PROPS (Zero mixels!)
# -------------------------------------------------------------------------
def table_256():
    """
    True 1-point perspective medieval oak tavern tabletop (zero flat-wall look!):
    - Visible angled left & right table edges fanning toward the viewer so it reads INSTANTLY as a table!
    - Receding wood planks converging toward vanishing point (128, 28) with crisp plank seams & subtle grain.
    - Thick beveled far edge rim & grounded under-table drop shadow onto tavern floor.
    """
    img = new_canvas(AW, AH)
    top_y = 89
    vp_x, vp_y = 128.0, 26.0

    # Side edges of the table (narrower at back y=89: x=10..246, fanning wider past screen edges by y=126)
    def table_x_bounds(y):
        t = (y - top_y) / float(AH - top_y)
        x0 = int(round(10 - t * 34))
        x1 = int(round(246 + t * 34))
        return max(0, x0), min(AW, x1)

    # Dark ambient-occlusion shadow peeking under the angled left/right table edges!
    for y in range(top_y + 2, AH):
        x0, x1 = table_x_bounds(y)
        if x0 > 0:
            rect(img, max(0, x0 - 6), y, x0 + 2, y + 1, (11, 14, 23, 165))
        if x1 < AW:
            rect(img, x1 - 2, y, min(AW, x1 + 6), y + 1, (11, 14, 23, 165))

    # Fill perspective tabletop surface + converging planks + subtle wood grain!
    # 7 wide planks converging toward (vp_x, vp_y)
    plank_angles = [-1.65, -1.12, -0.60, -0.10, 0.42, 0.96, 1.50]
    plank_colors = [PAL["wood_mid"], PAL["wood_warm"], PAL["wood_mid"], PAL["wood_warm"], PAL["wood_mid"], PAL["wood_warm"]]

    for y in range(top_y, AH):
        x0, x1 = table_x_bounds(y)
        dy = float(y - vp_y)
        for x in range(x0, x1):
            # Perspective slope coordinate u = (x - vp_x) / dy
            u = (x - vp_x) / dy
            # Find plank index
            p_idx = 0
            for k in range(len(plank_angles) - 1):
                if u >= plank_angles[k]:
                    p_idx = k
            col = plank_colors[p_idx % len(plank_colors)]

            # Check proximity to perspective plank seam
            seam_dist = min(abs(u - a) * dy for a in plank_angles)
            if seam_dist < 0.75:
                col = PAL["wood_void"]
            elif seam_dist < 1.65 and ((x - vp_x) > 0):
                col = PAL["wood_dark"]
            elif seam_dist < 1.65:
                col = PAL["wood_light"]
            else:
                # Subtle longitudinal wood grain lines along perspective rays
                grain = int(abs(u * 42.0)) % 9
                if grain == 0 and (y + p_idx * 7) % 11 < 6:
                    col = PAL["wood_dark"]
                elif grain == 4 and (y + p_idx * 5) % 13 < 4:
                    col = PAL["wood_light"]

            # Horizontal cross-plank end joints (staggered per plank)
            joint_y = 104 + (p_idx % 3) * 14
            if y == joint_y:
                col = PAL["wood_void"]
            elif y == joint_y + 1:
                col = PAL["wood_light"]

            # Far beveled rim of the table (y=89..91)
            if y == top_y:
                col = PAL["wood_void"]
            elif y == top_y + 1:
                col = PAL["wood_light"]
            elif y == top_y + 2:
                col = PAL["wood_warm"]

            # Crisp side edge bevels on left/right edges of table
            if x <= x0 + 1 or x >= x1 - 2:
                col = PAL["wood_void"]
            elif x == x0 + 2 or x == x1 - 3:
                col = PAL["wood_dark"]

            img[y, x] = col

    # Subtle horizontal wood-edge trim along back-left/right corners + iron studs
    for sx in [18, 236]:
        rect(img, sx, top_y + 3, sx + 4, top_y + 6, PAL["steel_dark"])
        px(img, sx + 1, top_y + 4, PAL["steel_mid"])

    return img


def draw_lantern_256(img, cx, cy):
    rect(img, cx - 2, cy - 3, cx + 3, cy - 2, PAL["steel_dark"])
    rect(img, cx - 2, cy + 2, cx + 3, cy + 3, PAL["steel_dark"])
    rect(img, cx - 1, cy - 2, cx + 2, cy + 2, PAL["moon_bright"])
    px(img, cx, cy - 1, PAL["gold_bright"])
    px(img, cx, cy, PAL["gold_mid"])


def draw_mine_256(img, cx, cy):
    hline(img, cx - 3, cx + 4, cy, PAL["bone"])
    vline(img, cx, cy - 3, cy + 4, PAL["bone"])
    for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
        px(img, cx + dx, cy + dy, PAL["steel_light"])
    rect(img, cx - 2, cy - 2, cx + 3, cy + 3, PAL["mine_dark"])
    rect(img, cx - 1, cy - 1, cx + 2, cy + 2, PAL["mine_red"])
    px(img, cx - 1, cy - 1, PAL["gold_bright"])


def draw_digit_256(img, cx, cy, d, col):
    g = {"1": [" 1 ", "11 ", " 1 ", " 1 ", "111"], "2": ["111", "  1", "111", "1  ", "111"]}[d]
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            if ch == "1":
                px(img, cx - 1 + c, cy - 2 + r, col)


def board_256():
    """
    Minesweeper board sitting physically FLAT on the 1-point perspective tavern table!
    Uses crisp trapezoid projection (narrower top, wider bottom) + thick 3D front oak rim + cast shadow.
    """
    # Step 1: Draw the crisp orthographic top surface of the board onto a small 106x48 buffer
    cols, rows = 8, 4
    cw, ch = 12, 10
    fw = cols * cw + 10  # 106
    fh = rows * ch + 10  # 50
    top = new_canvas(fw, fh)
    bx0, by0 = 5, 5
    bx1, by1 = bx0 + cols * cw, by0 + rows * ch

    # Carved oak frame
    rect(top, 0, 0, fw, fh, PAL["wood_void"])
    rect(top, 1, 1, fw - 1, fh - 1, PAL["wood_mid"])
    rect(top, 2, 2, fw - 2, fh - 2, PAL["wood_warm"])
    rect(top, bx0 - 1, by0 - 1, bx1 + 1, by1 + 1, PAL["wood_void"])
    for fx, fy in [(2, 2), (fw - 4, 2), (2, fh - 4), (fw - 4, fh - 4)]:
        rect(top, fx, fy, fx + 2, fy + 2, PAL["gold_mid"])
        px(top, fx, fy, PAL["gold_light"])

    open_cells = {(2, 1): "1", (3, 1): "2", (4, 1): "1", (3, 2): "1", (4, 2): ""}
    flag_cells = {(2, 2), (5, 1)}
    mine_cells = {(1, 2), (6, 2)}
    for r in range(rows):
        for c in range(cols):
            x0, y0 = bx0 + c * cw, by0 + r * ch
            x1, y1 = x0 + cw, y0 + ch
            if (c, r) in open_cells:
                rect(top, x0, y0, x1, y1, PAL["wood_dark"])
                rect(top, x0 + 1, y0 + 1, x1 - 1, y1 - 1, PAL["wood_warm"])
            else:
                rect(top, x0, y0, x1, y1, PAL["green_void"])
                rect(top, x0 + 1, y0 + 1, x1 - 1, y1 - 1, PAL["green_mid"] if (r + c) % 2 == 0 else PAL["green_dark"])
                hline(top, x0 + 1, x1 - 1, y0 + 1, PAL["green_hi"])
            if (c, r) in flag_cells:
                draw_lantern_256(top, x0 + cw // 2, y0 + ch // 2)
            if (c, r) in mine_cells:
                draw_mine_256(top, x0 + cw // 2, y0 + ch // 2)

    # Signature moss patches on corners
    for mx, my, mw, mh in [(3, fh - 4, 11, 3), (fw - 16, 1, 13, 3), (fw - 18, fh - 3, 12, 2)]:
        rect(top, mx, my, mx + mw, my + mh, PAL["green_dark"])
        rect(top, mx + 1, my, mx + mw - 2, my + max(1, mh - 1), PAL["moss_mid"])
        hline(top, mx + 2, mx + mw - 3, my, PAL["moss_light"])

    # Step 2: Project flat top surface into a crisp 1-point perspective trapezoid on 256x144!
    img = new_canvas(AW, AH)
    dest_y0, dest_y1 = 96, 136
    top_hw, bot_hw = 46.0, 56.0  # narrower at far edge, wider near viewer!
    cx = 128.0

    # Cast shadow on tabletop under board
    for y in range(dest_y0 + 2, dest_y1 + 7):
        t = np.clip((y - dest_y0) / float(dest_y1 - dest_y0), 0.0, 1.15)
        hw = top_hw + (bot_hw - top_hw) * t + 3
        rect(img, int(cx - hw), y, int(cx + hw + 2), y + 1, (11, 14, 23, 135))

    # Nearest-neighbor trapezoid warp (zero blur!)
    for y in range(dest_y0, dest_y1):
        v = (y - dest_y0) / float(dest_y1 - dest_y0)
        sy = min(fh - 1, int(v * fh))
        hw = top_hw + (bot_hw - top_hw) * v
        x_start = int(round(cx - hw))
        x_end = int(round(cx + hw))
        span = max(1, x_end - x_start)
        for x in range(x_start, x_end):
            u = (x - x_start) / float(span)
            sx = min(fw - 1, int(u * fw))
            img[y, x] = top[sy, sx]

    # Draw razor-sharp un-warped digits at the exact warped center of each revealed cell!
    for (c, r), num in open_cells.items():
        if not num:
            continue
        v = (by0 + (r + 0.5) * ch) / float(fh)
        u = (bx0 + (c + 0.5) * cw) / float(fw)
        wy = int(round(dest_y0 + v * (dest_y1 - dest_y0)))
        hw = top_hw + (bot_hw - top_hw) * v
        wx = int(round(cx - hw + u * (2.0 * hw)))
        draw_digit_256(img, wx, wy, num, PAL["gold_light"])

    # Thick 3D front vertical oak wall of the board (y=136..140)
    x_f0, x_f1 = int(round(cx - bot_hw)), int(round(cx + bot_hw))
    rect(img, x_f0, dest_y1, x_f1, dest_y1 + 4, PAL["wood_dark"])
    hline(img, x_f0, x_f1, dest_y1, PAL["wood_light"])
    hline(img, x_f0, x_f1, dest_y1 + 3, PAL["wood_void"])
    vline(img, x_f0, dest_y1, dest_y1 + 4, PAL["wood_void"])
    vline(img, x_f1 - 1, dest_y1, dest_y1 + 4, PAL["wood_void"])

    return img


def cards_256():
    img = new_canvas(AW, AH)
    def card(x0, y0, green=True):
        cw, ch = 14, 19
        rect(img, x0 + 1, y0 + 1, x0 + cw + 1, y0 + ch + 1, (16, 19, 28, 120))
        rect(img, x0, y0, x0 + cw, y0 + ch, PAL["wood_void"])
        rect(img, x0 + 1, y0 + 1, x0 + cw - 1, y0 + ch - 1, PAL["wood_warm"] if green else PAL["mine_red"])
        rect(img, x0 + 2, y0 + 2, x0 + cw - 2, y0 + ch - 2, PAL["green_dark"] if green else PAL["navy_deep"])
        ellipse(img, x0 + cw // 2, y0 + ch // 2, 3.2, 3.2, PAL["gold_mid"] if green else PAL["mine_red"])
        rect(img, x0 + cw // 2 - 1, y0 + ch // 2 - 1, x0 + cw // 2 + 2, y0 + ch // 2 + 2, PAL["gold_light"] if green else PAL["mine_orange"])
    card(18, 112, False)
    card(27, 116, True)
    card(37, 120, True)
    draw_mine_256(img, 210, 124)
    draw_lantern_256(img, 224, 121)
    return img


def candle_256():
    img = new_canvas(AW, AH)
    cx, by = 62, 104
    ellipse(img, cx, by + 1, 10, 3, (16, 19, 28, 120))
    ellipse(img, cx, by, 9, 2.5, PAL["gold_dark"])
    ellipse(img, cx, by - 1, 8, 2, PAL["gold_mid"])
    hline(img, cx - 4, cx + 4, by - 2, PAL["gold_light"])
    rect(img, cx - 11, by - 4, cx - 8, by, PAL["gold_dark"])
    rect(img, cx - 10, by - 3, cx - 9, by - 1, (0, 0, 0, 0))
    rect(img, cx - 2, by - 10, cx + 3, by - 1, PAL["gold_dark"])
    vline(img, cx - 1, by - 10, by - 1, PAL["gold_mid"])
    rect(img, cx - 4, by - 12, cx + 5, by - 10, PAL["gold_mid"])
    rect(img, cx - 3, by - 25, cx + 4, by - 12, PAL["wax_shadow"])
    rect(img, cx - 2, by - 25, cx + 3, by - 12, PAL["wax_mid"])
    vline(img, cx - 1, by - 24, by - 13, PAL["wax_light"])
    vline(img, cx, by - 28, by - 25, PAL["void"])
    return img


def flame_256(cx, wy, f=0):
    img = new_canvas(AW, AH)
    sway = [-1, 0, 1][f % 3]
    ellipse(img, cx, wy - 3, 2.4, 4.0, PAL["flame_out"])
    px(img, cx + sway, wy - 8, PAL["flame_mid"])
    ellipse(img, cx, wy - 2, 1.5, 2.6, PAL["flame_mid"])
    rect(img, cx, wy - 3, cx + 1, wy, PAL["flame_core"])
    return img


def mug_256(dx=0, dy=0):
    img = new_canvas(AW, AH)
    cx, by = 198 - dx, 108 + dy
    ellipse(img, cx, by + 1, 9, 2.5, (16, 19, 28, 120))
    rect(img, cx + 8, by - 15, cx + 13, by - 4, PAL["wood_dark"])
    rect(img, cx + 9, by - 14, cx + 12, by - 5, PAL["wood_warm"])
    rect(img, cx + 8, by - 12, cx + 10, by - 7, (0, 0, 0, 0))
    rect(img, cx - 8, by - 19, cx + 9, by + 1, PAL["wood_dark"])
    rect(img, cx - 7, by - 19, cx + 8, by, PAL["wood_mid"])
    for sx in [cx - 4, cx, cx + 4]:
        vline(img, sx, by - 18, by, PAL["wood_dark"])
    for iy in [by - 14, by - 5]:
        rect(img, cx - 8, iy, cx + 9, iy + 2, PAL["steel_dark"])
        hline(img, cx - 7, cx + 8, iy, PAL["steel_mid"])
    ellipse(img, cx, by - 20, 7.5, 2.5, PAL["wax_light"])
    rect(img, cx + 2, by - 19, cx + 4, by - 13, PAL["wax_light"])
    return img


def poster_256():
    """
    Real, super-readable dagger-pinned Tournament Poster extracted cleanly from our high-craft Shot 2 poster
    (golden chalice + tied coin pouch + stacked gold coins + 12 tournament spots + dagger),
    with dark exterior wall floodfill-masked away and snapped cleanly to the 256x144 Master Palette!
    """
    crop_path = os.path.join(OUT_DIR, "poster_crop_test.png")
    raw = load_rgba_via_magick(crop_path)
    # Remove the surrounding dark brown wooden wall via border flood-fill
    h, w, _ = raw.shape
    r, g, b = raw[..., 0].astype(int), raw[..., 1].astype(int), raw[..., 2].astype(int)
    # Wall pixels are brown wood (noticeably darker/redder than cream parchment & grey steel dagger)
    # Trim far-right lit plank sliver (x >= 216) cleanly before floodfill!
    raw[:, 214:, 3] = 0
    is_wall = ((r < 175) & (g < 128) & (b < 96)) | (raw[..., 3] == 0)
    visited = np.zeros((h, w), dtype=bool)
    stack = []
    for x in range(w):
        for y in [0, h - 1]:
            if is_wall[y, x] and not visited[y, x]:
                visited[y, x] = True
                stack.append((y, x))
    for y in range(h):
        for x in [0, w - 1]:
            if is_wall[y, x] and not visited[y, x]:
                visited[y, x] = True
                stack.append((y, x))
    while stack:
        cy, cx = stack.pop()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_wall[ny, nx]:
                visited[ny, nx] = True
                stack.append((ny, nx))

    cut = raw.copy()
    cut[visited, 3] = 0
    # Crop tight around non-transparent poster+dagger
    ys, xs = np.where(cut[..., 3] > 128)
    tight = cut[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

    # Downsample cleanly to crisp 54x90 on our 256x144 grid & map to Master Palette!
    th = 86
    tw = max(1, int(round(tight.shape[1] * (th / tight.shape[0]))))
    ds = block_medoid_downsample(tight, tw, th)
    mapped = map_to_palette(ds)

    img = new_canvas(AW, AH)
    # Cast subtle shadow on the timber wall right behind the parchment
    px0, py0 = 128, 22
    sh = mapped.copy()
    sh[sh[..., 3] > 128] = (11, 14, 23, 130)
    paste_centered(img, sh, cx=px0 + tw // 2 + 2, bottom_y=py0 + th + 2)
    paste_centered(img, mapped, cx=px0 + tw // 2, bottom_y=py0 + th)
    return img


def bubble_256(kind="trophy", bx=206, by=28):
    img = new_canvas(AW, AH)
    ellipse(img, bx, by, 19, 11, XPAL["bubble_edge"])
    ellipse(img, bx, by, 17, 9, XPAL["bubble_fill"])
    rect(img, bx - 9, by + 12, bx - 6, by + 15, XPAL["bubble_edge"])
    rect(img, bx - 8, by + 13, bx - 7, by + 14, XPAL["bubble_fill"])
    if kind == "trophy":
        rect(img, bx - 9, by - 5, bx - 1, by + 1, PAL["gold_mid"])
        rect(img, bx - 8, by - 4, bx - 2, by, PAL["gold_light"])
        rect(img, bx - 6, by + 1, bx - 4, by + 4, PAL["gold_dark"])
        rect(img, bx - 8, by + 4, bx - 2, by + 6, PAL["gold_mid"])
        ellipse(img, bx + 6, by + 2, 4, 2, PAL["gold_mid"])
        ellipse(img, bx + 6, by, 4, 2, PAL["gold_light"])
    else:
        rect(img, bx - 9, by - 5, bx - 1, by + 5, PAL["wood_dark"])
        rect(img, bx - 8, by - 4, bx - 2, by + 4, PAL["green_mid"])
        rect(img, bx - 6, by - 2, bx - 4, by + 2, PAL["gold_light"])
        draw_mine_256(img, bx + 7, by)
    return img


def hall_emissives_256(f=0):
    fire = new_canvas(AW, AH)
    sway = [-1, 0, 1][f % 3]
    cx, wy = 71, 86
    ellipse(fire, cx, wy - 4, 6, 6.5, PAL["flame_out"])
    ellipse(fire, cx + sway, wy - 8, 3.5, 4.5, PAL["flame_out"])
    ellipse(fire, cx, wy - 3, 4, 4, PAL["flame_mid"])
    ellipse(fire, cx, wy - 2, 2, 2, PAL["flame_core"])

    eyes = new_canvas(AW, AH)
    px(eyes, 148, 63, PAL["gold_bright"])
    px(eyes, 151, 63, PAL["gold_bright"])

    rune = new_canvas(AW, AH)
    rx, ry = 223, 66
    vline(rune, rx, ry - 6, ry + 7, XPAL["violet_mid"])
    line(rune, rx, ry - 5, rx + 4, ry - 1, XPAL["violet_hi"], 1)
    line(rune, rx + 4, ry - 1, rx - 3, ry + 3, XPAL["violet_hi"], 1)
    line(rune, rx - 3, ry + 3, rx + 3, ry + 6, XPAL["violet_mid"], 1)
    px(rune, rx, ry, PAL["bone"])
    return fire, eyes, rune


# -------------------------------------------------------------------------
# UNIFIED 256x144 PIXEL LIGHTING PASSES
# -------------------------------------------------------------------------
def light_1a_256(comp, flame_img, f_idx):
    h, w, _ = comp.shape
    base = comp[..., :3].astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    ambient = np.array([0.46, 0.52, 0.68], dtype=np.float32)
    flick = math.sin(f_idx * 1.9) * 5.0
    dist = np.sqrt((xx - 110.0) ** 2 + (yy - 48.0) ** 2)
    bands = bayer_1x(np.clip(1.0 - dist / (135.0 + flick), 0.0, 1.0) ** 1.25, 9.0, yy, xx)
    lmap = ambient + bands[..., None] * np.array([1.15, 0.84, 0.44], dtype=np.float32)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(np.clip(base * lmap, 0.0, 1.0) * 255.0).astype(np.uint8)
    out[..., 3] = 255
    out = alpha_over(out, flame_img)

    rng = np.random.RandomState(77)
    sx0, sy0 = rng.randint(0, w, 38), rng.randint(0, h, 38)
    for i in range(38):
        px(out, (sx0[i] + f_idx * 2) % w, (sy0[i] + f_idx * 4) % h, XPAL["snow_bright"])
    return out


def light_1b_256(bg_comp, fg_comp, candle_fl, fire_fl, eyes_im, rune_im, f_idx, curse=0.0):
    h, w, _ = bg_comp.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ambient = np.array([0.42, 0.43, 0.54], dtype=np.float32) * (1.0 - 0.16 * curse)
    flick = math.sin(f_idx * 1.8) * 6.0

    cd = np.sqrt((xx - 62.0) ** 2 + ((yy - 73.0) * 1.1) ** 2)
    cb = bayer_1x(np.clip(1.0 - cd / (130.0 + flick), 0.0, 1.0) ** 1.3, 9.0, yy, xx)

    hd = np.sqrt((xx - 71.0) ** 2 + (yy - 85.0) ** 2)
    hb = bayer_1x(np.clip(1.0 - hd / (60.0 + flick * 0.5), 0.0, 1.0) ** 1.3, 6.0, yy, xx)

    wd = np.sqrt((xx - 17.0) ** 2 + (yy - 55.0) ** 2)
    wb = bayer_1x(np.clip(1.0 - wd / 55.0, 0.0, 1.0), 5.0, yy, xx)

    bd = np.sqrt(((xx - 124.0) * 0.75) ** 2 + (yy - 95.0) ** 2)
    bb = bayer_1x(np.clip(1.0 - bd / 108.0, 0.0, 1.0), 5.0, yy, xx)

    rd = np.sqrt((xx - 223.0) ** 2 + (yy - 66.0) ** 2)
    rb = bayer_1x(np.clip(1.0 - rd / (36.0 + 48.0 * curse), 0.0, 1.0) ** 1.35, 7.0, yy, xx)

    bg_lmap = (
        ambient
        + cb[..., None] * np.array([0.85, 0.62, 0.34], dtype=np.float32)
        + hb[..., None] * np.array([0.70, 0.44, 0.18], dtype=np.float32)
        + wb[..., None] * np.array([0.16, 0.28, 0.44], dtype=np.float32)
        + rb[..., None] * np.array([0.85, 0.30, 1.45], dtype=np.float32) * (0.25 + 1.05 * curse)
    )
    fg_lmap = (
        ambient
        + cb[..., None] * np.array([1.15, 0.85, 0.48], dtype=np.float32)
        + bb[..., None] * np.array([0.30, 0.24, 0.16], dtype=np.float32)
        + rb[..., None] * np.array([0.30, 0.10, 0.55], dtype=np.float32) * (0.15 * curse)
    )

    bg_lit = np.zeros((h, w, 4), dtype=np.uint8)
    bg_lit[..., :3] = np.round(np.clip((bg_comp[..., :3].astype(np.float32) / 255.0) * bg_lmap, 0.0, 1.0) * 255.0).astype(np.uint8)
    bg_lit[..., 3] = 255
    bg_lit = alpha_over(bg_lit, fire_fl)
    if curse > 0.15:
        bg_lit = alpha_over(bg_lit, rune_im)
        bg_lit = alpha_over(bg_lit, eyes_im)

    fg_lit = fg_comp.copy()
    fg_lit[..., :3] = np.round(np.clip((fg_comp[..., :3].astype(np.float32) / 255.0) * fg_lmap, 0.0, 1.0) * 255.0).astype(np.uint8)

    out = alpha_over(bg_lit, fg_lit)
    lit = out[..., :3].astype(np.float32) / 255.0
    bloom = bayer_1x(np.clip(1.0 - cd / 22.0, 0.0, 1.0) ** 2.0, 4.0, yy, xx) * 0.26
    lit = lit + bloom[..., None] * np.array([1.0, 0.72, 0.32], dtype=np.float32)

    vx = (xx - w * 0.5) / (w * 0.5)
    vy = (yy - h * 0.5) / (h * 0.5)
    vig = 1.0 - np.clip((vx * vx + vy * vy - 0.62) * 0.42, 0.0, 0.48)
    out[..., :3] = np.round(np.clip(lit * vig[..., None], 0.0, 1.0) * 255.0).astype(np.uint8)
    out[..., 3] = 255
    return alpha_over(out, candle_fl)


def main():
    mentor_sheet = sys.argv[1]
    print("Building unified 256x144 (zero-mixel) Scene 1A & 1B from", mentor_sheet)

    door_bg = clean_bg_256(os.path.join(ART_DIR, "tavern_door_exterior_bg_1798006474274.jpg"))
    hall_bg = clean_bg_256(os.path.join(ART_DIR, "tavern_background_plate_1798006474288.jpg"))

    poses_table = extract_mentor_256(mentor_sheet, pose_h=78)
    poses_door = extract_mentor_256(mentor_sheet, pose_h=92)

    # Save 1A layers (native 256x144!)
    poster = poster_256()
    bub_t = bubble_256("trophy", bx=204, by=26)
    door_fl = [flame_256(110, 50, i) for i in range(3)]
    save_png(os.path.join(OUT_DIR, "scene1a_layers/00_door_bg_256x144.png"), door_bg)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/01_poster_256x144.png"), poster)
    m1a = new_canvas(AW, AH)
    paste_centered(m1a, poses_door[1][:, ::-1, :], cx=208, bottom_y=144)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/02_mentor_wink_256x144.png"), m1a)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/03_bubble_trophy_256x144.png"), bub_t)

    for f in range(32):
        sx = 208 + max(0, (6 - f) * 7)
        bob = 1 if (f // 4) % 2 == 1 else 0
        pose = (poses_door[0] if f < 14 else poses_door[1])[:, ::-1, :]
        mc = new_canvas(AW, AH)
        paste_centered(mc, pose, cx=sx, bottom_y=144 + bob)
        comp = alpha_over(alpha_over(door_bg, poster), mc)
        lit = light_1a_256(comp, door_fl[f % 3], f)
        if f >= 14:
            lit = alpha_over(lit, bub_t)
        save_png(os.path.join(OUT_DIR, f"scene1a_frames/frame_{f:02d}.png"), upscale_2x(lit))
        if f == 20:
            save_png(os.path.join(OUT_DIR, "preview_1a.png"), upscale_2x(lit))

    # Save 1B layers (native 256x144!)
    tbl = table_256()
    brd = board_256()
    cnd = candle_256()
    cfl = [flame_256(62, 75, i) for i in range(3)]
    crd = cards_256()
    mug0 = mug_256(0, 0)
    bub_c = bubble_256("cards", bx=198, by=26)

    save_png(os.path.join(OUT_DIR, "scene1b_layers/00_hall_bg_256x144.png"), hall_bg)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/02_table_fg_256x144.png"), tbl)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/03_board_256x144.png"), brd)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/04_candle_256x144.png"), cnd)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/05_mug_256x144.png"), mug0)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/06_cards_props_256x144.png"), crd)

    for nm, sp in zip(["smile", "wink", "nervous"], poses_table):
        mc = new_canvas(AW, AH)
        paste_centered(mc, sp, cx=112, bottom_y=98)
        save_png(os.path.join(OUT_DIR, f"scene1b_layers/01_mentor_{nm}_256x144.png"), mc)

    for f in range(64):
        bob = 1 if (f // 5) % 2 == 1 else 0
        if f < 18:
            pose, curse, mug, show_b = poses_table[0], 0.0, mug0, False
        elif f < 38:
            pose = poses_table[2]
            curse = math.sin(((f - 18) / 19.0) * math.pi)
            mug, show_b = mug0, False
        else:
            pose, curse = poses_table[1], 0.0
            sl = min(f - 38, 12)
            mug = mug_256(dx=sl, dy=sl // 3)
            show_b = (f >= 44)

        mc = new_canvas(AW, AH)
        paste_centered(mc, pose, cx=112, bottom_y=98 + bob)
        fg = alpha_over(alpha_over(alpha_over(alpha_over(alpha_over(mc, tbl), brd), cnd), mug), crd)
        fire_fl, eyes_im, rune_im = hall_emissives_256(f)
        lit = light_1b_256(hall_bg, fg, cfl[f % 3], fire_fl, eyes_im, rune_im, f, curse=curse)
        if show_b:
            lit = alpha_over(lit, bub_c)
        save_png(os.path.join(OUT_DIR, f"scene1b_frames/frame_{f:02d}.png"), upscale_2x(lit))
        if f == 27:
            save_png(os.path.join(OUT_DIR, "preview_1b_omen.png"), upscale_2x(lit))
        elif f == 52:
            save_png(os.path.join(OUT_DIR, "preview_1b_wink.png"), upscale_2x(lit))

    print("Unified 256x144 build complete!")

if __name__ == "__main__":
    main()
