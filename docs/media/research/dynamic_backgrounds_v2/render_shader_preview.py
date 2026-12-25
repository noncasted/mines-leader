#!/usr/bin/env python3
"""Render exact 1:1 previews of the implemented HLSL shaders + MenuBackground.cs transitions:
  1) menu_transitions_demo.mp4 (12s, 30fps): Play -> Unlocks -> Decks -> Profile -> Searching -> Match Found!
  2) gameplay_duel_updated.mp4 (6s, 30fps): Updated GameplayBackground.shader with clearer red vs green halves.
"""
from __future__ import annotations

from pathlib import Path
import time
import cv2
import numpy as np

import sys
sys.path.insert(0, "/projects/mines-leader/docs/media/research/dynamic_backgrounds_v2")
from bg_core import (
    C, W, H, OUT_W, OUT_H, FPS,
    tile_bayer4, make_grid, load_overlay_native, composite_pixel_art, encode_mp4,
)

BASE_V1 = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds")
OUT_DIR = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds_v2/preview")
OUT_DIR.mkdir(parents=True, exist_ok=True)

MENU_OV_RGB, MENU_OV_A = load_overlay_native(BASE_V1 / "overlays/menu_ui_overlay.png")
GAME_OV_RGB, GAME_OV_A = load_overlay_native(BASE_V1 / "overlays/gameplay_ui_overlay.png")


def rgb_f(key: str) -> np.ndarray:
    return np.array(C[key], dtype=np.float32)


def dither3(val: np.ndarray, c0: np.ndarray, c1: np.ndarray, c2: np.ndarray, bayer: np.ndarray, strength: float) -> np.ndarray:
    s = np.clip(val, 0.0, 1.0) * 2.0 + bayer * strength
    idx = np.floor(s + 0.5)
    out = np.broadcast_to(c0, val.shape + (3,)).copy()
    out = np.where((idx >= 0.5)[..., None] & (idx < 1.5)[..., None], c1, out)
    out = np.where((idx >= 1.5)[..., None], c2, out)
    return out


def dither4(val: np.ndarray, c0: np.ndarray, c1: np.ndarray, c2: np.ndarray, c3: np.ndarray, bayer: np.ndarray, strength: float) -> np.ndarray:
    s = np.clip(val, 0.0, 1.0) * 3.0 + bayer * strength
    idx = np.floor(s + 0.5)
    out = np.broadcast_to(c0, val.shape + (3,)).copy()
    out = np.where((idx >= 0.5)[..., None] & (idx < 1.5)[..., None], c1, out)
    out = np.where((idx >= 1.5)[..., None] & (idx < 2.5)[..., None], c2, out)
    out = np.where((idx >= 2.5)[..., None], c3, out)
    return out


def draw_badge(img_1024: np.ndarray, label: str, accent_rgb: tuple[int, int, int]) -> np.ndarray:
    """Draw a clean small HUD state pill at bottom-right of the 1024x576 preview."""
    out = img_1024.copy()
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = 0.62
    thick = 2
    (tw, th), _ = cv2.getTextSize(label, font, scale, thick)
    pad_x, pad_y = 14, 10
    x1 = OUT_W - 18
    y1 = OUT_H - 18
    x0 = x1 - tw - pad_x * 2
    y0 = y1 - th - pad_y * 2
    # Dark obsidian pill with colored border
    cv2.rectangle(out, (x0, y0), (x1, y1), (16, 20, 31), -1)
    cv2.rectangle(out, (x0, y0), (x1, y1), accent_rgb, 2)
    cv2.putText(out, label, (x0 + pad_x, y1 - pad_y), font, scale, (235, 237, 233), thick, cv2.LINE_AA)
    return out


# Exact MenuBackgroundTheme.cs definitions
THEMES = {
    "Play":       ("ink_0", "ink_1", "blue_0", "ink_2", "blue_1", "purp_1", "ink_4", "wood_0", "ink_4", "gold_3", 1.05),
    "Unlocks":    ("ink_0", "ink_1", "red_0",  "gold_0","wood_0", "red_1",  "gold_1","gold_2", "wood_0","gold_3", 0.92),
    "Decks":      ("ink_0", "ink_1", "purp_0", "ink_2", "purp_1", "blue_1", "ink_4", "purp_1", "ink_4", "gold_3", 1.00),
    "Profile":    ("ink_0", "ink_1", "green_0","ink_2", "green_1","blue_0", "ink_4", "ink_3",  "ink_4", "gold_3", 0.95),
    "Settings":   ("ink_0", "ink_1", "ink_2",  "ink_2", "ink_3",  "blue_0", "ink_4", "ink_4",  "ink_5", "gold_3", 0.85),
    "Searching":  ("ink_0", "ink_1", "green_0","blue_0","blue_1", "green_1","blue_2","gold_2", "ink_5", "gold_3", 1.65),
    "MatchFound": ("ink_0", "ink_1", "blue_0", "green_0","green_1","gold_2","gold_3","gold_3", "gold_4","gold_4", 2.35),
}


def theme_vec(name: str):
    t = THEMES[name]
    return [rgb_f(k) for k in t[:10]], float(t[10])


def lerp_theme(cur_c, cur_s, tgt_c, tgt_s, alpha):
    nc = [a * (1.0 - alpha) + b * alpha for a, b in zip(cur_c, tgt_c)]
    ns = cur_s * (1.0 - alpha) + tgt_s * alpha
    return nc, ns


def render_menu_demo():
    t0 = time.time()
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    px = np.arange(W, dtype=np.float32)[None, :]
    py = np.arange(H, dtype=np.float32)[:, None]

    tile = 24.0
    d1 = np.mod(px + py, tile)
    d2 = np.mod(px - py, tile)
    is_line = (d1 < 0.5) | (d2 < 0.5)
    is_node = (d1 < 0.5) & (d2 < 0.5)
    is_pip = (np.abs(d1 - 12.0) < 0.5) & (np.abs(d2 - 12.0) < 0.5)

    r = np.hypot(xx * 0.58, yy * 0.85)
    vig = np.clip(1.06 - 0.34 * (np.maximum(r, 1e-4) ** 1.35), 0.34, 1.0)
    r_center = np.hypot(xx * 0.72, yy)

    # Timeline (12 seconds @ 30fps = 360 frames):
    # 0.0-1.8s: PLAY
    # 1.8-3.6s: UNLOCKS (Altar bronze/crimson)
    # 3.6-5.2s: DECKS (Royal violet)
    # 5.2-6.8s: PROFILE (Deep forest)
    # 6.8-9.6s: PLAY -> SEARCHING (tactical ripple + speed up)
    # 9.6-12.0s: MATCH FOUND! (radial brass shockwave + glow)
    n_frames = 360
    dt = 1.0 / FPS

    cur_c, cur_s = theme_vec("Play")
    phase = 0.0
    search_phase = 0.0
    search_blend = 0.0
    found_pulse = 0.0
    match_triggered = False

    frames = []
    for i in range(n_frames):
        sec = i * dt
        if sec < 1.8:
            state_name, badge, badge_col = "Play", "TAB: PLAY", C["blue_3"]
            is_searching = False
        elif sec < 3.6:
            state_name, badge, badge_col = "Unlocks", "TAB: UNLOCKS (ALTAR)", C["gold_4"]
            is_searching = False
        elif sec < 5.2:
            state_name, badge, badge_col = "Decks", "TAB: DECKS", C["purp_4"]
            is_searching = False
        elif sec < 6.8:
            state_name, badge, badge_col = "Profile", "TAB: PROFILE", C["green_3"]
            is_searching = False
        elif sec < 9.6:
            state_name, badge, badge_col = "Searching", "PLAY: SEARCHING MATCH...", C["blue_4"]
            is_searching = True
        else:
            state_name, badge, badge_col = "MatchFound", "MATCH FOUND!", C["gold_5"]
            is_searching = False
            if not match_triggered:
                match_triggered = True
                found_pulse = 0.01

        tgt_c, tgt_s = theme_vec(state_name)
        cur_c, cur_s = lerp_theme(cur_c, cur_s, tgt_c, tgt_s, 1.0 - np.exp(-4.5 * dt))
        search_blend = search_blend + ((1.0 if is_searching else 0.0) - search_blend) * (1.0 - np.exp(-4.0 * dt))
        phase += dt * cur_s
        search_phase += dt * (1.8 + 1.8 * search_blend)
        if 0.0 < found_pulse < 1.0:
            found_pulse = min(1.0, found_pulse + dt / 0.65)

        b0, b1, b2, td, tm, ta, th_c, pip_c, node_c, found_c = cur_c

        # Exact MenuBackground.shader math!
        grad_drift = 0.5 + 0.5 * np.sin(xx * 1.15 + yy * 0.85 - phase * 0.85 + 0.45 * np.cos(yy * 1.4 + phase * 0.6))
        wave = 0.5 + 0.5 * np.sin(xx * 1.7 + yy * 1.1 - phase + 0.5 * np.sin(yy * 2.2 + phase))
        wave2 = 0.5 + 0.5 * np.cos(xx * 1.1 - yy * 1.6 + phase)
        search_ripple = 0.5 + 0.5 * np.sin(r_center * 5.2 - search_phase)
        active_wave = wave * (1.0 - search_blend) + np.clip(wave * 0.52 + search_ripple * 0.62, 0.0, 1.0) * search_blend

        base_val = np.clip((0.14 + 0.34 * grad_drift + 0.24 * active_wave) * vig, 0.0, 1.0)
        col = dither3(base_val, b0, b1, b2, bayer, 0.86)

        if 0.001 < found_pulse < 0.999:
            ring_r = found_pulse * 2.25
            dist = r_center - ring_r
            fade = (1.0 - found_pulse) * min(1.0, found_pulse * 6.0)
            found_ring = np.exp(-(dist * dist) * 26.0) * fade
        else:
            found_ring = np.zeros_like(r_center)

        hue_sel = (wave2 + 0.35 * np.sin(xx * 0.8 + phase)) % 1.0
        t_val = np.clip((0.22 + 0.66 * (np.maximum(active_wave, 1e-4) ** 1.55)) * vig, 0.0, 1.0)
        th_p = dither4(t_val, b1, td, tm, th_c, bayer, 0.76)
        th_s = dither4(t_val, b1, td, ta, pip_c, bayer, 0.76)
        line_col = np.where((hue_sel < 0.54)[..., None], th_p, th_s)
        line_col = np.where((is_node & ((active_wave * vig) > 0.66))[..., None], node_c, line_col)
        line_col = np.where(((found_ring + bayer * 0.18) > 0.22)[..., None], found_c, line_col)

        non_line = np.where(((found_ring * 0.55 + bayer * 0.22) > 0.34)[..., None], tm, col)
        pip_on = is_pip & (((active_wave * vig) > 0.56) | (found_ring > 0.18))
        pip_col = np.where((found_ring > 0.18)[..., None], found_c, pip_c)
        non_line = np.where(pip_on[..., None], pip_col, non_line)

        rgb = np.where(is_line[..., None], line_col, non_line).astype(np.uint8)
        comp = composite_pixel_art(rgb, MENU_OV_RGB, MENU_OV_A)
        comp = draw_badge(comp, badge, badge_col)
        frames.append(comp)

    mp4 = OUT_DIR / "menu_transitions_demo.mp4"
    encode_mp4(frames, mp4, fps=FPS)
    # Save a 6-panel review strip showing every single state!
    idxs = [15, 85, 135, 185, 250, 305]
    row1 = np.concatenate([cv2.resize(frames[k], (512, 288), interpolation=cv2.INTER_AREA) for k in idxs[:3]], axis=1)
    row2 = np.concatenate([cv2.resize(frames[k], (512, 288), interpolation=cv2.INTER_AREA) for k in idxs[3:]], axis=1)
    cv2.imwrite(str(OUT_DIR / "menu_transitions_strip.png"), cv2.cvtColor(np.concatenate([row1, row2], axis=0), cv2.COLOR_RGB2BGR))
    print(f"menu_transitions_demo: {time.time() - t0:.1f}s -> {mp4.stat().st_size // 1024} KB", flush=True)


def render_gameplay_updated():
    t0 = time.time()
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    px = np.arange(W, dtype=np.float32)[None, :]
    py = np.arange(H, dtype=np.float32)[:, None]

    tile = 24.0
    d1 = np.mod(px + py, tile)
    d2 = np.mod(px - py, tile)
    is_line = (d1 < 0.5) | (d2 < 0.5)
    is_pip = (np.abs(d1 - 12.0) < 0.5) & (np.abs(d2 - 12.0) < 0.5)

    lb0, lb1, lb2 = rgb_f("ink_0"), rgb_f("red_0"), rgb_f("red_1")
    ll1, ll2, ll3, lpip = rgb_f("red_1"), rgb_f("red_2"), rgb_f("wood_1"), rgb_f("red_2")
    rb0, rb1, rb2 = rgb_f("ink_0"), rgb_f("green_0"), rgb_f("green_1")
    rl1, rl2, rl3, rpip = rgb_f("green_0"), rgb_f("green_1"), rgb_f("green_2"), rgb_f("green_2")

    side = 1.0 / (1.0 + np.exp(-xx * 6.0))
    use_right = (side + bayer * 0.38) > 0.5
    side_strength = np.clip(np.abs(xx) * 0.72 + 0.28, 0.0, 1.0)

    n_frames = 180
    frames = []
    for i in range(n_frames):
        th = 2.0 * np.pi * i / n_frames
        wave_l = 0.5 + 0.5 * np.sin((-xx * 2.2 + yy * 0.8) - th + 0.4 * np.sin(yy * 2.5))
        wave_r = 0.5 + 0.5 * np.sin((xx * 2.2 + yy * 0.8) - th + 0.4 * np.cos(yy * 2.5))

        base_l = dither3((0.26 + 0.38 * wave_l) * side_strength, lb0, lb1, lb2, bayer, 0.85)
        base_r = dither3((0.26 + 0.38 * wave_r) * side_strength, rb0, rb1, rb2, bayer, 0.85)
        col = np.where(use_right[..., None], base_r, base_l)

        t_l = np.clip(0.28 + 0.68 * (np.maximum(wave_l, 1e-4) ** 1.4), 0.0, 1.0)
        t_r = np.clip(0.28 + 0.68 * (np.maximum(wave_r, 1e-4) ** 1.4), 0.0, 1.0)
        line_l = dither4(t_l, lb0, ll1, ll2, ll3, bayer, 0.80)
        line_r = dither4(t_r, rb0, rl1, rl2, rl3, bayer, 0.80)
        line_col = np.where(use_right[..., None], line_r, line_l)

        col = np.where(is_line[..., None], line_col, col)
        col = np.where((is_pip & use_right & (wave_r > 0.62))[..., None], rpip, col)
        col = np.where((is_pip & (~use_right) & (wave_l > 0.62))[..., None], lpip, col)

        rgb = col.astype(np.uint8)
        frames.append(composite_pixel_art(rgb, GAME_OV_RGB, GAME_OV_A))

    mp4 = OUT_DIR / "gameplay_duel_updated.mp4"
    encode_mp4(frames, mp4, fps=FPS)
    strip = np.concatenate([cv2.resize(frames[k], (512, 288), interpolation=cv2.INTER_NEAREST) for k in (0, 60, 120)], axis=1)
    cv2.imwrite(str(OUT_DIR / "gameplay_duel_updated_strip.png"), cv2.cvtColor(strip, cv2.COLOR_RGB2BGR))
    print(f"gameplay_duel_updated: {time.time() - t0:.1f}s -> {mp4.stat().st_size // 1024} KB", flush=True)


if __name__ == "__main__":
    render_menu_demo()
    render_gameplay_updated()
