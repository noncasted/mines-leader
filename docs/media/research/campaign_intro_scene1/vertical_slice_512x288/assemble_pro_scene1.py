#!/usr/bin/env python3
"""
Pro Hybrid Cutscene Pipeline for Mines Leader (Native 512x288):
- Takes isolated UNLIT background plates + chroma-keyed Mentor sprites
- Snaps cleanly to native 512x288 (medoid center-sampling, curated 48-color Mines Leader Master Palette, orphan-pixel despeckle)
- Composites with hand-crafted crisp game props (foreground table, minesweeper board w/ lanterns & mines, Game_Cards backs, unlit candle, mug)
- Applies Unity-style lightweight 2D pixel lighting (ambient + Bayer-dithered flickering candle/torch/hearth + violet cellar curse + particles)
- Packs multi-layer .aseprite files + renders full Scene 1A + Scene 1B animated cutscene!
"""

import math
import os
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/pro_pipeline_512x288"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"

sys.path.insert(0, SLICE_DIR)
from build_slice import (
    W, H, AW, AH, PAL, hex_rgba,
    upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
    build_layer2_table, build_layer3_board, build_layer3_candle_unlit,
    build_layer3_flame, build_layer3_mug, build_layer3_cards,
)
from build_shots_1_2 import XPAL, line, bayer_quant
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


def paste_centered(canvas, sprite, cx, bottom_y):
    """Paste sprite onto (H, W, 4) canvas centered horizontally at cx with bottom at bottom_y."""
    sh, sw, _ = sprite.shape
    ch, cw, _ = canvas.shape
    x0 = int(cx - sw // 2)
    y0 = int(bottom_y - sh)
    sx0 = max(0, -x0)
    sy0 = max(0, -y0)
    dx0 = max(0, x0)
    dy0 = max(0, y0)
    cw_copy = min(sw - sx0, cw - dx0)
    ch_copy = min(sh - sy0, ch - dy0)
    if cw_copy > 0 and ch_copy > 0:
        sub_dst = canvas[dy0:dy0 + ch_copy, dx0:dx0 + cw_copy]
        sub_src = sprite[sy0:sy0 + ch_copy, sx0:sx0 + cw_copy]
        canvas[dy0:dy0 + ch_copy, dx0:dx0 + cw_copy] = alpha_over(sub_dst, sub_src)


def clean_bg_plate(raw_path, target_w=512, target_h=288):
    """Convert raw unlit BG illustration into crisp 512x288 master-palette pixel art with zero speckles."""
    raw = load_rgba_via_magick(raw_path)
    # Downsample to 512x288 using sharp cross-median (keeps architectural crispness!)
    ds = block_medoid_downsample(raw, target_w, target_h)
    mapped = map_to_palette(ds)
    cleaned = despeckle_orphans(mapped, passes=2)
    cleaned[..., 3] = 255
    return cleaned


def extract_mentor_poses(raw_sheet_path, pose_h=168):
    """Chroma-key extract 3 Mentor poses, defringe magenta, resize cleanly to native pixel height, map palette, despeckle."""
    raw = load_rgba_via_magick(raw_sheet_path)
    keyed = chroma_key_magenta(raw)
    raw_sprites = split_horizontal_sprites(keyed, min_gap=16)
    assert len(raw_sprites) == 3, f"Expected 3 mentor poses, found {len(raw_sprites)}"

    poses = []
    for sp in raw_sprites:
        sh, sw, _ = sp.shape
        tw = max(1, int(round(sw * (pose_h / sh))))
        # Downsample sharply & map to master palette
        ds = block_medoid_downsample(sp, tw, pose_h)
        # Re-run a gentle magenta defringe on edge pixels just in case
        ds = chroma_key_magenta(ds, tol_pink=45.0)
        mapped = map_to_palette(ds)
        cleaned = despeckle_orphans(mapped, passes=2)
        poses.append(cleaned)
    return poses  # [smile, wink_gesture, nervous]


# -------------------------------------------------------------------------
# CRISP HAND-CRAFTED OVERLAYS (Poster, Bubbles, Flames, Rune, Movable Mug)
# -------------------------------------------------------------------------
def build_crisp_poster():
    """Sharp dagger-pinned parchment tournament poster on the right timber wall of Scene 1A."""
    img = new_canvas(AW, AH)
    x0, y0, x1, y1 = 132, 34, 178, 100
    # Shadow on wood planks
    rect(img, x0 + 2, y0 + 2, x1 + 2, y1 + 2, (11, 14, 23, 130))
    # Torn parchment frame
    rect(img, x0, y0, x1, y1, XPAL["parch_dark"])
    rect(img, x0 + 2, y0 + 2, x1 - 2, y1 - 2, XPAL["parch_mid"])
    rect(img, x0 + 4, y0 + 4, x1 - 4, y1 - 4, XPAL["parch_light"])
    # Torn notch at bottom corner
    rect(img, x1 - 5, y1 - 5, x1, y1, (0, 0, 0, 0))
    # Dagger pinning the top of parchment!
    line(img, 154, 42, 169, 26, PAL["steel_light"], 2)
    line(img, 164, 28, 171, 35, PAL["gold_mid"], 2)
    line(img, 169, 26, 176, 19, PAL["wood_dark"], 3)

    cx = 155
    # Golden Trophy Cup
    rect(img, cx - 6, 45, cx + 7, 52, PAL["gold_mid"])
    rect(img, cx - 5, 46, cx + 5, 51, PAL["gold_light"])
    rect(img, cx - 8, 46, cx - 6, 50, PAL["gold_dark"])
    rect(img, cx + 7, 46, cx + 9, 50, PAL["gold_dark"])
    rect(img, cx - 1, 52, cx + 2, 56, PAL["gold_dark"])
    rect(img, cx - 5, 56, cx + 6, 58, PAL["gold_mid"])

    # Coin Sack + gold coins
    ellipse(img, cx - 2, 70, 6.5, 5.5, PAL["wood_warm"])
    ellipse(img, cx - 2, 69, 4.8, 4, PAL["wood_light"])
    rect(img, cx - 4, 63, cx + 1, 65, PAL["wood_dark"])
    ellipse(img, cx + 6, 73, 3, 1.6, PAL["gold_mid"])
    ellipse(img, cx + 7, 71, 3, 1.6, PAL["gold_light"])

    # 12 tournament spots (4x3 grid, last one crimson boss!)
    for r in range(3):
        for c in range(4):
            dx = x0 + 10 + c * 8
            dy = 80 + r * 5
            rect(img, dx, dy, dx + 3, dy + 3, PAL["wood_dark"])
            px(img, dx, dy, PAL["mine_red"] if (r == 2 and c == 3) else PAL["wood_mid"])
    return upscale_2x(img)


def build_door_torch_flame(frame_idx=0):
    """Flame right inside the wall sconce of tavern_door_exterior_bg (measured at x=219, y=104 on 512x288)."""
    img = new_canvas(AW, AH)
    cx, wy = 110, 50  # -> (220, 100) on 512x288
    sway = [-1, 0, 1][frame_idx % 3]
    ellipse(img, cx, wy - 3, 3.6, 5.5, PAL["flame_out"])
    px(img, cx + sway, wy - 9, PAL["flame_out"])
    px(img, cx + sway, wy - 10, PAL["flame_mid"])
    ellipse(img, cx, wy - 2, 2.2, 3.6, PAL["flame_mid"])
    rect(img, cx - 1, wy - 3, cx + 1, wy, PAL["flame_core"])
    return upscale_2x(img)


def build_emote_bubble(kind="trophy", bx=214, by=26):
    img = new_canvas(AW, AH)
    ellipse(img, bx, by, 20, 12, XPAL["bubble_edge"])
    ellipse(img, bx, by, 18, 10, XPAL["bubble_fill"])
    rect(img, bx - 10, by + 13, bx - 6, by + 16, XPAL["bubble_edge"])
    rect(img, bx - 9, by + 14, bx - 7, by + 15, XPAL["bubble_fill"])
    if kind == "trophy":
        rect(img, bx - 9, by - 5, bx - 1, by + 1, PAL["gold_mid"])
        rect(img, bx - 8, by - 4, bx - 2, by, PAL["gold_light"])
        rect(img, bx - 6, by + 1, bx - 4, by + 4, PAL["gold_dark"])
        rect(img, bx - 8, by + 4, bx - 2, by + 6, PAL["gold_mid"])
        ellipse(img, bx + 7, by + 3, 4, 2, PAL["gold_dark"])
        ellipse(img, bx + 7, by + 1, 4, 2, PAL["gold_mid"])
        ellipse(img, bx + 7, by - 1, 4, 2, PAL["gold_light"])
        px(img, bx + 12, by - 5, PAL["gold_bright"])
    elif kind == "cards_mine":
        # Mini green card + mini red mine icon!
        rect(img, bx - 10, by - 6, bx - 1, by + 6, PAL["wood_dark"])
        rect(img, bx - 9, by - 5, bx - 2, by + 5, PAL["green_mid"])
        rect(img, bx - 7, by - 2, bx - 4, by + 2, PAL["gold_light"])
        # Mine icon
        ellipse(img, bx + 7, by, 4, 4, PAL["mine_red"])
        px(img, bx + 7, by - 5, PAL["void"])
        px(img, bx + 7, by + 5, PAL["void"])
        px(img, bx + 2, by, PAL["void"])
        px(img, bx + 12, by, PAL["void"])
        px(img, bx + 6, by - 1, PAL["gold_bright"])
    return upscale_2x(img)


def build_hall_emissives(f=0):
    """
    Emissive overlays aligned to exact coordinates of tavern_background_plate_1798006474288.jpg at 512x288:
    - Left stone fireplace hearth logs: center x=142, y=172
    - Hooded Innkeeper behind bar: head center x=298, y=126 (eyes at y=126)
    - Right arched cellar door: center x=446, y=132
    """
    fire = new_canvas(AW, AH)
    cx, wy = 71, 86  # -> (142, 172)
    sway = [-1, 0, 1][f % 3]
    ellipse(fire, cx, wy - 4, 7, 7, PAL["flame_out"])
    ellipse(fire, cx + sway, wy - 9, 4, 5, PAL["flame_out"])
    ellipse(fire, cx, wy - 3, 4.5, 4.5, PAL["flame_mid"])
    ellipse(fire, cx, wy - 2, 2.5, 2.5, PAL["flame_core"])

    eyes = new_canvas(AW, AH)
    # Two pale glowing dots inside the Innkeeper's hood!
    px(eyes, 148, 63, PAL["gold_bright"])
    px(eyes, 151, 63, PAL["gold_bright"])

    rune = new_canvas(AW, AH)
    # Glowing arcane violet rune on the right cellar door (x=223, y=66 -> 446, 132)
    rx, ry = 223, 66
    vline(rune, rx, ry - 6, ry + 7, XPAL["violet_mid"])
    line(rune, rx, ry - 5, rx + 4, ry - 1, XPAL["violet_hi"], 1)
    line(rune, rx + 4, ry - 1, rx - 3, ry + 3, XPAL["violet_hi"], 1)
    line(rune, rx - 3, ry + 3, rx + 3, ry + 6, XPAL["violet_mid"], 1)
    px(rune, rx, ry, PAL["bone"])

    return upscale_2x(fire), upscale_2x(eyes), upscale_2x(rune)


def build_movable_mug(dx=0, dy=0):
    """Clean movable ale mug on the right side of the table."""
    img = new_canvas(AW, AH)
    cx, by = 198 - dx, 108 + dy
    ellipse(img, cx, by + 1, 10, 3, (16, 19, 28, 120))
    rect(img, cx + 8, by - 16, cx + 14, by - 4, PAL["wood_dark"])
    rect(img, cx + 9, by - 15, cx + 13, by - 5, PAL["wood_warm"])
    rect(img, cx + 8, by - 13, cx + 11, by - 7, (0, 0, 0, 0))
    rect(img, cx - 8, by - 20, cx + 9, by + 1, PAL["wood_dark"])
    rect(img, cx - 7, by - 20, cx + 8, by, PAL["wood_mid"])
    for sx in [cx - 4, cx, cx + 4]:
        vline(img, sx, by - 19, by, PAL["wood_dark"])
    vline(img, cx - 6, by - 19, by - 1, PAL["wood_warm"])
    vline(img, cx - 2, by - 19, by - 1, PAL["wood_warm"])
    for iy in [by - 15, by - 5]:
        rect(img, cx - 8, iy, cx + 9, iy + 3, PAL["steel_dark"])
        hline(img, cx - 7, cx + 8, iy, PAL["steel_mid"])
        hline(img, cx - 5, cx, iy, PAL["steel_light"])
    ellipse(img, cx, by - 21, 8, 3, PAL["wax_shadow"])
    ellipse(img, cx, by - 22, 7, 2.5, PAL["wax_light"])
    rect(img, cx + 2, by - 20, cx + 5, by - 14, PAL["wax_light"])
    rect(img, cx + 3, by - 14, cx + 4, by - 12, PAL["wax_mid"])
    return upscale_2x(img)


# -------------------------------------------------------------------------
# ENGINE LIGHTING PASSES (Bayer-dithered pixel lighting!)
# -------------------------------------------------------------------------
def light_scene1a(comp, flame_img, f_idx):
    h, w, _ = comp.shape
    base = comp[..., :3].astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    qx, qy = (xx // 2) * 2, (yy // 2) * 2

    ambient = np.array([0.46, 0.52, 0.68], dtype=np.float32)
    flick = math.sin(f_idx * 1.9) * 10.0
    dist = np.sqrt((qx - 220.0) ** 2 + (qy - 96.0) ** 2)
    bands = bayer_quant(np.clip(1.0 - dist / (265.0 + flick), 0.0, 1.0) ** 1.25, 9.0, yy, xx)
    light_map = ambient + bands[..., None] * np.array([1.15, 0.84, 0.44], dtype=np.float32)

    lit = np.clip(base * light_map, 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(lit * 255.0).astype(np.uint8)
    out[..., 3] = 255
    out = alpha_over(out, flame_img)

    # Crisp falling snow particles
    rng = np.random.RandomState(77)
    sx0 = rng.randint(0, w, 42)
    sy0 = rng.randint(0, h, 42)
    for i in range(42):
        fx = ((sx0[i] + f_idx * 4) % w // 2) * 2
        fy = ((sy0[i] + f_idx * 8) % h // 2) * 2
        rect(out, fx, fy, fx + 2, fy + 2, XPAL["snow_bright"])
    return out


def light_scene1b(bg_comp, fg_comp, candle_flame, fire_flame, eyes_img, rune_img, f_idx, curse_intensity=0.0):
    """
    Proper depth-ordered lighting:
    - Background emissives (fireplace flame, cellar rune, Innkeeper eyes) stay BEHIND Mentor & Table!
    - Foreground candle flame stays IN FRONT OF everything!
    """
    h, w, _ = bg_comp.shape
    yy, xx = np.mgrid[0:h, 0:w]
    qx, qy = (xx // 2) * 2, (yy // 2) * 2

    ambient = np.array([0.42, 0.43, 0.54], dtype=np.float32) * (1.0 - 0.16 * curse_intensity)
    flick = math.sin(f_idx * 1.8) * 12.0

    # 1. Foreground table candle light (x=124, y=146)
    cd = np.sqrt((qx - 124.0) ** 2 + ((qy - 146.0) * 1.1) ** 2)
    cb = bayer_quant(np.clip(1.0 - cd / (255.0 + flick), 0.0, 1.0) ** 1.3, 9.0, yy, xx)

    # 2. Far-left fireplace warm hearth light (x=142, y=170)
    hd = np.sqrt((qx - 142.0) ** 2 + (qy - 170.0) ** 2)
    hb = bayer_quant(np.clip(1.0 - hd / (115.0 + flick * 0.7), 0.0, 1.0) ** 1.3, 6.0, yy, xx)

    # 3. Cool moonlight spill from far-left arched gothic window (x=34, y=110)
    wd = np.sqrt((qx - 34.0) ** 2 + (qy - 110.0) ** 2)
    wb = bayer_quant(np.clip(1.0 - wd / 110.0, 0.0, 1.0), 5.0, yy, xx)

    # 4. Warm gentle readability fill across Mentor & Minesweeper board center
    bd = np.sqrt(((qx - 248.0) * 0.75) ** 2 + (qy - 190.0) ** 2)
    bb = bayer_quant(np.clip(1.0 - bd / 215.0, 0.0, 1.0), 5.0, yy, xx)

    # 5. Tight eerie violet curse light on the back-right cellar door ONLY (doesn't wash out mug foam!)
    rd = np.sqrt((qx - 446.0) ** 2 + (qy - 132.0) ** 2)
    r_rad = 70.0 + 95.0 * curse_intensity
    rb = bayer_quant(np.clip(1.0 - rd / r_rad, 0.0, 1.0) ** 1.35, 7.0, yy, xx)

    # Background light map includes fireplace + cellar curse
    bg_lmap = (
        ambient
        + cb[..., None] * np.array([0.85, 0.62, 0.34], dtype=np.float32)
        + hb[..., None] * np.array([0.70, 0.44, 0.18], dtype=np.float32)
        + wb[..., None] * np.array([0.16, 0.28, 0.44], dtype=np.float32)
        + rb[..., None] * np.array([0.85, 0.30, 1.45], dtype=np.float32) * (0.25 + 1.05 * curse_intensity)
    )
    # Foreground (Mentor + Table + Props) light map receives candle + subtle violet rim, no fireplace bleed
    fg_lmap = (
        ambient
        + cb[..., None] * np.array([1.15, 0.85, 0.48], dtype=np.float32)
        + bb[..., None] * np.array([0.30, 0.24, 0.16], dtype=np.float32)
        + rb[..., None] * np.array([0.35, 0.12, 0.60], dtype=np.float32) * (0.15 * curse_intensity)
    )

    bg_lit = np.zeros((h, w, 4), dtype=np.uint8)
    bg_lit[..., :3] = np.round(np.clip((bg_comp[..., :3].astype(np.float32) / 255.0) * bg_lmap, 0.0, 1.0) * 255.0).astype(np.uint8)
    bg_lit[..., 3] = 255
    # Background emissives go ON TOP of BG, strictly BEHIND Mentor & Foreground Table!
    bg_lit = alpha_over(bg_lit, fire_flame)
    if curse_intensity > 0.15:
        bg_lit = alpha_over(bg_lit, rune_img)
        bg_lit = alpha_over(bg_lit, eyes_img)

    # Light Foreground (Mentor + Table + Props) preserving its alpha!
    fg_lit = fg_comp.copy()
    fg_rgb = np.clip((fg_comp[..., :3].astype(np.float32) / 255.0) * fg_lmap, 0.0, 1.0)
    fg_lit[..., :3] = np.round(fg_rgb * 255.0).astype(np.uint8)

    out = alpha_over(bg_lit, fg_lit)

    # Subtle candle bloom + vignette over final composite
    lit = out[..., :3].astype(np.float32) / 255.0
    bloom = bayer_quant(np.clip(1.0 - cd / 44.0, 0.0, 1.0) ** 2.0, 4.0, yy, xx) * 0.26
    lit = lit + bloom[..., None] * np.array([1.0, 0.72, 0.32], dtype=np.float32)

    vx = (qx - w * 0.5) / (w * 0.5)
    vy = (qy - h * 0.5) / (h * 0.5)
    vig = 1.0 - np.clip((vx * vx + vy * vy - 0.62) * 0.42, 0.0, 0.48)
    lit = np.clip(lit * vig[..., None], 0.0, 1.0)

    out[..., :3] = np.round(lit * 255.0).astype(np.uint8)
    out[..., 3] = 255

    # Foreground candle flame cleanly on top!
    out = alpha_over(out, candle_flame)
    return out


def main():
    print("1. Cleaning isolated UNLIT backgrounds & chroma-keyed Mentor sprites...")
    door_bg = clean_bg_plate(os.path.join(ART_DIR, "tavern_door_exterior_bg_1798006474274.jpg"))
    hall_bg = clean_bg_plate(os.path.join(ART_DIR, "tavern_background_plate_1798006474288.jpg"))

    # Extract 3 clean poses at height 162px for Scene 1B (behind table y=176 -> nicely framed chest-up!)
    mentor_poses_table = extract_mentor_poses(os.path.join(ART_DIR, "tavern_fixer_spritesheet_1798006475844.jpg"), pose_h=154)
    # And slightly taller (186px) for Scene 1A exterior close-up!
    mentor_poses_door = extract_mentor_poses(os.path.join(ART_DIR, "tavern_fixer_spritesheet_1798006475844.jpg"), pose_h=186)

    # Save clean individual extracted poses for inspection & Aseprite!
    pose_names = ["smile", "wink_gesture", "nervous"]
    for name, sp in zip(pose_names, mentor_poses_table):
        save_png(os.path.join(OUT_DIR, f"scene1b_layers/01_mentor_{name}.png"), sp)

    # --- BUILD SCENE 1A (Exterior Door + Poster + Mentor + Snow + Torchlight) ---
    poster = build_crisp_poster()
    bub_trophy = build_emote_bubble("trophy", bx=206, by=28)
    door_flames = [build_door_torch_flame(i) for i in range(3)]

    save_png(os.path.join(OUT_DIR, "scene1a_layers/00_door_bg_unlit.png"), door_bg)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/01_poster_unlit.png"), poster)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/03_bubble_trophy.png"), bub_trophy)

    # Save Mentor Layer for Scene 1A (horizontally flipped so his gesturing hand points LEFT at the poster!)
    m1a_layer = new_canvas(W, H)
    paste_centered(m1a_layer, mentor_poses_door[1][:, ::-1, :], cx=418, bottom_y=288)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/02_mentor_wink.png"), m1a_layer)

    print("2. Rendering Scene 1A frames (32 frames @ 8fps = 4.0s)...")
    for f in range(32):
        # Mentor slides smoothly in from right edge during first 6 frames, then switches smile -> wink_gesture (pointing at poster!)
        slide_x = 418 + max(0, (6 - f) * 14)
        bob = 2 if (f // 4) % 2 == 1 else 0
        pose = (mentor_poses_door[0] if f < 14 else mentor_poses_door[1])[:, ::-1, :]
        m_canvas = new_canvas(W, H)
        paste_centered(m_canvas, pose, cx=slide_x, bottom_y=288 + bob)
        comp = alpha_over(alpha_over(door_bg, poster), m_canvas)
        lit = light_scene1a(comp, door_flames[f % 3], f)
        if f >= 14:
            lit = alpha_over(lit, bub_trophy)
        save_png(os.path.join(OUT_DIR, f"scene1a_frames/frame_{f:02d}.png"), lit)
        if f == 20:
            save_png(os.path.join(OUT_DIR, "preview_scene1a.png"), lit)

    # --- BUILD SCENE 1B (Hero Reusable Campaign Table Scene!) ---
    l2_table = build_layer2_table()
    l3_board = build_layer3_board()
    l3_candle = build_layer3_candle_unlit()
    l3_flames = [build_layer3_flame(i) for i in range(3)]
    l3_cards = build_layer3_cards()
    l3_mug_base = build_movable_mug(0, 0)
    bub_cards = build_emote_bubble("cards_mine", bx=198, by=26)

    save_png(os.path.join(OUT_DIR, "scene1b_layers/00_tavern_hall_unlit.png"), hall_bg)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/02_table_fg_unlit.png"), l2_table)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/03_board_unlit.png"), l3_board)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/04_candle_unlit.png"), l3_candle)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/05_mug_unlit.png"), l3_mug_base)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/06_cards_props_unlit.png"), l3_cards)

    # Full-frame positioned mentor layers for Aseprite export (centered slightly left at x=228 so Innkeeper behind bar is clearly visible over his shoulder!)
    for name, sp in zip(pose_names, mentor_poses_table):
        mc = new_canvas(W, H)
        paste_centered(mc, sp, cx=228, bottom_y=194)
        save_png(os.path.join(OUT_DIR, f"scene1b_layers/01_mentor_full_{name}.png"), mc)

    print("3. Rendering Scene 1B frames (64 frames @ 8fps = 8.0s)...")
    for f in range(64):
        bob = 2 if (f // 5) % 2 == 1 else 0
        if f < 18:
            pose = mentor_poses_table[0]  # smile
            curse = 0.0
            mug = l3_mug_base
            show_bub = False
        elif f < 38:
            pose = mentor_poses_table[2]  # nervous sweating glance!
            t = (f - 18) / 19.0
            curse = math.sin(t * math.pi)
            mug = l3_mug_base
            show_bub = False
        else:
            pose = mentor_poses_table[1]  # sly wink + inviting gesture!
            curse = 0.0
            slide = min((f - 38) * 2, 14)
            mug = build_movable_mug(dx=slide, dy=slide // 3)
            show_bub = (f >= 44)

        m_canvas = new_canvas(W, H)
        paste_centered(m_canvas, pose, cx=228, bottom_y=194 + bob)

        # Foreground stack (Mentor + Table + Props) separated cleanly from BG so BG emissives stay BEHIND!
        fg_comp = m_canvas.copy()
        fg_comp = alpha_over(fg_comp, l2_table)
        fg_comp = alpha_over(fg_comp, l3_board)
        fg_comp = alpha_over(fg_comp, l3_candle)
        fg_comp = alpha_over(fg_comp, mug)
        fg_comp = alpha_over(fg_comp, l3_cards)

        fire_fl, eyes_im, rune_im = build_hall_emissives(f)
        lit = light_scene1b(hall_bg, fg_comp, l3_flames[f % 3], fire_fl, eyes_im, rune_im, f, curse_intensity=curse)
        if show_bub:
            lit = alpha_over(lit, bub_cards)

        save_png(os.path.join(OUT_DIR, f"scene1b_frames/frame_{f:02d}.png"), lit)
        if f == 27:
            save_png(os.path.join(OUT_DIR, "preview_scene1b_omen.png"), lit)
        elif f == 52:
            save_png(os.path.join(OUT_DIR, "preview_scene1b_wink.png"), lit)

    print("Done! All Pro Pipeline Scene 1A & 1B assets and frames built cleanly!")

if __name__ == "__main__":
    main()
