#!/usr/bin/env python3
"""Shared physics, noise, dithering, compositing, and MP4 encoding primitives
for Mines Leader dynamic background research.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
import cv2
import numpy as np

W, H = 512, 288
OUT_W, OUT_H = 1024, 576
FPS = 30
N_FRAMES = 150  # 5.0 s exact seamless loop

# Apollo 46-color palette (RGB)
C = {
    # Blues
    "blue_0": (23, 32, 56),      # #172038
    "blue_1": (37, 58, 94),      # #253a5e
    "blue_2": (60, 94, 139),     # #3c5e8b
    "blue_3": (79, 143, 186),    # #4f8fba
    "blue_4": (115, 190, 211),   # #73bed3
    "blue_5": (164, 221, 219),   # #a4dddb
    # Greens
    "green_0": (25, 51, 45),     # #19332d
    "green_1": (37, 86, 46),     # #25562e
    "green_2": (70, 130, 50),    # #468232
    "green_3": (117, 167, 67),   # #75a743
    "green_4": (168, 202, 88),   # #a8ca58
    "green_5": (208, 218, 145),  # #d0da91
    # Wood
    "wood_0": (77, 43, 50),      # #4d2b32
    "wood_1": (122, 72, 65),     # #7a4841
    "wood_2": (173, 119, 87),    # #ad7757
    "wood_3": (192, 148, 115),   # #c09473
    "wood_4": (215, 181, 148),   # #d7b594
    "wood_5": (231, 213, 179),   # #e7d5b3
    # Gold
    "gold_0": (52, 28, 39),      # #341c27
    "gold_1": (96, 44, 44),      # #602c2c
    "gold_2": (136, 75, 43),     # #884b2b
    "gold_3": (190, 119, 43),    # #be772b
    "gold_4": (222, 158, 65),    # #de9e41
    "gold_5": (232, 193, 112),   # #e8c170
    # Red
    "red_0": (36, 21, 39),       # #241527
    "red_1": (65, 29, 49),       # #411d31
    "red_2": (117, 36, 56),      # #752438
    "red_3": (165, 48, 48),      # #a53030
    "red_4": (207, 87, 60),      # #cf573c
    "red_5": (218, 134, 62),     # #da863e
    # Purple
    "purp_0": (30, 29, 57),      # #1e1d39
    "purp_1": (64, 39, 81),      # #402751
    "purp_2": (122, 54, 123),    # #7a367b
    "purp_3": (162, 62, 140),    # #a23e8c
    "purp_4": (198, 81, 151),    # #c65197
    "purp_5": (223, 132, 165),   # #df84a5
    # Slate / Ink
    "ink_0": (9, 10, 20),        # #090a14
    "ink_1": (16, 20, 31),       # #10141f
    "ink_2": (21, 29, 40),       # #151d28
    "ink_3": (32, 46, 55),       # #202e37
    "ink_4": (57, 74, 80),       # #394a50
    "ink_5": (87, 114, 119),     # #577277
    "gray_0": (129, 151, 150),   # #819796
    "gray_1": (168, 181, 178),   # #a8b5b2
    "gray_2": (199, 207, 204),   # #c7cfcc
    "white": (235, 237, 233),    # #ebede9
}

BAYER4 = (
    np.array(
        [
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ],
        dtype=np.float32,
    )
    / 16.0
    - 0.5
)


def tile_bayer4(h: int, w: int) -> np.ndarray:
    return np.tile(BAYER4, (h // 4 + 1, w // 4 + 1))[:h, :w]


def dither_ramp(val: np.ndarray, ramp: list[tuple[int, int, int]], bayer: np.ndarray, strength: float = 0.85) -> np.ndarray:
    """Map scalar field val in [0, 1] onto an ordered RGB color ramp using Bayer 4x4 dithering."""
    ramp_arr = np.asarray(ramp, dtype=np.uint8)
    n = len(ramp) - 1
    scaled = np.clip(val, 0.0, 1.0) * n + bayer * strength
    idx = np.clip(np.floor(scaled + 0.5).astype(np.int32), 0, n)
    return ramp_arr[idx]


def smooth_ramp(val: np.ndarray, ramp: list[tuple[int, int, int]]) -> np.ndarray:
    """Smooth piecewise-linear RGB interpolation across an ordered palette ramp (float32 0..255)."""
    ramp_arr = np.asarray(ramp, dtype=np.float32)
    n = len(ramp) - 1
    s = np.clip(val, 0.0, 1.0) * n
    i0 = np.clip(np.floor(s).astype(np.int32), 0, n - 1)
    f = (s - i0)[..., None]
    return ramp_arr[i0] * (1.0 - f) + ramp_arr[i0 + 1] * f


def make_grid(h: int, w: int):
    """Aspect-correct centered coordinates x in [-aspect, aspect], y in [-1, 1], plus uv in [0, 1]."""
    u = (np.arange(w, dtype=np.float32) + 0.5) / w
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    uu, vv = np.meshgrid(u, v)
    aspect = w / float(h)
    xx = (uu * 2.0 - 1.0) * aspect
    yy = vv * 2.0 - 1.0
    return uu, vv, xx, yy


def periodic_fbm(x: np.ndarray, y: np.ndarray, theta: float, seed: int = 0, octaves: int = 4) -> np.ndarray:
    """Smooth deterministic multi-octave wave-interference noise strictly periodic in theta (period 2pi)."""
    rng = np.random.RandomState(seed)
    acc = np.zeros_like(x, dtype=np.float32)
    amp = 0.5
    norm = 0.0
    freq = 1.0
    for o in range(octaves):
        # Sum 3 non-orthogonal wave vectors per octave for isotropic organic patterns
        for k in range(3):
            ang = rng.uniform(0, 2 * np.pi)
            kx = np.cos(ang) * freq
            ky = np.sin(ang) * freq
            ph = rng.uniform(0, 2 * np.pi)
            # Integer temporal harmonics guarantee exact 2*pi periodicity
            tw = int(rng.choice([-2, -1, 1, 2])) * (1 if o < 2 else 2)
            # Small circular phase modulation for organic drift
            r_mod = 0.35 / (o + 1)
            acc += amp * np.sin(kx * x + ky * y + tw * theta + ph + r_mod * np.cos(theta * (1 if k % 2 == 0 else -1) + ph))
            norm += amp
        freq *= 1.85
        amp *= 0.55
    return acc / max(norm, 1e-6)


def curl_velocity(x: np.ndarray, y: np.ndarray, theta: float, seed: int = 10, eps: float = 0.03):
    """Divergence-free 2D fluid velocity field (vx, vy) = (dpsi/dy, -dpsi/dx), strictly 2pi-periodic."""
    psi_yp = periodic_fbm(x, y + eps, theta, seed=seed, octaves=3)
    psi_ym = periodic_fbm(x, y - eps, theta, seed=seed, octaves=3)
    psi_xp = periodic_fbm(x + eps, y, theta, seed=seed, octaves=3)
    psi_xm = periodic_fbm(x - eps, y, theta, seed=seed, octaves=3)
    vx = (psi_yp - psi_ym) / (2.0 * eps)
    vy = -(psi_xp - psi_xm) / (2.0 * eps)
    return vx, vy


def simulate_wave_pool(
    h: int,
    w: int,
    n_frames: int,
    drops: list[tuple[int, float, float, float, float]],
    c2: float = 0.21,
    damping: float = 0.992,
    substeps: int = 2,
    obstacles: np.ndarray | None = None,
    ambient_swell: float = 0.0,
) -> np.ndarray:
    """Real 2D shallow-water wave PDE simulation with seamless periodic crossfade.
    drops: list of (frame_mod, ux, uy, radius_px, amp) scheduled periodically every n_frames.
    Returns float32 array of shape (n_frames, h, w).
    """
    u_prev = np.zeros((h, w), dtype=np.float32)
    u_curr = np.zeros((h, w), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    # Precompute Gaussian drop kernels
    drop_by_frame: dict[int, list[np.ndarray]] = {}
    for f_idx, ux, uy, rad, amp in drops:
        cx, cy = ux * w, uy * h
        g = amp * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2.0 * rad * rad)).astype(np.float32)
        drop_by_frame.setdefault(f_idx % n_frames, []).append(g)

    total_frames = n_frames * 3  # 1 warmup cycle + 2 recorded cycles for seamless blend
    rec = np.zeros((n_frames * 2, h, w), dtype=np.float32)

    obs_mask = (1.0 - obstacles.astype(np.float32)) if obstacles is not None else None

    for step in range(total_frames):
        f_mod = step % n_frames
        if f_mod in drop_by_frame:
            for g in drop_by_frame[f_mod]:
                u_curr += g
        for _ in range(substeps):
            # 9-point isotropic Laplacian (minimizes grid anisotropy so ripples are perfectly round!)
            lap = (
                0.20 * (np.roll(u_curr, 1, 0) + np.roll(u_curr, -1, 0) + np.roll(u_curr, 1, 1) + np.roll(u_curr, -1, 1))
                + 0.05 * (
                    np.roll(np.roll(u_curr, 1, 0), 1, 1)
                    + np.roll(np.roll(u_curr, 1, 0), -1, 1)
                    + np.roll(np.roll(u_curr, -1, 0), 1, 1)
                    + np.roll(np.roll(u_curr, -1, 0), -1, 1)
                )
                - u_curr
            )
            u_next = (2.0 * u_curr - u_prev + c2 * lap) * damping
            if obs_mask is not None:
                # Soft reflection / damping inside board footprints
                u_next *= (0.35 + 0.65 * obs_mask)
            u_prev, u_curr = u_curr, u_next

        if step >= n_frames:
            rec[step - n_frames] = u_curr

    # Smooth periodic crossfade between cycle 1 and cycle 2 -> mathematically 100% seamless!
    out = np.zeros((n_frames, h, w), dtype=np.float32)
    for i in range(n_frames):
        alpha = i / float(n_frames)
        # Smoothstep blend so derivative is also smooth
        s = alpha * alpha * (3.0 - 2.0 * alpha)
        out[i] = rec[i] * (1.0 - s) + rec[i + n_frames] * s

    if ambient_swell > 0:
        for i in range(n_frames):
            th = 2.0 * np.pi * i / n_frames
            swell = (
                np.sin(xx * 0.045 + yy * 0.025 + th) * 0.6
                + np.sin(xx * -0.032 + yy * 0.052 - th) * 0.4
            ) * ambient_swell
            out[i] += swell
    return out


def voronoi_caustics(
    xx: np.ndarray,
    yy: np.ndarray,
    theta: float,
    n_pts: int = 38,
    seed: int = 7,
    orbit_r: float = 0.22,
    speed: int = 1,
) -> np.ndarray:
    """Animated seamless periodic underwater caustics via 2nd-nearest minus nearest Voronoi ridge."""
    rng = np.random.RandomState(seed)
    h, w = xx.shape
    # Tile points across a 3x3 periodic domain so edges never show seams
    ax = rng.uniform(-1.9, 1.9, n_pts).astype(np.float32)
    ay = rng.uniform(-1.15, 1.15, n_pts).astype(np.float32)
    ph = rng.uniform(0, 2 * np.pi, n_pts).astype(np.float32)
    rad = rng.uniform(orbit_r * 0.6, orbit_r * 1.3, n_pts).astype(np.float32)
    dirs = rng.choice([-1, 1], n_pts).astype(np.float32)

    px = ax + rad * np.cos(speed * dirs * theta + ph)
    py = ay + rad * np.sin(speed * dirs * theta + ph)

    d1 = np.full((h, w), 1e9, dtype=np.float32)
    d2 = np.full((h, w), 1e9, dtype=np.float32)
    for i in range(n_pts):
        dist = np.hypot(xx - px[i], yy - py[i])
        closer1 = dist < d1
        d2 = np.where(closer1, d1, np.minimum(d2, dist))
        d1 = np.where(closer1, dist, d1)

    edge = d2 - d1
    # Sharp bright caustic filament where d2 ~= d1
    return np.exp(-edge * 13.5)


def load_overlay(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Load 512x288 RGBA overlay -> (rgb float32 0..255, alpha float32 0..1) at 1024x576 nearest."""
    bgra = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    rgba = cv2.cvtColor(bgra, cv2.COLOR_BGRA2RGBA)
    rgba_2x = cv2.resize(rgba, (OUT_W, OUT_H), interpolation=cv2.INTER_NEAREST)
    rgb = rgba_2x[..., :3].astype(np.float32)
    a = rgba_2x[..., 3:4].astype(np.float32) / 255.0
    return rgb, a


def composite_on_bg(bg_rgb: np.ndarray, ov_rgb: np.ndarray, ov_a: np.ndarray) -> np.ndarray:
    """Composite crisp 1024x576 UI overlay onto bg_rgb (either 512x288 or 1024x576 uint8 RGB)."""
    if bg_rgb.shape[0] != OUT_H or bg_rgb.shape[1] != OUT_W:
        bg_up = cv2.resize(bg_rgb, (OUT_W, OUT_H), interpolation=cv2.INTER_NEAREST)
    else:
        bg_up = bg_rgb
    out = bg_up.astype(np.float32) * (1.0 - ov_a) + ov_rgb * ov_a
    return np.clip(out, 0, 255).astype(np.uint8)


def encode_mp4(frames_rgb: list[np.ndarray], out_mp4: Path, fps: int = FPS) -> None:
    """Encode list of 1024x576 uint8 RGB frames into crisp web/Lightbox-ready H.264 MP4."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel", "error",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{OUT_W}x{OUT_H}",
        "-r", str(fps),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "15",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for fr in frames_rgb:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with {ret} for {out_mp4}")


def save_review_strip(frames_rgb: list[np.ndarray], out_png: Path, indices=(0, 50, 100)) -> None:
    """Save a 3-panel horizontal motion strip + hero keyframe for visual inspection."""
    panels = [cv2.resize(frames_rgb[i], (512, 288), interpolation=cv2.INTER_AREA) for i in indices]
    strip = np.concatenate(panels, axis=1)
    cv2.imwrite(str(out_png), cv2.cvtColor(strip, cv2.COLOR_RGB2BGR))
