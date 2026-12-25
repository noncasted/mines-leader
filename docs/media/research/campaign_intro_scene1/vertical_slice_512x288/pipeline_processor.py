#!/usr/bin/env python3
"""
Reusable Mines Leader Cutscene Pixel-Art Pipeline Processor:
1. Chroma-key extraction with automatic magenta defringe/despill.
2. Clean pixel-grid snapping (medoid/center sampling, no blurry bilinear mush).
3. Perceptual mapping to the curated Mines Leader Master Palette.
4. Orphan-pixel de-speckling (eliminates isolated 1px AI noise speckles).
"""

import os
import struct
import zlib
import subprocess
import numpy as np

# Curated 40-color Mines Leader Master Palette (harmonized with Game_Cells, Game_Cards, Game_UI_Plate, Game_UI_Portraits)
MASTER_HEX = [
    # Deep night / navy / slate stone
    "#0B0E17", "#10131C", "#151C2D", "#1E2942", "#2B3A57", "#3D4E6B", "#5A6E8A", "#869BB5", "#BDCCE0", "#E3ECF5",
    # Warm dark oak / tavern wood / leather
    "#1C0E10", "#2E1616", "#45211D", "#5E2E23", "#784634", "#945C3E", "#B57B52", "#D4A373",
    # Wolf/bear fur & warm neutral stone/parchment
    "#2E2926", "#4A413A", "#695C50", "#8C7D6D", "#B3A28E", "#D6C5AC", "#EFE3CE",
    # Skin & rosy tavern warmth
    "#7A4834", "#A86948", "#CF8F64", "#E8B586", "#BF5F52",
    # Forest green (cells, moss, doublet)
    "#132624", "#1B4028", "#26572E", "#3A7538", "#617332", "#8CA042",
    # Burgundy / crimson (banners, mines, wine)
    "#3B141E", "#631F2C", "#942D32", "#C94836",
    # Gold / brass / amber accents
    "#8A5426", "#C48C3B", "#E6B95C", "#FFF0B8",
    # Arcane curse violet-teal accents
    "#3B1D63", "#7339BD", "#B37CF0", "#38C985",
]

def hex_to_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)

MASTER_PAL = np.stack([hex_to_rgb(h) for h in MASTER_HEX], axis=0)  # (N, 3)

def load_rgba_via_magick(path):
    """Load any JPG/PNG into an (H, W, 4) uint8 numpy array via ImageMagick."""
    info = subprocess.check_output(["magick", "identify", "-format", "%w %h", path]).decode().strip().split()
    w, h = int(info[0]), int(info[1])
    raw = subprocess.check_output(["magick", path, "rgba:-"])
    return np.frombuffer(raw, dtype=np.uint8).reshape((h, w, 4)).copy()

def save_png(path, arr):
    h, w, c = arr.shape
    assert c == 4
    raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(h))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

def chroma_key_magenta(rgba, tol_pink=72.0):
    """Remove solid magenta (#FF00FF) background cleanly + defringe edge spill."""
    out = rgba.copy()
    r = out[..., 0].astype(np.float32)
    g = out[..., 1].astype(np.float32)
    b = out[..., 2].astype(np.float32)

    # Magenta has high R, high B, low G (magenta-ness = min(R, B) - G)
    mag_score = np.minimum(r, b) - g
    dist_mag = np.sqrt((255.0 - r) ** 2 + g ** 2 + (255.0 - b) ** 2)

    bg_mask = (dist_mag < 125.0) | ((mag_score > tol_pink) & (g < 115.0))
    out[bg_mask, 3] = 0

    # Defringe 1-2px magenta halo on remaining opaque pixels
    spill = (~bg_mask) & (mag_score > 18.0) & (r > 100.0) & (b > 100.0)
    if np.any(spill):
        # Clamp R & B down toward G + warm neutral to kill pink fringe
        avg_rb = (r[spill] + b[spill]) * 0.5
        excess = np.maximum(0.0, avg_rb - g[spill] - 12.0)
        out[..., 0][spill] = np.clip(r[spill] - excess * 0.65, 0, 255).astype(np.uint8)
        out[..., 2][spill] = np.clip(b[spill] - excess * 0.85, 0, 255).astype(np.uint8)

    return out

def block_medoid_downsample(rgba, target_w, target_h):
    """
    Downsample to (target_h, target_w) WITHOUT blurry box averaging:
    Picks the sharp center/median pixel of each cell (respecting alpha threshold),
    keeping hard pixel-art edges crisp.
    """
    h, w, _ = rgba.shape
    ys = np.linspace(0, h - 1, target_h)
    xs = np.linspace(0, w - 1, target_w)
    # Use a 3x3 cross median sample around each grid center for noise-resistant crisp edges
    yi = np.clip(np.round(ys).astype(int), 1, h - 2)
    xi = np.clip(np.round(xs).astype(int), 1, w - 2)
    yy, xx = np.meshgrid(yi, xi, indexing="ij")

    samples = np.stack([
        rgba[yy, xx],
        rgba[yy - 1, xx],
        rgba[yy + 1, xx],
        rgba[yy, xx - 1],
        rgba[yy, xx + 1],
    ], axis=0)  # (5, th, tw, 4)

    # Hard alpha: opaque if >= 3 of 5 cross samples are opaque
    alpha_count = (samples[..., 3] > 128).sum(axis=0)
    out = np.zeros((target_h, target_w, 4), dtype=np.uint8)
    opaque = alpha_count >= 3
    if np.any(opaque):
        # Median per channel among the 5 samples eliminates single-pixel JPEG artifacts without blurring edges!
        med_rgb = np.median(samples[..., :3], axis=0).astype(np.uint8)
        out[opaque, :3] = med_rgb[opaque]
        out[opaque, 3] = 255
    return out

def map_to_palette(rgba, pal=MASTER_PAL):
    """Perceptual redmean color distance mapping to the curated master palette."""
    h, w, _ = rgba.shape
    out = rgba.copy()
    mask = out[..., 3] > 128
    if not np.any(mask):
        return out
    pixels = out[mask, :3].astype(np.float32)  # (M, 3)
    # Chunked distance for speed & low RAM
    idxs = np.empty(len(pixels), dtype=np.int32)
    chunk = 8192
    for i in range(0, len(pixels), chunk):
        p = pixels[i:i + chunk, None, :]  # (C, 1, 3)
        q = pal[None, :, :]               # (1, N, 3)
        rmean = (p[..., 0] + q[..., 0]) * 0.5
        dr = p[..., 0] - q[..., 0]
        dg = p[..., 1] - q[..., 1]
        db = p[..., 2] - q[..., 2]
        dist = (2.0 + rmean / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rmean) / 256.0) * db * db
        idxs[i:i + chunk] = np.argmin(dist, axis=1)
    out[mask, :3] = pal[idxs].astype(np.uint8)
    out[~mask] = 0
    return out

def despeckle_orphans(rgba, passes=2):
    """
    Removes isolated 1-pixel AI noise dots (pixels different from all 4 cardinal neighbors)
    by replacing them with the majority neighbor color. Keeps intentional 1px highlights on eyes/edges safe!
    """
    out = rgba.copy()
    h, w, _ = out.shape
    for _ in range(passes):
        # Encode RGBA as uint32 for fast equality checks
        packed = (
            out[..., 0].astype(np.uint32)
            | (out[..., 1].astype(np.uint32) << 8)
            | (out[..., 2].astype(np.uint32) << 16)
            | (out[..., 3].astype(np.uint32) << 24)
        )
        c = packed[1:-1, 1:-1]
        up = packed[:-2, 1:-1]
        dn = packed[2:, 1:-1]
        lf = packed[1:-1, :-2]
        rt = packed[1:-1, 2:]

        # Orphan = matches ZERO of its 4 cardinal neighbors AND at least 2 neighbors agree with each other
        orphan = (c != up) & (c != dn) & (c != lf) & (c != rt) & (out[1:-1, 1:-1, 3] > 128)
        if not np.any(orphan):
            break

        # Replace orphan with majority among up/dn/lf/rt (prefer pair match)
        repl = np.where(up == dn, up, np.where(lf == rt, lf, np.where(up == lf, up, np.where(dn == rt, dn, up))))
        ys, xs = np.where(orphan)
        for y, x in zip(ys, xs):
            v = int(repl[y, x])
            out[y + 1, x + 1] = (v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >> 24) & 255)
    return out

def split_horizontal_sprites(rgba, min_gap=8):
    """Split side-by-side chroma-keyed sprites into cropped bounding-box RGBA images."""
    col_opaque = (rgba[..., 3] > 128).any(axis=0)
    spans = []
    in_span = False
    start = 0
    for x, val in enumerate(col_opaque):
        if val and not in_span:
            start = x
            in_span = True
        elif not val and in_span:
            if x - start > 20:
                spans.append((start, x))
            in_span = False
    if in_span and len(col_opaque) - start > 20:
        spans.append((start, len(col_opaque)))

    # Merge spans separated by tiny gaps (< min_gap)
    merged = []
    for s, e in spans:
        if merged and s - merged[-1][1] < min_gap:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))

    sprites = []
    for s, e in merged:
        sub = rgba[:, s:e]
        rows = np.where((sub[..., 3] > 128).any(axis=1))[0]
        if len(rows) > 0:
            sprites.append(sub[rows[0]:rows[-1] + 1, :].copy())
    return sprites

if __name__ == "__main__":
    print("Pipeline processor ready. Palette colors:", len(MASTER_HEX))
