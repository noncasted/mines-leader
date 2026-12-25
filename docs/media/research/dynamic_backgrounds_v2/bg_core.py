#!/usr/bin/env python3
"""Shared physics, noise, strict Apollo pixel-art dithering, verification, and MP4 encoding
for Mines Leader dynamic background research (v2 - Calm Strict Pixel-Art Edition).
"""
from __future__ import annotations

import subprocess
from pathlib import Path
import cv2
import numpy as np

W, H = 512, 288
OUT_W, OUT_H = 1024, 576
FPS = 30
N_FRAMES = 180  # 6.0 s calm, slow, exact seamless loop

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

APOLLO_SET = set(C.values())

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


def dither_ramp(val: np.ndarray, ramp: list[tuple[int, int, int]], bayer: np.ndarray, strength: float = 0.88) -> np.ndarray:
    """Strictly map scalar field val in [0, 1] onto an ordered Apollo RGB ramp with Bayer 4x4 dithering."""
    ramp_arr = np.asarray(ramp, dtype=np.uint8)
    n = len(ramp) - 1
    scaled = np.clip(val, 0.0, 1.0) * n + bayer * strength
    idx = np.clip(np.floor(scaled + 0.5).astype(np.int32), 0, n)
    return ramp_arr[idx]


def quantize_apollo_dither(col_f: np.ndarray, palette_subset: np.ndarray, bayer: np.ndarray, dither_amp: float = 16.0) -> np.ndarray:
    """Quantize continuous RGB float32 image strictly to an Apollo subset using Bayer 4x4 dithering."""
    col_d = col_f + bayer[..., None] * dither_amp
    diff = col_d[..., None, :] - palette_subset[None, None, :, :]
    idx = np.argmin(np.sum(diff * diff, axis=-1), axis=-1)
    return palette_subset[idx].astype(np.uint8)


def verify_apollo(rgb: np.ndarray, label: str) -> None:
    """Assert every pixel in a raw background frame belongs strictly to the Apollo 46-color palette."""
    uniq = np.unique(rgb.reshape(-1, 3), axis=0)
    bad = [tuple(int(x) for x in c) for c in uniq if tuple(int(x) for x in c) not in APOLLO_SET]
    if bad:
        raise AssertionError(f"{label}: found non-Apollo colors: {bad[:5]}")


def make_grid(h: int, w: int):
    u = (np.arange(w, dtype=np.float32) + 0.5) / w
    v = (np.arange(h, dtype=np.float32) + 0.5) / h
    uu, vv = np.meshgrid(u, v)
    aspect = w / float(h)
    xx = (uu * 2.0 - 1.0) * aspect
    yy = vv * 2.0 - 1.0
    return uu, vv, xx, yy


def periodic_fbm(x: np.ndarray, y: np.ndarray, theta: float, seed: int = 0, octaves: int = 3) -> np.ndarray:
    """Smooth multi-octave wave-interference noise strictly 2pi-periodic in theta."""
    rng = np.random.RandomState(seed)
    acc = np.zeros_like(x, dtype=np.float32)
    amp = 0.5
    norm = 0.0
    freq = 1.0
    for o in range(octaves):
        for k in range(3):
            ang = rng.uniform(0, 2 * np.pi)
            kx = np.cos(ang) * freq
            ky = np.sin(ang) * freq
            ph = rng.uniform(0, 2 * np.pi)
            tw = int(rng.choice([-1, 1]))
            r_mod = 0.28 / (o + 1)
            acc += amp * np.sin(kx * x + ky * y + tw * theta + ph + r_mod * np.cos(theta * (1 if k % 2 == 0 else -1) + ph))
            norm += amp
        freq *= 1.80
        amp *= 0.55
    return acc / max(norm, 1e-6)


def curl_velocity(x: np.ndarray, y: np.ndarray, theta: float, seed: int = 10, eps: float = 0.03):
    psi_yp = periodic_fbm(x, y + eps, theta, seed=seed, octaves=3)
    psi_ym = periodic_fbm(x, y - eps, theta, seed=seed, octaves=3)
    psi_xp = periodic_fbm(x + eps, y, theta, seed=seed, octaves=3)
    psi_xm = periodic_fbm(x - eps, y, theta, seed=seed, octaves=3)
    return (psi_yp - psi_ym) / (2.0 * eps), -(psi_xp - psi_xm) / (2.0 * eps)


def simulate_wave_pool(
    h: int,
    w: int,
    n_frames: int,
    drops: list[tuple[int, float, float, float, float]],
    c2: float = 0.16,
    damping: float = 0.992,
    substeps: int = 2,
    obstacles: np.ndarray | None = None,
    ambient_swell: float = 0.0,
) -> np.ndarray:
    """Real 2D shallow-water wave PDE simulation with seamless periodic crossfade."""
    u_prev = np.zeros((h, w), dtype=np.float32)
    u_curr = np.zeros((h, w), dtype=np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

    drop_by_frame: dict[int, list[np.ndarray]] = {}
    for f_idx, ux, uy, rad, amp in drops:
        cx, cy = ux * w, uy * h
        g = amp * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2.0 * rad * rad)).astype(np.float32)
        drop_by_frame.setdefault(f_idx % n_frames, []).append(g)

    total_frames = n_frames * 3
    rec = np.zeros((n_frames * 2, h, w), dtype=np.float32)
    obs_mask = (1.0 - obstacles.astype(np.float32)) if obstacles is not None else None

    for step in range(total_frames):
        f_mod = step % n_frames
        if f_mod in drop_by_frame:
            for g in drop_by_frame[f_mod]:
                u_curr += g
        for _ in range(substeps):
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
                u_next *= (0.35 + 0.65 * obs_mask)
            u_prev, u_curr = u_curr, u_next
        if step >= n_frames:
            rec[step - n_frames] = u_curr

    out = np.zeros((n_frames, h, w), dtype=np.float32)
    for i in range(n_frames):
        alpha = i / float(n_frames)
        s = alpha * alpha * (3.0 - 2.0 * alpha)
        out[i] = rec[i] * (1.0 - s) + rec[i + n_frames] * s

    if ambient_swell > 0:
        for i in range(n_frames):
            th = 2.0 * np.pi * i / n_frames
            out[i] += (
                np.sin(xx * 0.040 + yy * 0.022 + th) * 0.6
                + np.sin(xx * -0.028 + yy * 0.048 - th) * 0.4
            ) * ambient_swell
    return out


def voronoi_caustics(
    xx: np.ndarray,
    yy: np.ndarray,
    theta: float,
    n_pts: int = 34,
    seed: int = 7,
    orbit_r: float = 0.16,
    speed: int = 1,
) -> np.ndarray:
    rng = np.random.RandomState(seed)
    h, w = xx.shape
    ax = rng.uniform(-1.95, 1.95, n_pts).astype(np.float32)
    ay = rng.uniform(-1.18, 1.18, n_pts).astype(np.float32)
    ph = rng.uniform(0, 2 * np.pi, n_pts).astype(np.float32)
    rad = rng.uniform(orbit_r * 0.6, orbit_r * 1.25, n_pts).astype(np.float32)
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

    return np.exp(-(d2 - d1) * 12.0)


def load_overlay_native(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Load 512x288 RGBA overlay at exact native pixel grid (no smoothing!)."""
    bgra = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    rgba = cv2.cvtColor(bgra, cv2.COLOR_BGRA2RGBA)
    return rgba[..., :3].astype(np.float32), (rgba[..., 3:4].astype(np.float32) / 255.0)


def composite_pixel_art(bg_rgb: np.ndarray, ov_rgb_512: np.ndarray, ov_a_512: np.ndarray) -> np.ndarray:
    """Composite crisp 512x288 UI overlay onto pixel-art bg_rgb (256x144 or 512x288),
    then integer 2x nearest-neighbor upscale to 1024x576 so EVERY pixel is razor-sharp!
    """
    if bg_rgb.shape[0] != H or bg_rgb.shape[1] != W:
        bg_512 = cv2.resize(bg_rgb, (W, H), interpolation=cv2.INTER_NEAREST)
    else:
        bg_512 = bg_rgb
    comp_512 = np.clip(bg_512.astype(np.float32) * (1.0 - ov_a_512) + ov_rgb_512 * ov_a_512, 0, 255).astype(np.uint8)
    return cv2.resize(comp_512, (OUT_W, OUT_H), interpolation=cv2.INTER_NEAREST)


def encode_mp4(frames_rgb: list[np.ndarray], out_mp4: Path, fps: int = FPS) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{OUT_W}x{OUT_H}", "-r", str(fps), "-i", "-",
        "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "14",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for fr in frames_rgb:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed for {out_mp4}")


def save_review_strip(frames_rgb: list[np.ndarray], out_png: Path, indices=(0, 60, 120)) -> None:
    panels = [cv2.resize(frames_rgb[i], (512, 288), interpolation=cv2.INTER_NEAREST) for i in indices]
    cv2.imwrite(str(out_png), cv2.cvtColor(np.concatenate(panels, axis=1), cv2.COLOR_RGB2BGR))
