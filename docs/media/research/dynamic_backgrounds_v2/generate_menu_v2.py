#!/usr/bin/env python3
"""Round 2 (Calm Strict Pixel-Art Edition): 6 quiet, non-distracting, 100% Apollo pixel-art
Menu dynamic background variants (512x288 native -> 1024x576 integer 2x, 30fps, 6.0s seamless MP4).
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
OUT_DIR = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds_v2/menu")
OV_RGB, OV_A = load_overlay_native(BASE_V1 / "overlays/menu_ui_overlay.png")


# ---------------------------------------------------------------------------
# M1: Quiet Dithered Gradient (Slow breathing pixel-dithered dark jewel waves)
# ---------------------------------------------------------------------------
def render_m1() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    r = np.hypot(xx * 0.58, yy * 0.85)
    vig = np.clip(1.04 - 0.34 * (r ** 1.4), 0.35, 1.0)

    # Strictly dark ambient Apollo tones (luma 11..56) — zero loud bright spots!
    pal = np.array([
        C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"],
        C["purp_0"], C["ink_3"], C["blue_1"], C["purp_1"], C["red_0"],
    ], dtype=np.float32)

    c_obs = np.array(C["ink_0"], dtype=np.float32)
    c_ind = np.array(C["blue_0"], dtype=np.float32)
    c_sap = np.array(C["blue_1"], dtype=np.float32)
    c_prp = np.array(C["purp_1"], dtype=np.float32)
    c_slt = np.array(C["ink_3"], dtype=np.float32)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        # Slow silky gradient waves breathing across dark obsidian
        w1 = 0.5 + 0.5 * np.sin(xx * 1.05 + yy * 0.75 + th)
        w2 = 0.5 + 0.5 * np.cos(xx * 0.85 - yy * 1.15 - th)
        band = np.exp(-((yy * 1.1 + 0.35 * np.sin(xx * 0.95 + th) - 0.25 * xx) ** 2) * 2.1)
        band2 = np.exp(-((yy * 1.2 - 0.32 * np.cos(xx * 0.90 - th) + 0.22 * xx) ** 2) * 2.4)

        col = (
            c_obs * 0.58
            + c_ind * (0.28 + 0.22 * w1[..., None])
            + (c_sap * w1[..., None] + c_prp * (1.0 - w1[..., None])) * (band[..., None] * 0.44)
            + (c_slt * w2[..., None] + c_prp * (1.0 - w2[..., None])) * (band2[..., None] * 0.30)
        ) * vig[..., None]

        rgb = quantize_apollo_dither(col, pal, bayer, dither_amp=14.0)
        if i == 0:
            verify_apollo(rgb, "M1")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "M1_quiet_dither_gradient", frames


# ---------------------------------------------------------------------------
# M2: Still Water Over Submerged Tiles (Calm 2D wave PDE + subtle refraction)
# ---------------------------------------------------------------------------
def render_m2() -> tuple[str, list[np.ndarray]]:
    # Slow, ultra-gentle 2D wave equation — 3 sparse drops over 6 seconds!
    sh, sw = 144, 256
    drops = [
        (10,  0.18, 0.36, 6.2,  0.42),
        (70,  0.82, 0.62, 6.6,  0.44),
        (130, 0.50, 0.82, 6.0,  0.38),
    ]
    pool = simulate_wave_pool(sh, sw, N_FRAMES, drops, c2=0.14, damping=0.993, substeps=2, ambient_swell=0.022)

    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    r = np.hypot(xx * 0.58, yy * 0.85)
    vig = np.clip(1.05 - 0.36 * (r ** 1.35), 0.32, 1.0)

    # Strictly dark nocturnal pond ramp (max blue_1 #253a5e, occasional ink_4 crest pixel)
    water_ramp = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["ink_3"], C["blue_1"]]

    frames = []
    for i in range(N_FRAMES):
        hf = cv2.resize(pool[i], (W, H), interpolation=cv2.INTER_NEAREST)
        hf_s = cv2.GaussianBlur(hf, (5, 5), 1.2)
        gx = cv2.Sobel(hf_s, cv2.CV_32F, 1, 0, ksize=5) * 0.35
        gy = cv2.Sobel(hf_s, cv2.CV_32F, 0, 1, ksize=5) * 0.35

        # Submerged dark diamond tile floor gently bent by passing ripples (honors Mines Leader's floor!)
        rx = np.floor(uu * W + gx * 14.0)
        ry = np.floor(vv * H + gy * 14.0)
        d1 = np.abs(((rx + ry) % 28.0) - 14.0)
        d2 = np.abs(((rx - ry) % 28.0) - 14.0)
        tile_line = ((d1 < 1.0) | (d2 < 1.0)).astype(np.float32)

        inv_l = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
        nx, ny, nz = -gx * inv_l, -gy * inv_l, inv_l

        # Subtle nocturnal shading along ripple slopes (calm, low contrast!)
        slope_light = np.clip((nx * (-0.5) + ny * (-0.6)) * 0.55, -0.18, 0.36)
        spec_soft = np.clip(nx * (-0.42) + ny * (-0.58) + nz * 0.70, 0.0, 1.0) ** 26

        lum = (0.24 + 0.12 * (1.0 - vv) + slope_light + tile_line * 0.16 + spec_soft * 0.40) * vig
        rgb = dither_ramp(np.clip(lum, 0.0, 1.0), water_ramp, bayer, strength=0.88)

        # Tiny muted slate-teal glint pixel ONLY on gentlest ripple peak
        glint = (spec_soft * vig) > 0.74
        rgb = np.where(glint[..., None], np.asarray(C["ink_4"], dtype=np.uint8), rgb)

        if i == 0:
            verify_apollo(rgb, "M2")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "M2_still_water_tiles", frames


# ---------------------------------------------------------------------------
# M3: Slow Dark Ink Swirl (Chunky 256x144 Balatro-style low-contrast shadow swirl)
# ---------------------------------------------------------------------------
def render_m3() -> tuple[str, list[np.ndarray]]:
    gh, gw = 144, 256
    uu, vv, xx, yy = make_grid(gh, gw)
    bayer = tile_bayer4(gh, gw)
    r = np.hypot(xx, yy)
    ang = np.arctan2(yy, xx)
    vig = np.clip(1.05 - 0.32 * (r ** 1.35), 0.30, 1.0)

    # Strictly muted dark shadow Apollo subset (ZERO bright stripes!)
    pal = np.array([
        C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"],
        C["purp_0"], C["red_0"], C["ink_3"], C["blue_1"], C["purp_1"],
    ], dtype=np.float32)

    c_obs = np.array(C["ink_0"], dtype=np.float32)
    c_blu0 = np.array(C["blue_0"], dtype=np.float32)
    c_blu1 = np.array(C["blue_1"], dtype=np.float32)
    c_prp0 = np.array(C["purp_0"], dtype=np.float32)
    c_prp1 = np.array(C["purp_1"], dtype=np.float32)
    c_red0 = np.array(C["red_0"], dtype=np.float32)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        twist = ang + 1.30 * np.exp(-r * 0.65) - 0.45 * r
        uvx = r * np.cos(twist) * 1.25
        uvy = r * np.sin(twist) * 1.25
        uv2 = uvx + uvy
        for k in range(1, 4):
            s = 1 if k % 2 == 1 else -1
            uv2 = uv2 + np.sin(np.maximum(uvx, uvy)) + uvx
            uvx = uvx + 0.42 * np.cos(2.6 * uvy + s * th + 0.25 * np.sin(uv2))
            uvy = uvy + 0.42 * np.sin(2.6 * uvx - s * th - 0.25 * np.cos(uv2))
            uvx = uvx - 0.65 * np.cos(uvx + uvy) - 0.65 * np.sin(uvx * 0.71 - uvy)

        paint = np.clip(np.hypot(uvx, uvy) * 0.16, 0.0, 2.0)
        c1p = np.clip(1.0 - np.abs(paint - 0.90) * 1.45, 0.0, 1.0)
        c2p = np.clip(1.0 - np.abs(paint - 1.50) * 1.50, 0.0, 1.0)
        c3p = np.clip(1.0 - c1p - c2p, 0.0, 1.0)

        hue = 0.5 + 0.5 * np.sin(paint * 1.8 + ang + th)
        band1 = c_blu1 * (1.0 - hue[..., None]) + c_prp1 * hue[..., None]
        band2 = c_prp0 * (1.0 - hue[..., None]) + c_red0 * hue[..., None]

        col = (
            c_obs * (0.42 + 0.58 * c3p[..., None])
            + c_blu0 * 0.36
            + band1 * (c1p[..., None] * 0.88)
            + band2 * (c2p[..., None] * 0.85)
        ) * vig[..., None]

        rgb = quantize_apollo_dither(col, pal, bayer, dither_amp=16.0)
        if i == 0:
            verify_apollo(rgb, "M3")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "M3_slow_balatro_ink", frames


# ---------------------------------------------------------------------------
# M4: Living Diamond Weave (Native Mines Leader crosshatch with quiet shimmer wave)
# ---------------------------------------------------------------------------
def render_m4() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    px = np.arange(W, dtype=np.int32)[None, :]
    py = np.arange(H, dtype=np.int32)[:, None]

    # Exact 24x24 pixel diamond crosshatch + tiny corner pixel pips (direct heritage of Menu_Backgrounds!)
    d1 = (px + py) % 24
    d2 = (px - py) % 24
    is_line = (d1 == 0) | (d2 == 0)
    is_node = (d1 == 0) & (d2 == 0)
    is_inner_pip = ((d1 == 12) & (d2 == 12))

    # Subtle obsidian depth base ramp + quiet jewel thread ramp
    base_ramp = [C["ink_0"], C["ink_1"], C["ink_2"]]
    line_ramps = [
        [C["ink_2"], C["blue_0"], C["blue_1"], C["ink_4"]],
        [C["ink_2"], C["purp_0"], C["purp_1"], C["wood_0"]],
        [C["ink_2"], C["green_0"], C["ink_3"], C["ink_4"]],
    ]

    r = np.hypot(xx * 0.58, yy * 0.85)
    vig = np.clip(1.06 - 0.34 * (r ** 1.35), 0.35, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES

        # Slow calm wave gliding diagonally through the diamond tapestry
        wave = 0.5 + 0.5 * np.sin(xx * 1.7 + yy * 1.1 - th + 0.5 * np.sin(yy * 2.2 + th))
        wave2 = 0.5 + 0.5 * np.cos(xx * 1.1 - yy * 1.6 + th)
        # Very subtle breathing obsidian base
        base_val = np.clip((0.18 + 0.42 * wave * 0.65) * vig, 0.0, 1.0)
        rgb = dither_ramp(base_val, base_ramp, bayer, strength=0.85)

        # Iridescent dark-jewel hue shift ONLY along the crisp 1px diamond threads!
        hue_sel = (wave2 + 0.35 * np.sin(xx * 0.8 + th)) % 1.0
        t_val = np.clip((0.25 + 0.65 * (wave ** 1.6)) * vig, 0.0, 1.0)
        t_blu = dither_ramp(t_val, line_ramps[0], bayer, strength=0.75)
        t_prp = dither_ramp(t_val, line_ramps[1], bayer, strength=0.75)
        t_grn = dither_ramp(t_val, line_ramps[2], bayer, strength=0.75)

        thread_rgb = np.where((hue_sel < 0.40)[..., None], t_blu,
                              np.where((hue_sel < 0.78)[..., None], t_prp, t_grn))

        rgb = np.where(is_line[..., None], thread_rgb, rgb)
        # Subtle warm-muted bronze pip at diamond centers when wave passes over
        pip_lit = is_inner_pip & ((wave * vig) > 0.58)
        rgb = np.where(pip_lit[..., None], np.asarray(C["wood_0"], dtype=np.uint8), rgb)
        node_lit = is_node & ((wave * vig) > 0.68)
        rgb = np.where(node_lit[..., None], np.asarray(C["ink_4"], dtype=np.uint8), rgb)

        if i == 0:
            verify_apollo(rgb, "M4")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "M4_living_diamond_weave", frames


# ---------------------------------------------------------------------------
# M5: Dark Caustic Pool (Whisper-quiet underwater Voronoi caustics, strict pixel)
# ---------------------------------------------------------------------------
def render_m5() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)

    rng = np.random.RandomState(77)
    n_motes = 28
    mx0 = rng.uniform(0.04, 0.96, n_motes)
    my0 = rng.uniform(0.0, 1.0, n_motes)
    mphase = rng.uniform(0, 2 * np.pi, n_motes)

    # Deep abyssal dark ramp ONLY (no bright cyan glare!)
    ramp = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["ink_3"], C["blue_1"]]
    side_vig = np.clip(1.04 - 0.28 * (xx * xx), 0.36, 1.0)
    depth_fade = np.clip(1.04 - vv * 0.72, 0.28, 1.0)

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        t_norm = i / float(N_FRAMES)

        dx = 0.06 * np.sin(yy * 2.2 + th)
        dy = 0.05 * np.cos(xx * 2.0 - th)
        c1 = voronoi_caustics(xx * 1.15 + dx, yy * 1.15 + dy, th, n_pts=30, seed=101, orbit_r=0.14, speed=1)
        c2 = voronoi_caustics(xx * 1.55 - dy, yy * 1.55 + dx, -th, n_pts=26, seed=202, orbit_r=0.11, speed=1)
        caust = np.clip(c1 * 0.58 + c2 * 0.36, 0.0, 1.0)

        lum = (0.14 + 0.18 * depth_fade + 0.52 * caust * (0.45 + 0.55 * depth_fade)) * side_vig
        rgb = dither_ramp(np.clip(lum, 0.0, 1.0), ramp, bayer, strength=0.88)

        # Subtle quiet 1px dark-slate rising bubbles
        for m in range(n_motes):
            py = int(((my0[m] - t_norm * 0.18) % 1.0) * H)
            px = int(((mx0[m] + 0.010 * np.sin(th + mphase[m])) % 1.0) * W)
            if np.sin(th + mphase[m]) > 0.2 and 0 <= py < H and 0 <= px < W:
                rgb[py, px] = C["ink_4"]

        if i == 0:
            verify_apollo(rgb, "M5")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "M5_dark_caustic_pool", frames


# ---------------------------------------------------------------------------
# M6: Obsidian Ink Waves (Subtle curl-advected dark lacquer + muted bronze threads)
# ---------------------------------------------------------------------------
def render_m6() -> tuple[str, list[np.ndarray]]:
    uu, vv, xx, yy = make_grid(H, W)
    bayer = tile_bayer4(H, W)
    r = np.hypot(xx * 0.60, yy * 0.85)
    vig = np.clip(1.05 - 0.34 * (r ** 1.35), 0.30, 1.0)

    # Velvet dark lacquer + strictly muted antique bronze hairline threads (ZERO neon orange!)
    ink_ramp = [C["ink_0"], C["ink_1"], C["ink_2"], C["blue_0"], C["purp_0"], C["ink_3"]]
    vein_ramp = [C["ink_1"], C["gold_0"], C["wood_0"], C["gold_1"]]

    frames = []
    for i in range(N_FRAMES):
        th = 2.0 * np.pi * i / N_FRAMES
        px, py = xx.copy(), yy.copy()
        for step_k, sc in [(1, 0.44), (2, 0.30)]:
            vx, vy = curl_velocity(px * 1.10, py * 1.10, th, seed=50 + step_k * 7)
            px = px + vx * sc
            py = py + vy * sc

        d = np.hypot(px * 0.85, py * 1.05) + 0.32 * np.sin(px * 1.5 - py * 1.2)
        ink_band = 0.5 + 0.5 * np.sin(d * 5.2 + 0.6 * np.cos(px * 1.2 + py))
        rgb = dither_ramp(np.clip((0.18 + 0.66 * ink_band) * vig, 0.0, 1.0), ink_ramp, bayer, strength=0.88)

        # Ultra-delicate muted antique bronze hairline veins (quiet & regal!)
        vein = np.exp(-((np.sin(d * 4.0 + 0.45 * px)) ** 2) * 260.0) * vig
        shimmer = 0.55 + 0.45 * np.sin(xx * 2.0 - yy * 1.6 + th)
        v_val = np.clip(vein * (0.65 + 0.45 * shimmer), 0.0, 1.0)
        vein_rgb = dither_ramp(v_val, vein_ramp, bayer, strength=0.80)
        use_vein = (v_val + bayer * 0.14) > 0.32
        rgb = np.where(use_vein[..., None], vein_rgb, rgb)

        if i == 0:
            verify_apollo(rgb, "M6")
        frames.append(composite_pixel_art(rgb, OV_RGB, OV_A))
    return "M6_obsidian_ink_waves", frames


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
    funcs = [render_m1, render_m2, render_m3, render_m4, render_m5, render_m6]
    with ProcessPoolExecutor(max_workers=6) as ex:
        for res in ex.map(run_variant, funcs):
            print(res, flush=True)


if __name__ == "__main__":
    main()
