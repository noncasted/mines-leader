#!/usr/bin/env python3
"""Round 2 (Calm Strict Pixel-Art Edition): 6 quiet, non-distracting, 100% Apollo pixel-art
Gameplay dynamic background variants (512x288 native -> 1024x576 integer 2x, 30fps, 6.0s seamless MP4).
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import time
import cv2
import numpy as np

from bg_core import (
    C, W, H, FPS, N_FRAMES,
    tile_bayer4, dither_ramp, quantize_apollo_dither, verify_apollo,
    make_grid, periodic_fbm, curl_velocity, simulate_wave_pool, voronoi_caustics,
    load_overlay_native, composite_pixel_art, encode_mp4, save_review_strip,
)

BASE_V1 = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds")
OUT_DIR = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds_v2/gameplay")
OV_RGB, OV_A = load_overlay_native(BASE_V1 / "overlays/gameplay_ui_overlay.png")


# ---------------------------------------------------------------------------
# G1: Quiet Duel Gradient (Ultra-calm pixel-dithered crimson vs emerald/navy drift)
# ---------------------------------------------------------------------------
def render_g1() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    # Strictly darkest ambient ramps — 100% focus on boards & numbers
    ramp_l = [C["ink_0"], C["ink_1"], C["red_0"], C["purp_0"], C["red_1"]]
    ramp_r = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["green_0"], C["ink_3"]]

    side = 1.0 / (1.0 + np.exp(-xx * 4.5))
    vig = np.clip(1.04 - 0.24 * (yy * yy), 0.45, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        # Slow breathing diagonal gradient tide
        w_l = 0.5 + 0.5 * np.sin(xx * 1.15 + yy * 1.25 + th)
        w_r = 0.5 + 0.5 * np.cos(xx * 1.15 - yy * 1.25 - th)
        ribbon = 0.5 + 0.5 * np.sin((yy * 1.8 + 0.4 * np.sin(xx * 1.2 + th)) - th * 0.0)

        val_l = np.clip((0.18 + 0.44 * w_l + 0.20 * ribbon) * vig, 0.0, 1.0)
        val_r = np.clip((0.18 + 0.44 * w_r + 0.20 * ribbon) * vig, 0.0, 1.0)

        rgb_l = dither_ramp(val_l, ramp_l, bayer, strength=0.88)
        rgb_r = dither_ramp(val_r, ramp_r, bayer, strength=0.88)

        use_r = (side + bayer * 0.48) > 0.5
        rgb = np.where(use_r[..., None], rgb_r, rgb_l)

        if i == 0:
            verify_apollo(rgb, "G1")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "G1_quiet_duel_gradient", frames


# ---------------------------------------------------------------------------
# G2: Quiet Water Basin (Subtle 2D wave PDE reflecting off both stone boards)
# ---------------------------------------------------------------------------
def render_g2() -> tuple[str, list[np.ndarray]]:
    sh, sw = 144, 256
    obstacles = np.zeros((sh, sw), dtype=np.float32)
    obstacles[21:99, 12:90] = 1.0
    obstacles[21:99, 166:244] = 1.0

    # Gentle, slow ripples in the central channel & outer banks (zero loud glare!)
    drops = [
        (8,   0.50, 0.58, 5.8,  0.40),
        (68,  0.48, 0.22, 5.4,  0.36),
        (128, 0.52, 0.78, 5.6,  0.38),
    ]
    pool = simulate_wave_pool(
        sh, sw, N_FRAMES, drops, c2=0.14, damping=0.993, substeps=2,
        obstacles=obstacles, ambient_swell=0.020,
    )

    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    # Strictly dark nocturnal water ramps (muted plum-ink left vs deep teal-navy right)
    ramp_l = [C["ink_0"], C["ink_1"], C["red_0"], C["purp_0"], C["ink_3"], C["blue_0"]]
    ramp_r = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["green_0"], C["blue_1"]]
    side_r = np.clip((uu - 0.34) / 0.32, 0.0, 1.0)

    frames = []
    for i in range(N_FRAMES):
        hf = cv2.resize(pool[i], (W, H), interpolation=cv2.INTER_NEAREST)
        hf_s = cv2.GaussianBlur(hf, (5, 5), 1.2)
        gx = cv2.Sobel(hf_s, cv2.CV_32F, 1, 0, ksize=5) * 0.34
        gy = cv2.Sobel(hf_s, cv2.CV_32F, 0, 1, ksize=5) * 0.34

        # Subtle submerged diamond stonework gently refracted by passing water ripples
        rx = np.floor(uu * W + gx * 12.0)
        ry = np.floor(vv * H + gy * 12.0)
        d1 = np.abs(((rx + ry) % 24.0) - 12.0)
        d2 = np.abs(((rx - ry) % 24.0) - 12.0)
        grout = ((d1 < 1.0) | (d2 < 1.0)).astype(np.float32)

        inv_l = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
        nx, ny, nz = -gx * inv_l, -gy * inv_l, inv_l

        slope_light = np.clip((nx * (-0.48) + ny * (-0.56)) * 0.50, -0.15, 0.34)
        spec_soft = np.clip(nx * (-0.42) + ny * (-0.56) + nz * 0.71, 0.0, 1.0) ** 28

        lum = np.clip(0.24 + 0.10 * (1.0 - vv) + slope_light + grout * 0.14 + spec_soft * 0.34, 0.0, 1.0)
        rgb_l = dither_ramp(lum * 0.94, ramp_l, bayer, strength=0.88)
        rgb_r = dither_ramp(lum * 0.96, ramp_r, bayer, strength=0.88)

        use_r = (side_r + bayer * 0.46) > 0.5
        rgb = np.where(use_r[..., None], rgb_r, rgb_l)

        if i == 0:
            verify_apollo(rgb, "G2")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "G2_quiet_water_basin", frames


# ---------------------------------------------------------------------------
# G3: Living Duel Lattice (Native Game_Field crosshatch with subtle flowing color waves)
# ---------------------------------------------------------------------------
def render_g3() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    px = np.arange(W, dtype=np.int32)[None, :]
    py = np.arange(H, dtype=np.int32)[:, None]

    # Native 24x24 pixel diamond lattice matching Game_Field_Background_Tiles.aseprite!
    d1 = (px + py) % 24
    d2 = (px - py) % 24
    is_line = (d1 == 0) | (d2 == 0)
    is_pip = (d1 == 12) & (d2 == 12)

    base_l_ramp = [C["ink_0"], C["ink_1"], C["red_0"]]
    base_r_ramp = [C["ink_0"], C["ink_1"], C["blue_0"]]
    line_l_ramp = [C["ink_1"], C["red_0"], C["red_1"], C["wood_0"]]
    line_r_ramp = [C["ink_1"], C["blue_0"], C["green_0"], C["blue_1"]]

    side = 1.0 / (1.0 + np.exp(-xx * 6.0))

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        # Slow waves rippling gently from outer edges toward the center duel line
        wave_l = 0.5 + 0.5 * np.sin((-xx * 2.2 + yy * 0.8) - th + 0.4 * np.sin(yy * 2.5))
        wave_r = 0.5 + 0.5 * np.sin((xx * 2.2 + yy * 0.8) - th + 0.4 * np.cos(yy * 2.5))

        b_l = dither_ramp(np.clip(0.16 + 0.34 * wave_l, 0, 1), base_l_ramp, bayer, strength=0.85)
        b_r = dither_ramp(np.clip(0.16 + 0.34 * wave_r, 0, 1), base_r_ramp, bayer, strength=0.85)
        use_r = (side + bayer * 0.38) > 0.5
        rgb = np.where(use_r[..., None], b_r, b_l)

        # Quiet glowing wave travelling strictly along the crisp 1px diagonal threads!
        t_l = dither_ramp(np.clip(0.22 + 0.68 * (wave_l ** 1.5), 0, 1), line_l_ramp, bayer, strength=0.80)
        t_r = dither_ramp(np.clip(0.22 + 0.68 * (wave_r ** 1.5), 0, 1), line_r_ramp, bayer, strength=0.80)
        t_rgb = np.where(use_r[..., None], t_r, t_l)

        rgb = np.where(is_line[..., None], t_rgb, rgb)
        # Subtle center-axis pip pulse
        pip_l = is_pip & (~use_r) & (wave_l > 0.68)
        pip_r = is_pip & use_r & (wave_r > 0.68)
        rgb = np.where(pip_l[..., None], np.asarray(C["wood_0"], dtype=np.uint8), rgb)
        rgb = np.where(pip_r[..., None], np.asarray(C["ink_4"], dtype=np.uint8), rgb)

        if i == 0:
            verify_apollo(rgb, "G3")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "G3_living_duel_lattice", frames


# ---------------------------------------------------------------------------
# G4: Quiet Dual Pixel Tides (Low-contrast chunky 256x144 Balatro shadow swirl)
# ---------------------------------------------------------------------------
def render_g4() -> tuple[str, list[np.ndarray]]:
    gh, gw = 144, 256
    uu, vv, xx, yy = make_grid(gh, gw)
    bayer = tile_bayer4(gh, gw)

    # Strictly deep shadow ramps — NO bright yellow/orange center blob!
    ramp_enemy = [C["ink_0"], C["ink_1"], C["red_0"], C["purp_0"], C["red_1"]]
    ramp_player = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["green_0"], C["blue_1"]]
    vig = np.clip(1.04 - 0.24 * (yy * yy), 0.46, 1.0)
    # Dark obsidian trench softly separating the two sides behind Timer/SKIP
    trench = 1.0 - 0.36 * np.exp(-(xx * xx) * 10.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        wx = periodic_fbm(xx * 1.3, yy * 1.3, th, seed=13, octaves=3)
        wy = periodic_fbm(xx * 1.3 + 2.7, yy * 1.3 - 3.1, th, seed=29, octaves=3)
        seam_x = xx + 0.14 * wx + 0.06 * np.sin(yy * 2.4 + th)
        side = 1.0 / (1.0 + np.exp(-seam_x * 5.0))

        u_l = xx * 1.45 + wx * 0.95
        v_l = yy * 1.45 + wy * 0.95
        f_l = periodic_fbm(u_l + 0.35 * np.sin(v_l * 2.0 - th), v_l + 0.35 * np.cos(u_l * 2.0 + th), th, seed=41, octaves=3)

        u_r = xx * 1.45 - wx * 0.95
        v_r = yy * 1.45 - wy * 0.95
        f_r = periodic_fbm(u_r + 0.35 * np.sin(v_r * 2.0 + th), v_r + 0.35 * np.cos(u_r * 2.0 - th), -th, seed=53, octaves=3)

        val_l = np.clip((0.20 + 0.56 * (0.5 + 0.5 * np.sin(f_l * 4.8 + yy * 1.5 - th))) * vig * trench, 0.0, 1.0)
        val_r = np.clip((0.20 + 0.56 * (0.5 + 0.5 * np.sin(f_r * 4.8 - yy * 1.5 + th))) * vig * trench, 0.0, 1.0)

        rgb_l = dither_ramp(val_l, ramp_enemy, bayer, strength=0.88)
        rgb_r = dither_ramp(val_r, ramp_player, bayer, strength=0.88)

        use_r = (side + bayer * 0.45) > 0.5
        rgb = np.where(use_r[..., None], rgb_r, rgb_l)

        if i == 0:
            verify_apollo(rgb, "G4")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "G4_quiet_pixel_tides", frames


# ---------------------------------------------------------------------------
# G5: Abyssal Caustic Floor (Peaceful dark underwater Voronoi caustics + depth contours)
# ---------------------------------------------------------------------------
def render_g5() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    # Strictly deep abyssal sea tones (NO bright cyan flashes, NO neon sonar donut!)
    ramp_sea = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["ink_3"], C["blue_1"]]
    bathy_f = periodic_fbm(xx * 1.35, yy * 1.35, 0.0, seed=303, octaves=3)
    contours = np.exp(-((np.sin(bathy_f * 12.0)) ** 2) * 140.0) * 0.14

    r = np.hypot(xx * 0.55, yy * 0.85)
    vig = np.clip(1.04 - 0.28 * (r ** 1.3), 0.38, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        dx = 0.05 * np.sin(yy * 2.0 + th)
        dy = 0.04 * np.cos(xx * 1.8 - th)
        c1 = voronoi_caustics(xx * 1.10 + dx, yy * 1.10 + dy, th, n_pts=28, seed=404, orbit_r=0.12, speed=1)
        c2 = voronoi_caustics(xx * 1.48 - dy, yy * 1.48 + dx, -th, n_pts=24, seed=409, orbit_r=0.10, speed=1)
        caust = np.clip(c1 * 0.55 + c2 * 0.35, 0.0, 1.0)

        lum = (0.14 + 0.12 * (1.0 - vv) + contours + caust * 0.46) * vig
        rgb = dither_ramp(np.clip(lum, 0.0, 1.0), ramp_sea, bayer, strength=0.88)

        if i == 0:
            verify_apollo(rgb, "G5")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "G5_abyssal_caustic_floor", frames


# ---------------------------------------------------------------------------
# G6: Dark Slate Ripples & Tactile Hex (Crisp pixel wave relief + faint submerged hex)
# ---------------------------------------------------------------------------
def render_g6() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    # Crisp 1px submerged isometric diamond/hex mesh
    gx_u = uu * W
    gy_u = vv * H
    p1 = np.abs(((gx_u * 0.866 + gy_u * 0.5) % 24.0) - 12.0)
    p2 = np.abs(((gx_u * 0.866 - gy_u * 0.5) % 24.0) - 12.0)
    p3 = np.abs(((gy_u) % 24.0) - 12.0)
    is_hex = (np.minimum(np.minimum(p1, p2), p3) < 0.75).astype(np.float32)

    ramp_l = [C["ink_0"], C["ink_1"], C["ink_2"], C["red_0"], C["purp_0"], C["wood_0"]]
    ramp_r = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["ink_3"], C["blue_1"]]
    side = 1.0 / (1.0 + np.exp(-xx * 4.5))
    vig = np.clip(1.04 - 0.24 * (yy * yy), 0.44, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        # Slow diagonal rolling liquid waves across dark slate
        wx = periodic_fbm(xx * 1.15, yy * 1.15, th, seed=111, octaves=3)
        wy = periodic_fbm(xx * 1.15 + 3.5, yy * 1.15 - 2.0, th, seed=127, octaves=3)
        wave = 0.5 + 0.5 * np.sin((xx * 1.9 + yy * 1.2 + wx * 1.1 - wy * 0.7) - th)
        crest = wave ** 2.2

        # Submerged hex lines softly revealed ONLY on the shallow dark wave crests!
        val = np.clip((0.14 + 0.42 * crest + is_hex * (0.08 + 0.36 * crest)) * vig, 0.0, 1.0)

        rgb_l = dither_ramp(val * 0.94, ramp_l, bayer, strength=0.88)
        rgb_r = dither_ramp(val * 0.96, ramp_r, bayer, strength=0.88)

        use_r = (side + bayer * 0.44) > 0.5
        rgb = np.where(use_r[..., None], rgb_r, rgb_l)

        if i == 0:
            verify_apollo(rgb, "G6")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "G6_dark_slate_ripples", frames


def run_variant(fn):
    t0 = time.time()
    name, frames = fn()
    mp4 = OUT_DIR / f"{name}.mp4"
    encode_mp4(frames, mp4, fps=FPS)
    cv2.imwrite(str(OUT_DIR / f"{name}.png"), cv2.cvtColor(frames[0], cv2.COLOR_RGB2BGR))
    save_review_strip(frames, OUT_DIR / f"{name}_strip.png", indices=(0, 60, 120))
    return f"{name}: {time.time() - t0:.1f}s -> {mp4.stat().st_size // 1024} KB"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    funcs = [render_g1, render_g2, render_g3, render_g4, render_g5, render_g6]
    with ProcessPoolExecutor(max_workers=6) as ex:
        for res in ex.map(run_variant, funcs):
            print(res, flush=True)


if __name__ == "__main__":
    main()
