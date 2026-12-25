#!/usr/bin/env python3
"""Iteration 2 (Polished): Generate 6 distinct, seamless-looping dynamic Gameplay background variants
(1024x576, 30fps, 5.0s MP4) composited beneath the authentic Mines Leader 1v1 Gameplay UI.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import time
import cv2
import numpy as np

from bg_core import (
    C, W, H, OUT_W, OUT_H, FPS, N_FRAMES,
    tile_bayer4, dither_ramp, smooth_ramp, make_grid,
    periodic_fbm, curl_velocity, simulate_wave_pool, voronoi_caustics,
    load_overlay, composite_on_bg, encode_mp4, save_review_strip,
)

BASE = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds")
OUT_DIR = BASE / "gameplay"
OV_RGB, OV_A = load_overlay(BASE / "overlays/gameplay_ui_overlay.png")


# ---------------------------------------------------------------------------
# G1: Dual-Tide Clash (Refined Balatro-swirl crimson vs emerald currents + crisp seam)
# ---------------------------------------------------------------------------
def render_g1() -> tuple[str, list[np.ndarray]]:
    gh, gw = 144, 256
    uu, vv, xx, yy = make_grid(gh, gw)
    bayer = tile_bayer4(gh, gw)

    ramp_enemy = [C["ink_0"], C["ink_1"], C["red_0"], C["red_1"], C["purp_1"], C["red_2"], C["purp_2"]]
    ramp_player = [C["ink_0"], C["ink_1"], C["blue_0"], C["green_0"], C["blue_1"], C["green_1"], C["blue_2"]]
    ramp_clash = [C["ink_0"], C["gold_0"], C["gold_2"], C["gold_3"], C["gold_4"]]

    vig = np.clip(1.05 - 0.20 * (yy * yy), 0.48, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        # Iterative liquid swirl warp for silky Balatro-like eddies on both sides
        wx = periodic_fbm(xx * 1.45, yy * 1.45, th, seed=13, octaves=3)
        wy = periodic_fbm(xx * 1.45 + 2.7, yy * 1.45 - 3.1, th, seed=29, octaves=3)

        # Smooth oscillating clash frontline right down the center channel
        seam_x = xx + 0.16 * wx + 0.08 * np.sin(yy * 3.0 + th)
        side = 1.0 / (1.0 + np.exp(-seam_x * 5.2))

        # Swirl flow fields
        u_l = xx * 1.65 + wx * 1.15
        v_l = yy * 1.65 + wy * 1.15
        f_l = periodic_fbm(u_l + 0.45 * np.sin(v_l * 2.2 - th), v_l + 0.45 * np.cos(u_l * 2.2 + th), th, seed=41, octaves=3)

        u_r = xx * 1.65 - wx * 1.15
        v_r = yy * 1.65 - wy * 1.15
        f_r = periodic_fbm(u_r + 0.45 * np.sin(v_r * 2.2 + th), v_r + 0.45 * np.cos(u_r * 2.2 - th), -th, seed=53, octaves=3)

        val_l = np.clip((0.26 + 0.62 * (0.5 + 0.5 * np.sin(f_l * 5.6 + yy * 1.8 - th))) * 0.86 * vig, 0.0, 1.0)
        val_r = np.clip((0.26 + 0.62 * (0.5 + 0.5 * np.sin(f_r * 5.6 - yy * 1.8 + th))) * 0.86 * vig, 0.0, 1.0)

        rgb_l = dither_ramp(val_l, ramp_enemy, bayer, strength=0.90)
        rgb_r = dither_ramp(val_r, ramp_player, bayer, strength=0.90)

        use_r = (side + bayer * 0.44) > 0.5
        rgb = np.where(use_r[..., None], rgb_r, rgb_l)

        # Razor-thin golden tension filament right along the colliding eddy seam (never blobby!)
        seam_line = np.exp(-((seam_x) ** 2) * 320.0) * (0.55 + 0.45 * np.sin(yy * 5.0 - th * 2.0 + wy * 2.8))
        # Subtle dark-gold aura flanking it
        seam_aura = np.exp(-((seam_x) ** 2) * 45.0) * 0.22
        g_val = np.clip((seam_line + seam_aura) * 0.92, 0.0, 1.0)
        gold_rgb = dither_ramp(g_val, ramp_clash, bayer, strength=0.82)
        use_gold = (g_val + bayer * 0.16) > 0.30
        rgb = np.where(use_gold[..., None], gold_rgb, rgb)

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "G1_dual_tide_clash", frames


# ---------------------------------------------------------------------------
# G2: Calm Water Table (Glassy 2D wave PDE reflecting off both stone boards)
# ---------------------------------------------------------------------------
def render_g2() -> tuple[str, list[np.ndarray]]:
    sh, sw = 144, 256
    obstacles = np.zeros((sh, sw), dtype=np.float32)
    obstacles[21:99, 12:90] = 1.0
    obstacles[21:99, 166:244] = 1.0

    # Serene, gentle ripples emerging cleanly in the duel channel & margins
    drops = [
        (5,   0.50, 0.56, 4.8,  0.64),
        (35,  0.46, 0.22, 4.4,  0.58),
        (65,  0.54, 0.76, 4.6,  0.60),
        (95,  0.03, 0.48, 4.5,  0.58),
        (120, 0.97, 0.52, 4.5,  0.58),
    ]
    pool = simulate_wave_pool(
        sh, sw, N_FRAMES, drops, c2=0.18, damping=0.992, substeps=2,
        obstacles=obstacles, ambient_swell=0.028,
    )

    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    # Cohesive calm dark water ramps (subtle plum-slate left vs deep teal-cobalt right)
    ramp_left = [C["ink_0"], C["ink_1"], C["red_0"], C["purp_0"], C["blue_0"], C["blue_1"], C["blue_2"], C["blue_3"]]
    ramp_right = [C["ink_0"], C["ink_1"], C["blue_0"], C["green_0"], C["blue_1"], C["blue_2"], C["blue_3"], C["blue_4"]]

    side_r = np.clip((uu - 0.34) / 0.32, 0.0, 1.0)

    frames = []
    for i in range(N_FRAMES):
        hf = cv2.resize(pool[i], (W, H), interpolation=cv2.INTER_CUBIC)
        gx = cv2.Sobel(hf, cv2.CV_32F, 1, 0, ksize=5) * 0.40
        gy = cv2.Sobel(hf, cv2.CV_32F, 0, 1, ksize=5) * 0.40

        # Submerged dark temple stone diamond tiles refracting gently beneath the water
        rx = uu * W + gx * 20.0
        ry = vv * H + gy * 20.0
        d1 = np.abs(((rx + ry) % 28.0) - 14.0)
        d2 = np.abs(((rx - ry) % 28.0) - 14.0)
        grout = np.exp(-np.minimum(d1, d2) * 1.15)

        inv_l = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
        nx, ny, nz = -gx * inv_l, -gy * inv_l, inv_l

        # Smooth glassy specular (no harsh blotchy binary white patches!)
        spec = np.clip(nx * (-0.42) + ny * (-0.56) + nz * 0.71, 0.0, 1.0) ** 24
        slope_shade = np.clip((nx * (-0.48) + ny * (-0.55)) * 0.40, -0.14, 0.26)
        lap = cv2.Laplacian(hf, cv2.CV_32F, ksize=5)
        caust = np.clip(-lap * 0.25, 0.0, 1.0) ** 1.35

        lum = np.clip(0.19 + 0.09 * (1.0 - vv) + slope_shade + grout * 0.13 + caust * 0.22 + spec * 0.56, 0.0, 1.0)
        rgb_l = dither_ramp(lum * 0.92, ramp_left, bayer, strength=0.88)
        rgb_r = dither_ramp(lum * 0.96, ramp_right, bayer, strength=0.88)

        use_r = (side_r + bayer * 0.45) > 0.5
        rgb = np.where(use_r[..., None], rgb_r, rgb_l)

        # Tiny pinpoint 1px moonlight glint ONLY on absolute peak crests
        spark = spec > 0.78
        rgb = np.where(spark[..., None], np.asarray(C["blue_5"], dtype=np.uint8), rgb)

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "G2_water_table", frames


# ---------------------------------------------------------------------------
# G3: Iridescent Obsidian Drift (Lush, distraction-free smooth flowing gradient)
# ---------------------------------------------------------------------------
def render_g3() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(OUT_H, OUT_W)
    grain = tile_bayer4(OUT_H, OUT_W)[..., None] * 2.2

    c_obs = np.array(C["ink_0"], dtype=np.float32)
    c_mid = np.array(C["ink_1"], dtype=np.float32)
    c_red = np.array(C["red_2"], dtype=np.float32)
    c_prp = np.array(C["purp_2"], dtype=np.float32)
    c_grn = np.array(C["green_1"], dtype=np.float32)
    c_blu = np.array(C["blue_2"], dtype=np.float32)
    c_cyn = np.array(C["blue_3"], dtype=np.float32)
    c_gld = np.array(C["gold_3"], dtype=np.float32)

    w_left = np.clip(0.58 - xx * 0.44, 0.0, 1.0) ** 1.15
    w_right = np.clip(0.58 + xx * 0.44, 0.0, 1.0) ** 1.15
    center_band = np.exp(-(xx * xx) * 2.8)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        s1 = 0.5 + 0.5 * np.sin(xx * 1.15 + yy * 1.45 + th)
        s2 = 0.5 + 0.5 * np.cos(xx * 1.35 - yy * 1.25 - th)
        ribbon1 = np.exp(-((yy * 1.25 + 0.38 * np.sin(xx * 1.2 + th) + 0.18 * np.cos(yy * 2.0 - th)) ** 2) * 3.2)
        ribbon2 = np.exp(-((yy * 1.15 - 0.32 * np.cos(xx * 1.0 - th)) ** 2) * 3.6)
        diag_sheen = (0.5 + 0.5 * np.sin(xx * 2.4 - yy * 2.6 + th)) ** 5

        left_col = c_red * (0.55 + 0.45 * s1[..., None]) + c_prp * (0.45 - 0.45 * s1[..., None])
        right_col = c_blu * (0.55 + 0.45 * s2[..., None]) + c_grn * (0.45 - 0.45 * s2[..., None])

        base = c_obs * 0.62 + c_mid * 0.38
        col = (
            base
            + left_col * (w_left[..., None] * (0.34 + 0.32 * ribbon1[..., None]))
            + right_col * (w_right[..., None] * (0.38 + 0.34 * ribbon2[..., None]))
            + (c_cyn * 0.45 + c_gld * 0.55) * ((center_band * (0.28 + 0.72 * diag_sheen))[..., None] * 0.34)
            + (c_prp * 0.42 + c_cyn * 0.58) * ((ribbon1 * diag_sheen)[..., None] * 0.28)
        )

        col *= np.clip(1.04 - 0.22 * (yy * yy), 0.52, 1.0)[..., None]
        col += grain
        rgb = np.clip(col, 0, 255).astype(np.uint8)
        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "G3_obsidian_drift", frames


# ---------------------------------------------------------------------------
# G4: Abyssal Sonar & Bathymetric Caustics (Refined razor-thin naval sonar!)
# ---------------------------------------------------------------------------
def render_g4() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    sx, sy = xx, yy - 0.06
    r = np.hypot(sx, sy)
    ang = np.arctan2(sy, sx)

    # Cohesive naval submarine Apollo ramp
    ramp_sea = [C["ink_0"], C["ink_1"], C["blue_0"], C["blue_1"], C["blue_2"], C["blue_3"], C["blue_4"], C["blue_5"]]

    # Organic underwater bathymetric depth contour lines
    bathy_f = periodic_fbm(xx * 1.45, yy * 1.45, 0.0, seed=303, octaves=3)
    contours = np.exp(-((np.sin(bathy_f * 14.0)) ** 2) * 110.0) * 0.16

    # Subtle range-finder ticks & faint concentric compass rings around center
    static_rings = np.exp(-((np.sin(r * 10.5)) ** 2) * 260.0) * 0.09 * np.clip(1.0 - r * 0.45, 0.0, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        t_norm = i / float(N_FRAMES)

        # Gentle underwater Voronoi caustics
        dx = 0.06 * np.sin(yy * 2.2 + th)
        dy = 0.05 * np.cos(xx * 2.0 - th)
        c1 = voronoi_caustics(xx * 1.15 + dx, yy * 1.15 + dy, th, n_pts=34, seed=404, orbit_r=0.14, speed=1)
        c2 = voronoi_caustics(xx * 1.55 - dy, yy * 1.55 + dx, -th, n_pts=28, seed=409, orbit_r=0.11, speed=1)
        caust = np.clip(c1 * 0.65 + c2 * 0.38, 0.0, 1.0)

        # Delicate razor-thin expanding sonar wavefronts (with soft trailing fade behind front!)
        pulse = np.zeros_like(r)
        for offset in (0.0, 0.5):
            pr = ((t_norm * 2.0 + offset) % 1.0) * 2.25
            dr = r - pr
            # Crisp thin leading edge + soft inward decay tail
            front = np.exp(-(dr * dr) * 1600.0)
            tail = np.where((dr <= 0.0) & (dr > -0.22), np.exp(dr * 18.0) * 0.42, 0.0)
            fade = np.clip(1.0 - pr / 2.25, 0.0, 1.0) * np.clip(pr * 4.5, 0.0, 1.0)
            pulse = np.maximum(pulse, (front + tail) * fade)

        # Smooth rotating submarine radar sweep (1 full rev per loop)
        da = (ang - th + np.pi) % (2.0 * np.pi) - np.pi
        sweep = np.where((da <= 0.0) & (da > -0.85), np.exp(da * 4.2), 0.0) * np.clip(1.0 - r * 0.36, 0.22, 1.0)
        # Bright thin radar needle at da ~= 0
        needle = np.exp(-(da * da) * 2400.0) * np.clip(1.0 - r * 0.35, 0.15, 1.0) * np.where(r > 0.08, 1.0, 0.0)

        vig = np.clip(1.04 - 0.24 * (r ** 1.3), 0.34, 1.0)
        lum = (
            0.11 + 0.12 * (1.0 - vv)
            + contours + static_rings
            + caust * 0.28
            + sweep * 0.24
            + needle * 0.36
            + pulse * 0.46
        ) * vig
        rgb = dither_ramp(np.clip(lum, 0.0, 1.0), ramp_sea, bayer, strength=0.88)

        # Subtle warm amber-gold echo blips where sonar ring crosses bathymetric contours
        echo = (pulse * contours * 5.0 + bayer * 0.12) > 0.38
        rgb = np.where(echo[..., None], np.asarray(C["gold_4"], dtype=np.uint8), rgb)

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "G4_sonar_caustics", frames


# ---------------------------------------------------------------------------
# G5: Volcanic Ember vs Frost-Sea Marbling (Curl-advected dual Suminagashi ink)
# ---------------------------------------------------------------------------
def render_g5() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    left_mask = np.clip((-xx - 0.04) / 0.50, 0.0, 1.0)
    right_mask = np.clip((xx - 0.04) / 0.50, 0.0, 1.0)
    trench = 1.0 - 0.38 * np.exp(-(xx * xx) * 14.0)

    ink_l_ramp = [C["ink_0"], C["ink_1"], C["red_0"], C["red_1"], C["wood_0"], C["purp_1"]]
    vein_l_ramp = [C["red_1"], C["red_2"], C["red_3"], C["gold_3"], C["gold_4"], C["gold_5"]]

    ink_r_ramp = [C["ink_0"], C["ink_1"], C["blue_0"], C["green_0"], C["blue_1"], C["ink_3"]]
    vein_r_ramp = [C["green_0"], C["blue_1"], C["blue_2"], C["blue_3"], C["blue_4"], C["blue_5"]]

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        px, py = xx.copy(), yy.copy()
        for step_k, sc in [(1, 0.48), (2, 0.34)]:
            vx, vy = curl_velocity(px * 1.28, py * 1.28, th, seed=61 + step_k * 11)
            px = px + vx * sc
            py = py + vy * sc

        d = np.hypot(px * 0.9, py * 1.1) + 0.36 * np.sin(px * 1.75 + py * 1.45)
        ink_band = (0.20 + 0.64 * (0.5 + 0.5 * np.sin(d * 5.6 + 0.6 * np.cos(px * 1.3)))) * trench

        # Primary + delicate secondary hairline marbling veins
        vein1 = np.exp(-((np.sin(d * 4.6 + 0.4 * py)) ** 2) * 175.0)
        vein2 = np.exp(-((np.sin(d * 9.2 - 0.35 * px + 1.0)) ** 2) * 320.0) * 0.55
        vein = (vein1 + vein2) * trench
        shimmer = 0.60 + 0.40 * np.sin(yy * 2.8 + th + px)

        rgb_l = dither_ramp(np.clip(ink_band, 0, 1), ink_l_ramp, bayer, strength=0.88)
        v_l_val = np.clip(vein * (0.70 + 0.45 * shimmer) * (0.42 + 0.58 * left_mask), 0, 1)
        v_l_rgb = dither_ramp(v_l_val, vein_l_ramp, bayer, strength=0.82)
        rgb_l = np.where(((v_l_val + bayer * 0.14) > 0.24)[..., None], v_l_rgb, rgb_l)

        rgb_r = dither_ramp(np.clip(ink_band, 0, 1), ink_r_ramp, bayer, strength=0.88)
        v_r_val = np.clip(vein * (0.70 + 0.45 * shimmer) * (0.42 + 0.58 * right_mask), 0, 1)
        v_r_rgb = dither_ramp(v_r_val, vein_r_ramp, bayer, strength=0.82)
        rgb_r = np.where(((v_r_val + bayer * 0.14) > 0.24)[..., None], v_r_rgb, rgb_r)

        side = 1.0 / (1.0 + np.exp(-xx * 5.2))
        rgb = np.where(((side + bayer * 0.42) > 0.5)[..., None], rgb_r, rgb_l)

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "G5_ember_vs_sea", frames


# ---------------------------------------------------------------------------
# G6: Liquid Obsidian & Tactile Hex Caustics (Refined restrained prestige metal)
# ---------------------------------------------------------------------------
def render_g6() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    grain = tile_bayer4(OUT_H, OUT_W)[..., None] * 2.2

    gx_u = uu * W
    gy_u = vv * H
    p1 = np.abs(((gx_u * 0.866 + gy_u * 0.5) % 24.0) - 12.0)
    p2 = np.abs(((gx_u * 0.866 - gy_u * 0.5) % 24.0) - 12.0)
    p3 = np.abs(((gy_u) % 24.0) - 12.0)
    lattice = np.exp(-np.minimum(np.minimum(p1, p2), p3) * 1.55)

    vig = np.clip(1.06 - 0.24 * (yy * yy) - 0.08 * (xx * xx), 0.38, 1.0)
    # Soft calm behind center timer & SKIP so HUD contrast stays razor-sharp
    hud_calm = 1.0 - 0.22 * np.exp(-((xx * 2.2) ** 2 + ((yy + 0.25) * 1.8) ** 2))

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        wx = periodic_fbm(xx * 1.2, yy * 1.2, th, seed=111, octaves=3)
        wy = periodic_fbm(xx * 1.2 + 3.7, yy * 1.2 - 2.1, th, seed=127, octaves=3)
        hf = (
            periodic_fbm(xx * 1.6 + wx * 0.9, yy * 1.6 + wy * 0.9, th, seed=139, octaves=3)
            + 0.22 * np.sin(xx * 2.2 + yy * 1.4 + th)
        )

        gx = cv2.Sobel(hf, cv2.CV_32F, 1, 0, ksize=5) * 3.8
        gy = cv2.Sobel(hf, cv2.CV_32F, 0, 1, ksize=5) * 3.8
        slope = np.hypot(gx, gy)
        inv_l = 1.0 / np.sqrt(slope * slope + 1.0)
        nx, ny, nz = -gx * inv_l, -gy * inv_l, inv_l

        fresnel = np.clip(1.0 - nz, 0.0, 1.0) ** 0.88
        spec1 = np.clip(nx * (-0.50) + ny * (-0.58) + nz * 0.64, 0.0, 1.0) ** 13
        spec2 = np.clip(nx * 0.52 + ny * 0.36 + nz * 0.77, 0.0, 1.0) ** 16

        # Curated dark jewel thin-film sheen (sapphire / violet / bronze — zero harsh glare!)
        phase = (2.1 + 2.2 * hf + 1.0 * wx) * (0.9 + 0.65 * nz) * 1.9 + slope * 1.0
        irid_r = np.maximum(0.0, 0.48 + 0.52 * np.cos(phase + 0.4)) ** 1.4
        irid_g = np.maximum(0.0, 0.40 + 0.46 * np.cos(phase + 2.5)) ** 1.55
        irid_b = np.maximum(0.0, 0.52 + 0.48 * np.cos(phase + 4.2)) ** 1.3

        base_r = 9.0 + 11.0 * np.clip(hf + 0.5, 0, 1)
        base_g = 12.0 + 14.0 * np.clip(hf + 0.5, 0, 1)
        base_b = 20.0 + 24.0 * np.clip(hf + 0.5, 0, 1)

        sheen = np.clip(fresnel * 0.76 + spec1 * 0.48, 0.0, 1.0)
        # Controlled tactile hex glint strictly along liquid wave crests!
        grid_glint = lattice * np.clip(0.14 + 0.95 * fresnel + 0.95 * spec1, 0.0, 1.05)

        col_r = base_r + (irid_r * 74.0 + 14.0) * sheen + spec1 * 46.0 + spec2 * 42.0 + grid_glint * 38.0
        col_g = base_g + (irid_g * 68.0 + 16.0) * sheen + spec1 * 50.0 + spec2 * 32.0 + grid_glint * 48.0
        col_b = base_b + (irid_b * 96.0 + 24.0) * sheen + spec1 * 72.0 + spec2 * 20.0 + grid_glint * 64.0

        col = np.stack([col_r, col_g, col_b], axis=-1) * (vig * hud_calm)[..., None]
        col_up = cv2.resize(col, (OUT_W, OUT_H), interpolation=cv2.INTER_CUBIC) + grain
        rgb = np.clip(col_up, 0, 255).astype(np.uint8)
        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "G6_liquid_mercury", frames


def run_variant(fn):
    t0 = time.time()
    name, frames = fn()
    mp4 = OUT_DIR / f"{name}.mp4"
    encode_mp4(frames, mp4, fps=FPS)
    cv2.imwrite(str(OUT_DIR / f"{name}.png"), cv2.cvtColor(frames[0], cv2.COLOR_RGB2BGR))
    save_review_strip(frames, OUT_DIR / f"{name}_strip.png", indices=(0, 50, 100))
    dt = time.time() - t0
    return f"{name}: {dt:.1f}s -> {mp4.stat().st_size // 1024} KB"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    funcs = [render_g1, render_g2, render_g3, render_g4, render_g5, render_g6]
    with ProcessPoolExecutor(max_workers=6) as ex:
        for res in ex.map(run_variant, funcs):
            print(res, flush=True)


if __name__ == "__main__":
    main()
