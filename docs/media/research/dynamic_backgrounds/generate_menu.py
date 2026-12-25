#!/usr/bin/env python3
"""Iteration 2 (Polished): Generate 6 distinct, seamless-looping dynamic Menu background variants
(1024x576, 30fps, 5.0s MP4) composited beneath the authentic Mines Leader Menu Play UI.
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
OUT_DIR = BASE / "menu"
OV_RGB, OV_A = load_overlay(BASE / "overlays/menu_ui_overlay.png")


# ---------------------------------------------------------------------------
# M1: Arcane Vortex (True Balatro-style iterative pixel-dithered Apollo swirl)
# ---------------------------------------------------------------------------
def render_m1() -> tuple[str, list[np.ndarray]]:
    # Crisp 2x2 pixel-art shader (256x144 -> 512x288 -> 1024x576)
    gh, gw = 144, 256
    uu, vv, xx, yy = make_grid(gh, gw)
    bayer = tile_bayer4(gh, gw)
    r = np.hypot(xx, yy)
    ang = np.arctan2(yy, xx)

    # Multi-hue Balatro-style Apollo palette blends (sapphire, amethyst, royal crimson, obsidian)
    c_obs = np.array(C["ink_0"], dtype=np.float32)
    c_mid = np.array(C["ink_1"], dtype=np.float32)
    c_blu1 = np.array(C["blue_0"], dtype=np.float32)
    c_blu2 = np.array(C["blue_2"], dtype=np.float32)
    c_prp1 = np.array(C["purp_1"], dtype=np.float32)
    c_prp2 = np.array(C["purp_2"], dtype=np.float32)
    c_red1 = np.array(C["red_1"], dtype=np.float32)
    c_red2 = np.array(C["red_2"], dtype=np.float32)
    c_gld = np.array(C["gold_3"], dtype=np.float32)

    # Full Apollo LUT for crisp palette quantization with Bayer dithering
    apollo_subset = np.array([
        C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["blue_1"], C["blue_2"], C["blue_3"],
        C["purp_0"], C["purp_1"], C["purp_2"], C["purp_3"],
        C["red_0"], C["red_1"], C["red_2"], C["gold_0"], C["gold_2"], C["gold_3"], C["gold_4"],
    ], dtype=np.float32)

    vig = np.clip(1.06 - 0.30 * (r ** 1.4), 0.28, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        # Authentic Balatro iterative domain-folding swirl (strictly 2pi-periodic!)
        # Spiral polar twist around center
        twist = ang + 1.65 * np.exp(-r * 0.62) - 0.55 * r
        px = r * np.cos(twist) * 1.45
        py = r * np.sin(twist) * 1.45

        uvx, uvy = px.copy(), py.copy()
        uv2x = uvx + uvy
        for k in range(1, 5):
            # Iterative sinusoidal liquid fold
            speed_s = 1 if k % 2 == 1 else -1
            uv2x = uv2x + np.sin(np.maximum(uvx, uvy)) + uvx
            uvx = uvx + 0.52 * np.cos(3.1 * uvy + speed_s * th + 0.35 * np.sin(uv2x))
            uvy = uvy + 0.52 * np.sin(3.1 * uvx - speed_s * th - 0.35 * np.cos(uv2x))
            uvx = uvx - 0.85 * np.cos(uvx + uvy) - 0.85 * np.sin(uvx * 0.711 - uvy)

        # Paint value from folded fluid length
        paint = np.clip(np.hypot(uvx, uvy) * 0.17, 0.0, 2.0)
        c1p = np.clip(1.0 - np.abs(paint - 0.95) * 1.35, 0.0, 1.0)
        c2p = np.clip(1.0 - np.abs(paint - 1.55) * 1.45, 0.0, 1.0)
        c3p = np.clip(1.0 - c1p - c2p, 0.0, 1.0)

        # Subtle color cycling between sapphire-amethyst and amethyst-crimson
        hue_wave = 0.5 + 0.5 * np.sin(paint * 2.2 + ang * 1.0 + th)
        band1 = c_blu2 * (1.0 - hue_wave[..., None]) + c_prp2 * hue_wave[..., None]
        band2 = c_red2 * (0.45 + 0.55 * hue_wave[..., None]) + c_prp1 * (0.55 - 0.55 * hue_wave[..., None])
        base = c_obs * 0.6 + c_blu1 * 0.4

        # Controlled rich royal luminance so swirls shine vividly while UI pops effortlessly
        col = (
            base * (0.42 + 0.58 * c3p[..., None])
            + band1 * (c1p[..., None] * 1.08)
            + band2 * (c2p[..., None] * 0.96)
        )
        # Subtle warm gold shimmer ONLY inside narrow tight curl crests
        crest = np.exp(-((paint - 1.25) ** 2) * 165.0) * (0.45 + 0.55 * hue_wave)
        col = col + c_gld * (crest[..., None] * 0.65)
        col = col * vig[..., None]

        # Ordered Bayer dithering quantized strictly into Apollo palette!
        col_d = col + bayer[..., None] * 26.0
        # Vectorized nearest-Apollo lookup
        diff = col_d[..., None, :] - apollo_subset[None, None, :, :]
        dist2 = np.sum(diff * diff, axis=-1)
        idx = np.argmin(dist2, axis=-1)
        rgb = apollo_subset[idx].astype(np.uint8)

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "M1_arcane_vortex", frames


# ---------------------------------------------------------------------------
# M2: Abyssal Water Ripples (Serene 2D wave-equation PDE + refracted floor)
# ---------------------------------------------------------------------------
def render_m2() -> tuple[str, list[np.ndarray]]:
    # Smooth, graceful real 2D shallow-water PDE at 256x144
    sh, sw = 144, 256
    # 5 well-spaced serene raindrop ripples so rings clearly expand & interfere!
    drops = [
        (4,   0.16, 0.34, 4.8,  0.74),
        (34,  0.84, 0.64, 5.2,  0.78),
        (64,  0.50, 0.22, 4.6,  0.66),
        (94,  0.22, 0.78, 4.9,  0.70),
        (124, 0.78, 0.28, 5.0,  0.72),
    ]
    pool = simulate_wave_pool(sh, sw, N_FRAMES, drops, c2=0.19, damping=0.992, substeps=2, ambient_swell=0.035)

    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    r_center = np.hypot(xx * 0.58, yy * 0.85)
    vig = np.clip(1.06 - 0.36 * (r_center ** 1.35), 0.28, 1.0)

    water_ramp = [
        C["ink_0"], C["ink_1"], C["blue_0"], C["blue_1"],
        C["blue_2"], C["blue_3"], C["blue_4"], C["blue_5"],
    ]

    frames = []
    for i in range(N_FRAMES):
        hf = cv2.resize(pool[i], (W, H), interpolation=cv2.INTER_CUBIC)
        # Smooth gradients for clean optical refraction
        gx = cv2.Sobel(hf, cv2.CV_32F, 1, 0, ksize=5) * 0.44
        gy = cv2.Sobel(hf, cv2.CV_32F, 0, 1, ksize=5) * 0.44

        # Submerged dark temple diamond mosaic clearly refracted by passing waves!
        rx = uu * W + gx * 24.0
        ry = vv * H + gy * 24.0
        d1 = np.abs(((rx + ry) % 32.0) - 16.0)
        d2 = np.abs(((rx - ry) % 32.0) - 16.0)
        diamond_line = np.exp(-np.minimum(d1, d2) * 1.10)
        pip = np.exp(-((d1) ** 2 + (d2) ** 2) * 0.22) * 0.55

        norm_len = np.sqrt(gx * gx + gy * gy + 1.0)
        nx, ny, nz = -gx / norm_len, -gy / norm_len, 1.0 / norm_len

        # Serene moonlit specular smoothly graded across the water ramp (zero harsh cutout blobs!)
        spec_cool = np.clip(nx * (-0.42) + ny * (-0.58) + nz * 0.70, 0.0, 1.0) ** 24
        spec_rim = np.clip(nx * 0.48 + ny * 0.36 + nz * 0.80, 0.0, 1.0) ** 28

        # Soft caustic focusing along wave crests
        lap = cv2.Laplacian(hf, cv2.CV_32F, ksize=5)
        caustic = np.clip(-lap * 0.28, 0.0, 1.0) ** 1.35

        # Height slope gives tangible 3D liquid volume to every concentric ring
        slope_shade = np.clip((nx * (-0.52) + ny * (-0.60)) * 0.44, -0.16, 0.30)

        depth = 0.21 + 0.13 * (1.0 - vv) + slope_shade
        lum = (depth + diamond_line * 0.16 + pip * 0.10 + caustic * 0.24 + spec_cool * 0.62 + spec_rim * 0.32) * vig
        rgb = dither_ramp(np.clip(lum, 0.0, 1.0), water_ramp, bayer, strength=0.88)

        # Delicate pinpoint 1px moonlight sparkles ONLY on absolute sharpest specular peaks
        sparkle = (spec_cool * vig) > 0.76
        rgb = np.where(sparkle[..., None], np.asarray(C["white"], dtype=np.uint8), rgb)

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "M2_abyssal_water", frames


# ---------------------------------------------------------------------------
# M3: Iridescent Silk Aurora (Deep jewel-toned smooth flowing aurora curtains)
# ---------------------------------------------------------------------------
def render_m3() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(OUT_H, OUT_W)
    r = np.hypot(xx * 0.52, yy * 0.80)
    vig = np.clip(1.06 - 0.36 * (r ** 1.35), 0.28, 1.0)
    # Soft darkened center cradle behind the 3 mode cards so cards read crisply
    center_calm = 1.0 - 0.28 * np.exp(-((xx * 0.95) ** 2 + ((yy + 0.05) * 1.45) ** 2) * 1.6)
    grain = tile_bayer4(OUT_H, OUT_W)[..., None] * 2.2

    c_obs = np.array(C["ink_0"], dtype=np.float32)
    c_nav = np.array(C["blue_0"], dtype=np.float32)
    c_sap = np.array(C["blue_2"], dtype=np.float32)
    c_tel = np.array(C["blue_3"], dtype=np.float32)
    c_aq  = np.array(C["blue_4"], dtype=np.float32)
    c_prp = np.array(C["purp_2"], dtype=np.float32)
    c_mag = np.array(C["purp_3"], dtype=np.float32)
    c_gld = np.array(C["gold_3"], dtype=np.float32)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        # Flowing multi-layered diagonal silk curtains
        w1 = np.sin(xx * 1.35 + yy * 0.95 + th) * 0.55 + np.cos(xx * 0.85 - yy * 1.55 - th) * 0.45
        w2 = np.sin((xx + w1 * 0.42) * 1.85 - yy * 1.25 + th) * 0.5 + np.cos(yy * 2.15 + w1 * 1.1 - th) * 0.5

        # Three distinct undulating iridescent bands
        band_a = np.exp(-((yy * 1.15 - 0.35 * xx + 0.38 * np.sin(xx * 1.2 + th) + 0.22 * w2) ** 2) * 3.8)
        band_b = np.exp(-((yy * 1.15 + 0.32 * xx - 0.36 * np.cos(xx * 1.1 - th) - 0.20 * w1) ** 2) * 3.4)
        band_c = np.exp(-((yy * 1.50 + 0.50 * np.sin(xx * 0.95 - th * 1.0 + 1.2) + 0.16 * w1) ** 2) * 5.2)

        # Chromatic iridescence sweep along each curtain
        p1 = 0.5 + 0.5 * np.sin(xx * 1.45 + w2 * 1.6 + th)
        p2 = 0.5 + 0.5 * np.cos(xx * 1.25 - yy * 1.1 - th)

        col_a = c_tel * (1.0 - p1[..., None]) + c_prp * p1[..., None]
        col_b = c_sap * (1.0 - p2[..., None]) + c_mag * p2[..., None]
        col_c = c_aq * (1.0 - p1[..., None]) + c_gld * p1[..., None]

        # Rich deep midnight gradient base
        base = c_obs * (0.55 + 0.30 * vv[..., None]) + c_nav * (0.45 - 0.30 * vv[..., None])
        col = (
            base
            + col_a * (band_a[..., None] * 0.58)
            + col_b * (band_b[..., None] * 0.50)
            + col_c * (band_c[..., None] * 0.36)
        )

        # Delicate fine iridescent silk striations (gives crisp liquid fabric texture)
        striation = (0.5 + 0.5 * np.sin((xx * 4.5 + yy * 3.2 + w2 * 3.4) + th)) ** 10
        col += (c_aq * 0.55 + c_gld * 0.45) * (striation[..., None] * (0.08 + 0.26 * (band_a + band_b)[..., None]))

        col = col * (vig * center_calm)[..., None] + grain
        rgb = np.clip(col, 0, 255).astype(np.uint8)
        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "M3_iridescent_aurora", frames


# ---------------------------------------------------------------------------
# M4: Suminagashi Ink & Molten Gold (Refined varied-width gold filigree marbling)
# ---------------------------------------------------------------------------
def render_m4() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    r = np.hypot(xx * 0.60, yy * 0.85)
    vig = np.clip(1.06 - 0.34 * (r ** 1.35), 0.26, 1.0)

    # Richer dark Prussian-obsidian-amethyst ink ramp
    ink_ramp = [C["ink_0"], C["ink_1"], C["blue_0"], C["purp_0"], C["blue_1"], C["ink_3"], C["blue_2"]]
    gold_ramp = [C["gold_0"], C["gold_1"], C["gold_2"], C["gold_3"], C["gold_4"], C["gold_5"]]

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        # Multi-step curl-noise advection (Suminagashi liquid marbling)
        px, py = xx.copy(), yy.copy()
        for step_k, scale in [(1, 0.55), (2, 0.40), (3, 0.25)]:
            vx, vy = curl_velocity(px * 1.18, py * 1.18, th, seed=50 + step_k * 7)
            px = px + vx * scale
            py = py + vy * scale

        d = np.hypot(px * 0.85, py * 1.05) + 0.38 * np.sin(px * 1.65 - py * 1.35)
        # Rich swirling ink contours
        ink_band = 0.5 + 0.5 * np.sin(d * 5.8 + 0.8 * np.cos(px * 1.2 + py))
        ink_val = np.clip((0.18 + 0.66 * ink_band) * vig, 0.0, 1.0)
        rgb = dither_ramp(ink_val, ink_ramp, bayer, strength=0.88)

        # Delicate primary gold filigree veins (thinner & more organic than Iter 1!)
        # Modulate vein sharpness by local fluid stretch so some ribbons pinch razor-thin!
        stretch = 1.0 + 0.65 * np.sin(px * 2.1 + py * 1.7)
        vein1 = np.exp(-((np.sin(d * 4.4 + 0.5 * px)) ** 2) * (180.0 * stretch))
        # Fine secondary hairline gold leaf echo
        vein2 = np.exp(-((np.sin(d * 8.8 - 0.4 * py + 1.1)) ** 2) * 320.0) * 0.62
        # Soft warm amber glow cradling the primary vein
        halo = np.exp(-((np.sin(d * 4.4 + 0.5 * px)) ** 2) * 28.0) * 0.30

        shimmer = 0.55 + 0.45 * np.sin(xx * 2.5 - yy * 1.9 + th)
        gold_val = np.clip((vein1 + vein2 + halo) * (0.72 + 0.48 * shimmer) * vig, 0.0, 1.0)

        gold_rgb = dither_ramp(gold_val, gold_ramp, bayer, strength=0.82)
        use_gold = (gold_val + bayer * 0.14) > 0.22
        rgb = np.where(use_gold[..., None], gold_rgb, rgb)

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "M4_suminagashi_gold", frames


# ---------------------------------------------------------------------------
# M5: Abyssal Underwater Caustics (Pure sapphire-aqua Voronoi caustics + rays)
# ---------------------------------------------------------------------------
def render_m5() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    rng = np.random.RandomState(99)
    n_motes = 46
    mx0 = rng.uniform(0.03, 0.97, n_motes)
    my0 = rng.uniform(0.0, 1.0, n_motes)
    mspeed = rng.choice([1, 2], n_motes)
    mphase = rng.uniform(0, 2 * np.pi, n_motes)
    mgold = rng.uniform(0, 1, n_motes) > 0.72

    # Clean cohesive oceanic Apollo ramp (no muddy green jump!)
    ramp = [
        C["ink_0"], C["ink_1"], C["blue_0"], C["blue_1"],
        C["blue_2"], C["blue_3"], C["blue_4"], C["blue_5"],
    ]

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        t_norm = i / float(N_FRAMES)

        # Gentle underwater wave refraction warp
        dx = 0.09 * np.sin(yy * 2.6 + th) + 0.05 * np.cos(xx * 2.0 - th)
        dy = 0.07 * np.cos(xx * 2.4 + th)

        c1 = voronoi_caustics(xx + dx, yy + dy, th, n_pts=36, seed=101, orbit_r=0.20, speed=1)
        c2 = voronoi_caustics(xx * 1.48 - dy, yy * 1.48 + dx, -th, n_pts=34, seed=202, orbit_r=0.16, speed=1)
        # Sharpen intersections where both caustic layers cross (true optical hot-nodes!)
        caust = np.clip(c1 * 0.65 + c2 * 0.42 + (c1 * c2) * 0.85, 0.0, 1.0)

        # Diagonal sunlit underwater shafts from upper-left
        beam_x = xx * 0.82 + yy * 0.48
        rays = (
            (0.5 + 0.5 * np.sin(beam_x * 4.2 + np.sin(th) * 0.55)) ** 3 * 0.60
            + (0.5 + 0.5 * np.sin(beam_x * 7.6 - th)) ** 4 * 0.40
        )
        depth_fade = np.clip(1.06 - vv * 0.86, 0.14, 1.0)
        side_vig = np.clip(1.05 - 0.28 * (xx * xx), 0.34, 1.0)

        lum = (0.10 + 0.22 * depth_fade + 0.24 * rays * depth_fade + 0.50 * caust * (0.42 + 0.58 * depth_fade)) * side_vig
        rgb = dither_ramp(np.clip(lum, 0.0, 1.0), ramp, bayer, strength=0.88)

        # Warm golden chromatic glint ONLY on brightest double-caustic intersections
        hot_node = ((c1 * c2) * depth_fade * side_vig + bayer * 0.12) > 0.62
        rgb = np.where(hot_node[..., None], np.asarray(C["gold_5"], dtype=np.uint8), rgb)

        # Rising underwater bubbles / motes
        for m in range(n_motes):
            py = int(((my0[m] - t_norm * 0.26 * mspeed[m]) % 1.0) * H)
            px = int(((mx0[m] + 0.015 * np.sin(th + mphase[m])) % 1.0) * W)
            pulse = 0.5 + 0.5 * np.sin(th * 2 + mphase[m])
            if pulse > 0.35 and 1 <= py < H - 1 and 1 <= px < W - 1:
                rgb[py, px] = C["gold_4"] if mgold[m] else C["blue_5"]
                if pulse > 0.78:
                    rgb[py, px + 1] = C["gold_3"] if mgold[m] else C["blue_4"]

        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "M5_caustic_depths", frames


# ---------------------------------------------------------------------------
# M6: Prismatic Liquid Oil-Slick (Dramatic glossy liquid obsidian + thin-film physics)
# ---------------------------------------------------------------------------
def render_m6() -> tuple[str, list[np.ndarray]]:
    # Compute fluid heightfield cleanly at 512x288 then upscale smoothly to 1024x576!
    uu, vv, xx, yy = make_grid(H, W)
    r = np.hypot(xx * 0.55, yy * 0.82)
    vig = np.clip(1.06 - 0.35 * (r ** 1.35), 0.26, 1.0)
    grain = tile_bayer4(OUT_H, OUT_W)[..., None] * 2.2

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        # Double domain-warped viscous fluid surface (rich undulating liquid waves!)
        wx = periodic_fbm(xx * 1.35, yy * 1.35, th, seed=71, octaves=3)
        wy = periodic_fbm(xx * 1.35 + 4.3, yy * 1.35 - 1.9, th, seed=83, octaves=3)
        h_field = (
            periodic_fbm(xx * 1.75 + wx * 1.15, yy * 1.75 + wy * 1.15, th, seed=97, octaves=4)
            + 0.25 * np.sin((xx * 2.4 - yy * 1.9) + wx * 2.2 + th)
        )

        # Proper physical derivative scale for glossy dark black-opal liquid!
        gx = cv2.Sobel(h_field, cv2.CV_32F, 1, 0, ksize=5) * 3.8
        gy = cv2.Sobel(h_field, cv2.CV_32F, 0, 1, ksize=5) * 3.8
        slope = np.hypot(gx, gy)
        inv_l = 1.0 / np.sqrt(slope * slope + 1.0)
        nx, ny, nz = -gx * inv_l, -gy * inv_l, inv_l

        # Grazing Fresnel reflection + restrained thin-film jewel interference (NO neon-lime glare!)
        fresnel = np.clip(1.0 - nz, 0.0, 1.0) ** 0.95
        thickness = 1.6 + 2.2 * h_field + 1.1 * (wx - wy)
        phase = thickness * (0.85 + 0.75 * nz) * 1.9 + slope * 0.95

        # Curated dark jewel-tone interference: deep sapphire, amethyst, teal, burnished gold
        irid_r = np.maximum(0.0, 0.48 + 0.52 * np.cos(phase + 0.45)) ** 1.45
        irid_g = np.maximum(0.0, 0.38 + 0.46 * np.cos(phase + 2.55)) ** 1.65
        irid_b = np.maximum(0.0, 0.52 + 0.48 * np.cos(phase + 4.20)) ** 1.35

        # Glossy dual directional rim highlights on the liquid crests
        spec1 = np.clip(nx * (-0.52) + ny * (-0.58) + nz * 0.62, 0.0, 1.0) ** 13
        spec2 = np.clip(nx * 0.55 + ny * 0.35 + nz * 0.75, 0.0, 1.0) ** 16

        # Deep velvet obsidian liquid trough base
        base_r = 9.0 + 13.0 * np.clip(h_field + 0.55, 0, 1)
        base_g = 11.0 + 16.0 * np.clip(h_field + 0.55, 0, 1)
        base_b = 22.0 + 28.0 * np.clip(h_field + 0.55, 0, 1)

        # Restrained sheen concentrated along rolling liquid edges + calm center cradle behind UI
        center_calm = 1.0 - 0.24 * np.exp(-((xx * 0.95) ** 2 + ((yy + 0.04) * 1.4) ** 2) * 1.5)
        sheen = np.clip(fresnel * 0.90 + spec1 * 0.55, 0.0, 1.0)
        col_r = base_r + (irid_r * 96.0 + 14.0) * sheen + spec1 * 68.0 + spec2 * 56.0
        col_g = base_g + (irid_g * 78.0 + 14.0) * sheen + spec1 * 64.0 + spec2 * 40.0
        col_b = base_b + (irid_b * 124.0 + 24.0) * sheen + spec1 * 92.0 + spec2 * 24.0

        col = np.stack([col_r, col_g, col_b], axis=-1) * (vig * center_calm)[..., None]
        col_up = cv2.resize(col, (OUT_W, OUT_H), interpolation=cv2.INTER_CUBIC) + grain
        rgb = np.clip(col_up, 0, 255).astype(np.uint8)
        frames.append(composite_on_bg(rgb, OV_RGB, OV_A))
    return "M6_liquid_prism", frames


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
    funcs = [render_m1, render_m2, render_m3, render_m4, render_m5, render_m6]
    with ProcessPoolExecutor(max_workers=6) as ex:
        for res in ex.map(run_variant, funcs):
            print(res, flush=True)


if __name__ == "__main__":
    main()
