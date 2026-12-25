#!/usr/bin/env python3
"""Generate 6 distinct Apollo pixel-art animated variants of card fly-out on use.

Native 512x288 pixel art -> 2x nearest-neighbor 1024x576 @ 30fps (2.2s loop, 66 frames).
All VFX, trails, shadows, sparks, and seals strictly use the Apollo palette.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

OUT_DIR = Path("/projects/mines-leader/docs/media/research/card_fly_visual")
OVERLAY_PATH = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds/overlays/gameplay_ui_overlay.png")
BG_REF_PATH = Path("/projects/mines-leader/docs/media/research/dynamic_backgrounds_v2/gameplay/G3_living_duel_lattice.png")

W, H = 512, 288
FPS = 30
N_FRAMES = 66  # 2.2 seconds

# Exact Apollo palette colors (RGB uint8)
APOLLO = {
    "ink_0":  (9, 10, 20),
    "ink_1":  (16, 20, 31),
    "ink_2":  (21, 29, 40),
    "ink_3":  (32, 46, 55),
    "slate":  (57, 74, 80),
    "mist":   (87, 114, 119),
    "ash":    (129, 151, 150),
    "silver": (168, 181, 178),
    "pale":   (199, 207, 204),
    "white":  (235, 237, 233),
    "gold_0": (136, 75, 43),
    "gold_1": (190, 119, 43),
    "gold_2": (222, 158, 65),
    "gold_3": (232, 193, 112),
    "red_0":  (65, 29, 49),
    "red_1":  (117, 36, 56),
    "red_2":  (165, 48, 48),
    "red_3":  (207, 87, 60),
    "orange": (218, 134, 62),
    "blue_0": (23, 32, 56),
    "blue_1": (37, 58, 94),
    "blue_2": (60, 94, 139),
    "blue_3": (79, 143, 186),
    "cyan_0": (115, 190, 211),
    "cyan_1": (164, 221, 219),
    "purp_0": (30, 29, 57),
    "purp_1": (64, 39, 81),
    "purp_2": (122, 54, 123),
    "pink":   (198, 81, 151),
}

# Key positions on 512x288 canvas
CARD_X0, CARD_X1 = 239, 283  # w = 44
CARD_Y0, CARD_Y1 = 229, 285  # h = 56
HAND_POS = (261.0, 257.0)
SLOT_POS = (258.0, 166.0)
TARGET_POS = (114.0, 122.0)  # target cell on left (opponent) board


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t: float) -> float:
    t = clamp(t)
    return t ** 3


def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def ease_out_back(t: float, s: float = 1.70158) -> float:
    t = clamp(t)
    return 1 + (s + 1) * ((t - 1) ** 3) + s * ((t - 1) ** 2)


def ease_out_quad(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 2


def quad_bezier(p0: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], t: float) -> tuple[float, float]:
    u = 1.0 - t
    x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
    return (x, y)


def load_scene_assets():
    """Extract pure background, clean overlay without middle hand card, middle card sprite, and card back."""
    ov_bgra = cv2.imread(str(OVERLAY_PATH), cv2.IMREAD_UNCHANGED)
    ov_rgba = cv2.cvtColor(ov_bgra, cv2.COLOR_BGRA2RGBA)

    # Extract middle hand card (44x56 RGBA)
    card_front = ov_rgba[CARD_Y0:CARD_Y1, CARD_X0:CARD_X1].copy()

    # Extract opponent card back from top hand for 3D flip (x=242..269, y=0..25 -> scale/pad to 44x56 or build crisp back)
    card_back = make_card_back(card_front.shape[1], card_front.shape[0])

    # Load G3 reference (1024x576 BGR) -> downsample 2x nearest to 512x288 RGB
    g3_bgr = cv2.imread(str(BG_REF_PATH), cv2.IMREAD_COLOR)
    g3_rgb = cv2.cvtColor(g3_bgr, cv2.COLOR_BGR2RGB)
    base_rgb = cv2.resize(g3_rgb, (W, H), interpolation=cv2.INTER_NEAREST)

    # Erase the middle hand card from base_rgb by patching with clean background lattice sampled from just above it
    # Sample a clean patch from the central channel right above the hand (y=198..226, x=236..286)
    bg_clean = base_rgb.copy()
    patch_h = 24
    patch = base_rgb[198:198 + patch_h, CARD_X0 - 2:CARD_X1 + 2].copy()
    for y in range(CARD_Y0 - 1, min(H, CARD_Y1 + 2)):
        py = (y - (CARD_Y0 - 1)) % patch_h
        bg_clean[y, CARD_X0 - 2:CARD_X1 + 2] = patch[py]

    # Subtle empty slot outline in hand where card was picked up
    return bg_clean, card_front, card_back


def make_card_back(w: int, h: int) -> np.ndarray:
    """Create a crisp Apollo pixel-art card back matching the game's crimson-and-navy back."""
    img = np.zeros((h, w, 4), dtype=np.uint8)
    # Outer dark ink border
    img[:, :, :3] = APOLLO["ink_0"]
    img[:, :, 3] = 255
    # Corner transparency (1px rounded)
    for cy, cx in [(0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)]:
        img[cy, cx, 3] = 0
    # Red frame
    img[1:h - 1, 1:w - 1, :3] = APOLLO["red_1"]
    img[2:h - 2, 2:w - 2, :3] = APOLLO["red_2"]
    img[3:h - 3, 3:w - 3, :3] = APOLLO["blue_0"]
    # Diamond crosshatch inside
    for y in range(4, h - 4):
        for x in range(4, w - 4):
            if (x + y) % 6 == 0 or (x - y) % 6 == 0:
                img[y, x, :3] = APOLLO["red_0"]
    # Center emblem ring + diamond
    cx, cy = w // 2, h // 2
    for y in range(4, h - 4):
        for x in range(4, w - 4):
            d = math.hypot(x - cx, y - cy)
            if 9.5 <= d <= 11.2:
                img[y, x, :3] = APOLLO["gold_2"]
            elif d < 9.5 and (abs(x - cx) + abs(y - cy)) <= 4:
                img[y, x, :3] = APOLLO["orange"]
    return img


def blit_card(
    canvas: np.ndarray,
    sprite: np.ndarray,
    cx: float,
    cy: float,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
    angle_deg: float = 0.0,
    alpha: float = 1.0,
    tint: tuple[float, float, float] | None = None,
    flash_color: tuple[int, int, int] | None = None,
    flash_amount: float = 0.0,
    shadow_offset: tuple[float, float] | None = None,
    shadow_alpha: float = 0.55,
    dissolve_progress: float = 0.0,
    glint_pos: float | None = None,
    border_glow: tuple[int, int, int] | None = None,
):
    """Render a pixel-art card sprite onto canvas with nearest-neighbor transform + optional VFX."""
    sh, sw = sprite.shape[:2]
    nw = max(1, int(round(sw * abs(scale_x))))
    nh = max(1, int(round(sh * abs(scale_y))))

    scaled = cv2.resize(sprite, (nw, nh), interpolation=cv2.INTER_NEAREST).copy()

    # Optional diagonal glint sweep across the card face
    if glint_pos is not None:
        yy, xx = np.mgrid[0:nh, 0:nw]
        diag = (xx / max(1, nw)) + (yy / max(1, nh)) * 0.65
        band = np.abs(diag - glint_pos)
        mask_a = scaled[:, :, 3] > 128
        hi = mask_a & (band < 0.10)
        mid = mask_a & (band >= 0.10) & (band < 0.20)
        scaled[mid, :3] = APOLLO["gold_3"]
        scaled[hi, :3] = APOLLO["white"]

    # Optional border glow (1px crisp outline)
    if border_glow is not None:
        a_mask = scaled[:, :, 3] > 128
        padded = np.pad(a_mask, 1, mode="constant", constant_values=False)
        eroded = padded[1:-1, 1:-1] & padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:]
        edge = a_mask & (~eroded)
        scaled[edge, :3] = border_glow

    # Optional dissolve (bottom-to-top fiery pixel burn)
    if dissolve_progress > 0.0:
        yy, xx = np.mgrid[0:nh, 0:nw]
        # Deterministic pixel hash noise
        noise = (((xx * 37 + yy * 17) ^ (xx * 13 - yy * 29)) & 31) / 31.0
        # Bottom (y = nh-1) dissolves first
        row_norm = 1.0 - (yy / max(1, nh - 1))
        threshold = dissolve_progress * 1.35 - 0.15
        edge_dist = row_norm + (noise - 0.5) * 0.28 - threshold
        burn_gone = edge_dist < 0.0
        burn_hot = (edge_dist >= 0.0) & (edge_dist < 0.08)
        burn_mid = (edge_dist >= 0.08) & (edge_dist < 0.16)
        burn_dark = (edge_dist >= 0.16) & (edge_dist < 0.22)
        a_ok = scaled[:, :, 3] > 128
        scaled[burn_gone, 3] = 0
        scaled[a_ok & burn_dark, :3] = APOLLO["red_1"]
        scaled[a_ok & burn_mid, :3] = APOLLO["orange"]
        scaled[a_ok & burn_hot, :3] = APOLLO["gold_3"]

    # Tint / dim
    if tint is not None:
        rgb = scaled[:, :, :3].astype(np.float32)
        rgb[:, :, 0] *= tint[0]
        rgb[:, :, 1] *= tint[1]
        rgb[:, :, 2] *= tint[2]
        scaled[:, :, :3] = np.clip(rgb, 0, 255).astype(np.uint8)

    # Flash blend
    if flash_color is not None and flash_amount > 0.01:
        a_ok = scaled[:, :, 3] > 128
        if flash_amount >= 0.8:
            scaled[a_ok, :3] = flash_color
        else:
            rgb = scaled[a_ok, :3].astype(np.float32)
            fc = np.array(flash_color, dtype=np.float32)
            scaled[a_ok, :3] = np.clip(rgb * (1.0 - flash_amount) + fc * flash_amount, 0, 255).astype(np.uint8)

    # Rotate with nearest neighbor into expanded box
    if abs(angle_deg) > 0.2:
        diag_sz = int(math.ceil(math.hypot(nw, nh))) + 4
        pad_img = np.zeros((diag_sz, diag_sz, 4), dtype=np.uint8)
        ox = (diag_sz - nw) // 2
        oy = (diag_sz - nh) // 2
        pad_img[oy:oy + nh, ox:ox + nw] = scaled
        M = cv2.getRotationMatrix2D((diag_sz / 2.0, diag_sz / 2.0), angle_deg, 1.0)
        rot = cv2.warpAffine(pad_img, M, (diag_sz, diag_sz), flags=cv2.INTER_NEAREST, borderValue=(0, 0, 0, 0))
    else:
        rot = scaled

    rh, rw = rot.shape[:2]

    # Draw shadow first if requested
    if shadow_offset is not None and shadow_alpha > 0.01:
        sx0 = int(round(cx + shadow_offset[0] - rw / 2.0))
        sy0 = int(round(cy + shadow_offset[1] - rh / 2.0))
        _composite_mask_color(canvas, rot[:, :, 3] > 128, sx0, sy0, APOLLO["ink_0"], shadow_alpha * alpha)

    # Composite card sprite
    x0 = int(round(cx - rw / 2.0))
    y0 = int(round(cy - rh / 2.0))
    _composite_rgba(canvas, rot, x0, y0, alpha)


def _composite_rgba(dst: np.ndarray, src: np.ndarray, x0: int, y0: int, alpha_mul: float = 1.0):
    sh, sw = src.shape[:2]
    dh, dw = dst.shape[:2]
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(dw, x0 + sw), min(dh, y0 + sh)
    if dx0 >= dx1 or dy0 >= dy1:
        return
    sx0, sy0 = dx0 - x0, dy0 - y0
    sx1, sy1 = sx0 + (dx1 - dx0), sy0 + (dy1 - dy0)
    sub = src[sy0:sy1, sx0:sx1]
    a = (sub[:, :, 3] > 128)
    if alpha_mul >= 0.99:
        dst[dy0:dy1, dx0:dx1][a] = sub[:, :, :3][a]
    else:
        # Ordered pixel-art dither for semi-transparency so colors stay pure Apollo!
        yy, xx = np.mgrid[dy0:dy1, dx0:dx1]
        bayer2 = ((yy & 1) * 2 + ((xx ^ yy) & 1)) / 4.0
        dither_mask = a & (alpha_mul > bayer2)
        dst[dy0:dy1, dx0:dx1][dither_mask] = sub[:, :, :3][dither_mask]


def _composite_mask_color(dst: np.ndarray, mask: np.ndarray, x0: int, y0: int, color: tuple[int, int, int], alpha: float):
    sh, sw = mask.shape[:2]
    dh, dw = dst.shape[:2]
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(dw, x0 + sw), min(dh, y0 + sh)
    if dx0 >= dx1 or dy0 >= dy1:
        return
    sx0, sy0 = dx0 - x0, dy0 - y0
    sx1, sy1 = sx0 + (dx1 - dx0), sy0 + (dy1 - dy0)
    m = mask[sy0:sy1, sx0:sx1]
    yy, xx = np.mgrid[dy0:dy1, dx0:dx1]
    bayer2 = ((yy & 1) * 2 + ((xx ^ yy) & 1)) / 4.0
    dm = m & (alpha > bayer2)
    dst[dy0:dy1, dx0:dx1][dm] = color


def draw_pixel_rect(img: np.ndarray, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int], thickness: int = 1):
    h, w = img.shape[:2]
    for t in range(thickness):
        ax0, ay0, ax1, ay1 = x0 + t, y0 + t, x1 - t, y1 - t
        if ax0 >= ax1 or ay0 >= ay1:
            break
        if 0 <= ay0 < h:
            img[ay0, max(0, ax0):min(w, ax1 + 1)] = color
        if 0 <= ay1 < h:
            img[ay1, max(0, ax0):min(w, ax1 + 1)] = color
        if 0 <= ax0 < w:
            img[max(0, ay0):min(h, ay1 + 1), ax0] = color
        if 0 <= ax1 < w:
            img[max(0, ay0):min(h, ay1 + 1), ax1] = color


def draw_px(img: np.ndarray, x: int, y: int, color: tuple[int, int, int], size: int = 1):
    h, w = img.shape[:2]
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(w, x + size)
    y1 = min(h, y + size)
    if x0 < x1 and y0 < y1:
        img[y0:y1, x0:x1] = color


def draw_pixel_circle(img: np.ndarray, cx: float, cy: float, r: float, color: tuple[int, int, int], thickness: float = 1.2):
    if r <= 0.5:
        return
    h, w = img.shape[:2]
    x0 = max(0, int(cx - r - 2))
    x1 = min(w, int(cx + r + 3))
    y0 = max(0, int(cy - r - 2))
    y1 = min(h, int(cy + r + 3))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.hypot(xx - cx, yy - cy)
    ring = np.abs(d - r) <= (thickness * 0.5)
    img[y0:y1, x0:x1][ring] = color


def draw_pixel_line(img: np.ndarray, p0: tuple[float, float], p1: tuple[float, float], color: tuple[int, int, int],
                    thickness: int = 1, dashed: bool = False, dash_phase: int = 0):
    x0, y0 = int(round(p0[0])), int(round(p0[1]))
    x1, y1 = int(round(p1[0])), int(round(p1[1]))
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    steps = max(dx, dy, 1)
    for i in range(steps + 1):
        if dashed and ((i + dash_phase) % 6) >= 3:
            continue
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        y = int(round(y0 + (y1 - y0) * t))
        draw_px(img, x - thickness // 2, y - thickness // 2, color, thickness)


def draw_target_reticle(img: np.ndarray, cx: float, cy: float, frame: int, pulse_col: tuple[int, int, int] = APOLLO["gold_2"], active: bool = False):
    """Draw a subtle pixel-art target cell highlight on the opponent's board."""
    r = 7 if not active else 8
    ix, iy = int(round(cx)), int(round(cy))
    col = APOLLO["white"] if active else (pulse_col if (frame // 4) % 2 == 0 else APOLLO["gold_3"])
    # Corner brackets around the 12x12 cell
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx = ix + sx * r
            by = iy + sy * r
            draw_px(img, bx, by, col, 1)
            draw_px(img, bx - sx, by, col, 1)
            draw_px(img, bx - 2 * sx, by, col, 1)
            draw_px(img, bx, by - sy, col, 1)
            draw_px(img, bx, by - 2 * sy, col, 1)


def apply_shake(img: np.ndarray, dx: int, dy: int) -> np.ndarray:
    if dx == 0 and dy == 0:
        return img
    out = np.full_like(img, APOLLO["ink_0"])
    h, w = img.shape[:2]
    src_x0 = max(0, -dx)
    src_y0 = max(0, -dy)
    dst_x0 = max(0, dx)
    dst_y0 = max(0, dy)
    cw = w - abs(dx)
    ch = h - abs(dy)
    out[dst_y0:dst_y0 + ch, dst_x0:dst_x0 + cw] = img[src_y0:src_y0 + ch, src_x0:src_x0 + cw]
    return out


# ===========================================================================
# VARIANT A: Tactile Table Slam (Balatro / Inscryption weight + shadow + dust)
# ===========================================================================
def render_variant_a(bg: np.ndarray, front: np.ndarray, back: np.ndarray) -> tuple[str, list[np.ndarray]]:
    frames = []
    # Timeline (66 frames @ 30fps):
    # 0..6:   idle in hand (reticle on target)
    # 6..10:  anticipation dip down (-5px, slight tilt -7 deg, squash 1.04x0.94)
    # 10..24: snappy upward arc to above center slot (height shadow drifts down, banking angle, scale up to 1.32x)
    # 24..28: slam down onto table slot (fast drop, scale 1.32 -> 1.12x0.90 squash)
    # 28..35: settle bounce (1.12x0.90 -> 1.0x1.0) + pixel dust puff + 2px screen micro-shake
    # 35..48: crisp pause at 1.0x
    # 48..56: smooth dim to dropped state (0.62)
    # 56..66: hold settled
    dust_angles = [i * (2 * math.pi / 12) + 0.15 for i in range(12)]
    for f in range(N_FRAMES):
        canvas = bg.copy()
        draw_target_reticle(canvas, TARGET_POS[0], TARGET_POS[1], f, active=(28 <= f <= 34))

        shake_x, shake_y = 0, 0
        tint = None
        flash_col, flash_amt = None, 0.0
        border_glow = None

        if f < 6:
            cx, cy = HAND_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (1, 2), 0.35
        elif f < 10:
            t = ease_out_quad((f - 6) / 4.0)
            cx = HAND_POS[0]
            cy = HAND_POS[1] + 5.0 * t
            sx = lerp(1.0, 1.05, t)
            sy = lerp(1.0, 0.93, t)
            ang = lerp(0.0, -7.0, t)
            sh_off, sh_a = (1, 1), 0.45
        elif f < 24:
            t = ease_out_cubic((f - 10) / 14.0)
            # High arc slightly right of center
            p0 = (HAND_POS[0], HAND_POS[1] + 5.0)
            p1 = (HAND_POS[0] + 24.0, 185.0)
            p2 = (SLOT_POS[0], SLOT_POS[1] - 14.0)
            cx, cy = quad_bezier(p0, p1, p2, t)
            height = math.sin(t * math.pi * 0.85)
            sx = lerp(0.95, 1.30, t)
            sy = lerp(1.08, 1.30, t)
            ang = lerp(-7.0, 11.0, math.sin(t * math.pi)) + lerp(0.0, -3.0, t)
            sh_off = (int(round(3 + height * 9)), int(round(4 + height * 16)))
            sh_a = 0.52
        elif f < 28:
            t = ease_in_cubic((f - 24) / 4.0)
            cx = SLOT_POS[0]
            cy = lerp(SLOT_POS[1] - 14.0, SLOT_POS[1], t)
            sx = lerp(1.30, 1.14, t)
            sy = lerp(1.30, 0.90, t)
            ang = lerp(-3.0, -2.0, t)
            sh_off = (int(round(lerp(8, 2, t))), int(round(lerp(14, 3, t))))
            sh_a = 0.60
            if f == 27:
                flash_col, flash_amt = APOLLO["gold_3"], 0.35
        else:
            cx, cy = SLOT_POS
            ang = -2.0
            sh_off, sh_a = (2, 3), 0.55
            if f < 34:
                t = ease_out_cubic((f - 28) / 6.0)
                sx = lerp(1.14, 1.0, t)
                sy = lerp(0.90, 1.0, t)
                if f == 28:
                    shake_x, shake_y = 0, 2
                    flash_col, flash_amt = APOLLO["white"], 0.45
                elif f == 29:
                    shake_x, shake_y = -1, -1
                elif f == 30:
                    shake_x, shake_y = 1, 0
            else:
                sx, sy = 1.0, 1.0
            if f >= 48:
                dt = clamp((f - 48) / 8.0)
                v = lerp(1.0, 0.62, dt)
                tint = (v, v, v)

        # Impact dust ring & sparks behind/around card on frames 28..40
        if 28 <= f <= 40:
            dt = (f - 28) / 12.0
            r_ring = 18.0 + ease_out_cubic(dt) * 20.0
            ring_col = APOLLO["gold_3"] if f < 31 else (APOLLO["silver"] if f < 35 else APOLLO["slate"])
            draw_pixel_circle(canvas, SLOT_POS[0], SLOT_POS[1] + 4, r_ring, ring_col, thickness=1.4 if f < 33 else 1.0)
            for idx, a in enumerate(dust_angles):
                dist = 18.0 + ease_out_quad(dt) * (16.0 + (idx % 3) * 6.0)
                px = int(round(SLOT_POS[0] + math.cos(a) * dist * 1.15))
                py = int(round(SLOT_POS[1] + 4 + math.sin(a) * dist * 0.82))
                col = APOLLO["pale"] if dt < 0.35 else (APOLLO["ash"] if dt < 0.7 else APOLLO["slate"])
                sz = 2 if dt < 0.45 else 1
                draw_px(canvas, px, py, col, sz)

        blit_card(canvas, front, cx, cy, sx, sy, ang,
                  tint=tint, flash_color=flash_col, flash_amount=flash_amt,
                  shadow_offset=sh_off, shadow_alpha=sh_a, border_glow=border_glow)

        if shake_x or shake_y:
            canvas = apply_shake(canvas, shake_x, shake_y)
        frames.append(canvas)
    return "A_table_slam", frames


# ===========================================================================
# VARIANT B: Target Lock & Snap-Back (Card physically strikes target cell)
# ===========================================================================
def render_variant_b(bg: np.ndarray, front: np.ndarray, back: np.ndarray) -> tuple[str, list[np.ndarray]]:
    frames = []
    # Timeline:
    # 0..6:   idle in hand
    # 6..18:  fast dash straight from hand -> TARGET_POS with 3 ghost afterimages + speed bank
    # 18..23: hit-stop on target cell! Bright cross-spark + shock ring + flash
    # 23..35: snappy ricochet arc from TARGET_POS -> SLOT_POS (ease_out_back)
    # 35..48: settle in center slot
    # 48..56: dim to dropped
    # 56..66: hold
    history: list[tuple[float, float, float, float, float]] = []

    for f in range(N_FRAMES):
        canvas = bg.copy()
        draw_target_reticle(canvas, TARGET_POS[0], TARGET_POS[1], f, active=(17 <= f <= 26))

        shake_x, shake_y = 0, 0
        tint = None
        flash_col, flash_amt = None, 0.0
        border_glow = None

        if f < 6:
            cx, cy = HAND_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (1, 2), 0.35
        elif f < 18:
            t = ease_in_cubic((f - 6) / 12.0)
            p1 = (175.0, 215.0)
            cx, cy = quad_bezier(HAND_POS, p1, TARGET_POS, t)
            # Stretch along velocity, shrink slightly as it dives toward the board
            sx = lerp(1.0, 0.78, t)
            sy = lerp(1.0, 1.08, math.sin(t * math.pi)) * lerp(1.0, 0.82, t)
            ang = lerp(0.0, 24.0, t)
            sh_off, sh_a = (4, 8), 0.45
            border_glow = APOLLO["gold_3"] if t > 0.4 else None
        elif f < 23:
            # Hit-stop on target cell!
            cx = TARGET_POS[0] + (1 if f == 19 else (-1 if f == 20 else 0))
            cy = TARGET_POS[1] + (-1 if f == 18 else 0)
            sx, sy, ang = 0.88, 0.84, 18.0
            sh_off, sh_a = (2, 3), 0.55
            flash_col = APOLLO["white"] if f < 20 else APOLLO["gold_3"]
            flash_amt = 0.85 if f < 20 else 0.40
            if f == 18:
                shake_x, shake_y = -2, 1
            elif f == 19:
                shake_x, shake_y = 2, -1
        elif f < 36:
            t = ease_out_back((f - 23) / 13.0, s=1.1)
            t_clamped = clamp((f - 23) / 13.0)
            p1 = (182.0, 108.0)
            cx, cy = quad_bezier(TARGET_POS, p1, SLOT_POS, t_clamped)
            sx = lerp(0.84, 1.0, t)
            sy = lerp(0.84, 1.0, t)
            ang = lerp(18.0, 0.0, ease_out_cubic(t_clamped))
            sh_off = (int(round(lerp(6, 2, t_clamped))), int(round(lerp(12, 3, t_clamped))))
            sh_a = 0.50
        else:
            cx, cy = SLOT_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (2, 3), 0.55
            if f >= 48:
                dt = clamp((f - 48) / 8.0)
                v = lerp(1.0, 0.62, dt)
                tint = (v, v, v)

        # Draw ghost afterimages during dash (frames 8..22)
        if 8 <= f <= 21:
            for back_i, alpha_g in [(3, 0.25), (2, 0.40), (1, 0.55)]:
                if len(history) >= back_i:
                    gx, gy, gsx, gsy, gang = history[-back_i]
                    blit_card(canvas, front, gx, gy, gsx, gsy, gang,
                              alpha=alpha_g, flash_color=APOLLO["cyan_0"], flash_amount=0.75)

        history.append((cx, cy, sx, sy, ang))

        # Target impact burst on frames 18..31
        if 18 <= f <= 31:
            dt = (f - 18) / 13.0
            r1 = 6.0 + ease_out_cubic(dt) * 26.0
            c1 = APOLLO["white"] if f < 21 else (APOLLO["gold_3"] if f < 25 else APOLLO["orange"])
            draw_pixel_circle(canvas, TARGET_POS[0], TARGET_POS[1], r1, c1, thickness=2.0 if f < 22 else 1.0)
            # Crisp 4-way pixel star flare
            if f < 25:
                arm = int(round((1.0 - (f - 18) / 7.0) * 18))
                ix, iy = int(TARGET_POS[0]), int(TARGET_POS[1])
                draw_pixel_line(canvas, (ix - arm, iy), (ix + arm, iy), APOLLO["white"], 1)
                draw_pixel_line(canvas, (ix, iy - arm), (ix, iy + arm), APOLLO["white"], 1)
            # 8 radial sparks
            for k in range(8):
                a = k * math.pi / 4.0 + 0.35
                dist = 5.0 + ease_out_quad(dt) * 24.0
                px = int(round(TARGET_POS[0] + math.cos(a) * dist))
                py = int(round(TARGET_POS[1] + math.sin(a) * dist))
                scol = APOLLO["gold_3"] if dt < 0.5 else APOLLO["red_3"]
                draw_px(canvas, px, py, scol, 2 if dt < 0.4 else 1)

        blit_card(canvas, front, cx, cy, sx, sy, ang,
                  tint=tint, flash_color=flash_col, flash_amount=flash_amt,
                  shadow_offset=sh_off, shadow_alpha=sh_a, border_glow=border_glow)

        if shake_x or shake_y:
            canvas = apply_shake(canvas, shake_x, shake_y)
        frames.append(canvas)
    return "B_target_strike", frames


# ===========================================================================
# VARIANT C: 3D Card Flip & Energy Burst (Y-axis flip + glint + energy bolt)
# ===========================================================================
def render_variant_c(bg: np.ndarray, front: np.ndarray, back: np.ndarray) -> tuple[str, list[np.ndarray]]:
    frames = []
    # Timeline:
    # 0..6:   idle in hand
    # 6..24:  graceful arc to center slot while doing a crisp 360-deg horizontal 3D Y-axis flip!
    #         (cos(theta) foreshortening: front -> edge -> back -> edge -> front)
    # 24..34: diagonal gold-white glint sweeps across card face + energy bolt fires to TARGET_POS
    # 34..42: impact ripple on TARGET_POS
    # 42..48: hold
    # 48..56: dim to dropped
    # 56..66: hold
    for f in range(N_FRAMES):
        canvas = bg.copy()
        draw_target_reticle(canvas, TARGET_POS[0], TARGET_POS[1], f, active=(30 <= f <= 38))

        tint = None
        glint_pos = None
        border_glow = None
        sprite = front

        if f < 6:
            cx, cy = HAND_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (1, 2), 0.35
        elif f < 24:
            t = ease_out_cubic((f - 6) / 18.0)
            p1 = (HAND_POS[0] + 18.0, 200.0)
            cx, cy = quad_bezier(HAND_POS, p1, SLOT_POS, t)
            # Full 3D Y-axis flip (0 -> 2*pi)
            theta = t * 2.0 * math.pi
            cos_t = math.cos(theta)
            scale_base = lerp(1.0, 1.18, math.sin(t * math.pi))
            sx = max(0.08, abs(cos_t)) * scale_base
            sy = scale_base
            sprite = front if cos_t >= 0.0 else back
            ang = math.sin(t * math.pi) * 8.0
            height = math.sin(t * math.pi)
            sh_off = (int(round(2 + height * 6)), int(round(3 + height * 10)))
            sh_a = 0.48
        elif f < 34:
            t = (f - 24) / 10.0
            cx, cy = SLOT_POS
            pulse = 1.0 + 0.12 * math.sin(t * math.pi)
            sx, sy, ang = pulse, pulse, 0.0
            glint_pos = lerp(-0.15, 1.75, ease_out_quad(t))
            border_glow = APOLLO["gold_3"] if t < 0.7 else APOLLO["gold_2"]
            sh_off, sh_a = (3, 5), 0.50
        else:
            cx, cy = SLOT_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (2, 3), 0.55
            if f >= 48:
                dt = clamp((f - 48) / 8.0)
                v = lerp(1.0, 0.62, dt)
                tint = (v, v, v)

        blit_card(canvas, sprite, cx, cy, sx, sy, ang,
                  tint=tint, shadow_offset=sh_off, shadow_alpha=sh_a,
                  glint_pos=glint_pos, border_glow=border_glow)

        # Energy bolt shooting from card center to TARGET_POS (frames 26..34)
        if 26 <= f <= 34:
            bt = (f - 26) / 8.0
            p0 = (SLOT_POS[0] - 18, SLOT_POS[1] - 4)
            p1 = (190.0, 126.0)
            # Draw glowing tapered pixel trail from tail to head
            head_t = ease_out_quad(bt)
            tail_t = max(0.0, head_t - 0.35)
            steps = 22
            for s in range(steps + 1):
                u = lerp(tail_t, head_t, s / steps)
                bx, by = quad_bezier(p0, p1, TARGET_POS, u)
                frac = s / steps
                col = APOLLO["white"] if frac > 0.8 else (APOLLO["cyan_1"] if frac > 0.45 else APOLLO["blue_3"])
                sz = 3 if frac > 0.85 else (2 if frac > 0.4 else 1)
                draw_px(canvas, int(bx) - sz // 2, int(by) - sz // 2, col, sz)

        # Impact burst on target cell (frames 33..44)
        if 33 <= f <= 44:
            dt = (f - 33) / 11.0
            r = 4.0 + ease_out_cubic(dt) * 20.0
            col = APOLLO["white"] if f < 36 else (APOLLO["cyan_1"] if f < 39 else APOLLO["blue_3"])
            draw_pixel_circle(canvas, TARGET_POS[0], TARGET_POS[1], r, col, thickness=1.8 if f < 37 else 1.0)
            for k in range(6):
                a = k * math.pi / 3.0 + 0.2
                dist = 4.0 + ease_out_quad(dt) * 18.0
                draw_px(canvas, int(TARGET_POS[0] + math.cos(a) * dist), int(TARGET_POS[1] + math.sin(a) * dist),
                        APOLLO["cyan_1"] if dt < 0.5 else APOLLO["blue_3"], 2 if dt < 0.4 else 1)

        frames.append(canvas)
    return "C_flip_energy_bolt", frames


# ===========================================================================
# VARIANT D: Arc Toss + Burn/Dissolve Cast (Showcase then ignite into embers)
# ===========================================================================
def render_variant_d(bg: np.ndarray, front: np.ndarray, back: np.ndarray) -> tuple[str, list[np.ndarray]]:
    frames = []
    # Timeline:
    # 0..6:   idle in hand
    # 6..18:  brisk upward arc into center showcase (scale 1.0 -> 1.18)
    # 18..22: bright activation flash (white/gold)
    # 22..32: brief readable showcase hold
    # 32..52: bottom-to-top pixel fire dissolve + rising Apollo embers + spark stream to target
    # 52..66: embers drift up & fade out, center stays clean!
    rng = np.random.default_rng(42)
    # Pre-generate 38 deterministic embers spawning from card body during dissolve
    embers = []
    for _ in range(38):
        spawn_f = int(rng.integers(32, 48))
        ex = SLOT_POS[0] + float(rng.uniform(-20, 20))
        ey = SLOT_POS[1] + float(rng.uniform(-18, 22))
        vx = float(rng.uniform(-0.8, 0.8))
        vy = float(rng.uniform(-2.2, -0.9))
        life = int(rng.integers(10, 20))
        embers.append((spawn_f, ex, ey, vx, vy, life))

    for f in range(N_FRAMES):
        canvas = bg.copy()
        draw_target_reticle(canvas, TARGET_POS[0], TARGET_POS[1], f, pulse_col=APOLLO["orange"], active=(36 <= f <= 46))

        flash_col, flash_amt = None, 0.0
        border_glow = None
        dissolve = 0.0
        show_card = True

        if f < 6:
            cx, cy = HAND_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (1, 2), 0.35
        elif f < 18:
            t = ease_out_cubic((f - 6) / 12.0)
            p1 = (HAND_POS[0] - 16.0, 205.0)
            cx, cy = quad_bezier(HAND_POS, p1, SLOT_POS, t)
            sx = lerp(1.0, 1.16, t)
            sy = lerp(1.0, 1.16, t)
            ang = lerp(0.0, -10.0, math.sin(t * math.pi))
            sh_off, sh_a = (3, 7), 0.45
        elif f < 32:
            cx, cy = SLOT_POS
            sx, sy, ang = 1.16, 1.16, 0.0
            sh_off, sh_a = (3, 6), 0.48
            if f < 22:
                flash_col = APOLLO["white"] if f < 20 else APOLLO["gold_3"]
                flash_amt = 0.75 if f < 20 else 0.35
            border_glow = APOLLO["orange"] if f >= 20 else APOLLO["gold_3"]
        elif f < 52:
            dt = (f - 32) / 20.0
            cx, cy = SLOT_POS[0], SLOT_POS[1] - dt * 5.0
            sx, sy, ang = 1.16, 1.16, 0.0
            dissolve = dt
            sh_off, sh_a = (3, 6), 0.45 * (1.0 - dt)
        else:
            show_card = False

        if show_card:
            blit_card(canvas, front, cx, cy, sx, sy, ang,
                      flash_color=flash_col, flash_amount=flash_amt,
                      shadow_offset=sh_off, shadow_alpha=sh_a,
                      dissolve_progress=dissolve, border_glow=border_glow)

        # Rising pixel embers
        for spawn_f, ex, ey, vx, vy, life in embers:
            age = f - spawn_f
            if 0 <= age < life:
                p = age / life
                px = int(round(ex + vx * age + math.sin(age * 0.6) * 1.5))
                py = int(round(ey + vy * age))
                if p < 0.25:
                    col, sz = APOLLO["gold_3"], 2
                elif p < 0.55:
                    col, sz = APOLLO["orange"], 2 if age % 2 == 0 else 1
                elif p < 0.80:
                    col, sz = APOLLO["red_3"], 1
                else:
                    col, sz = APOLLO["red_1"], 1
                draw_px(canvas, px, py, col, sz)

        # Fiery ember stream curving from dissolving card to target cell (frames 34..48)
        if 34 <= f <= 48:
            for idx in range(5):
                st = (f - 34 - idx * 1.4) / 10.0
                if 0.0 <= st <= 1.0:
                    p0 = (SLOT_POS[0] - 10, SLOT_POS[1] - 8 + idx * 3)
                    p1 = (185.0, 100.0 + idx * 8)
                    bx, by = quad_bezier(p0, p1, TARGET_POS, ease_in_out_cubic(st))
                    col = APOLLO["gold_3"] if st > 0.7 else APOLLO["orange"]
                    draw_px(canvas, int(bx), int(by), col, 2)
                    draw_px(canvas, int(bx) + 2, int(by) + 1, APOLLO["red_3"], 1)

        if 42 <= f <= 52:
            dt = (f - 42) / 10.0
            draw_pixel_circle(canvas, TARGET_POS[0], TARGET_POS[1], 4 + ease_out_cubic(dt) * 18,
                              APOLLO["gold_3"] if dt < 0.35 else APOLLO["red_3"], thickness=1.5 if dt < 0.5 else 1.0)

        frames.append(canvas)
    return "D_burn_dissolve", frames


# ===========================================================================
# VARIANT E: Precision Rail Slide + Stamp Seal (Fast competitive tactical)
# ===========================================================================
def render_variant_e(bg: np.ndarray, front: np.ndarray, back: np.ndarray) -> tuple[str, list[np.ndarray]]:
    frames = []
    # Timeline:
    # 0..6:   idle in hand
    # 6..15:  ultra-crisp 9-frame eased-out rail slide straight up to SLOT_POS + pixel speed-lines
    # 15..24: instant lock-in! Expanding crisp rectangular gold pixel seal + dotted tactical link to TARGET_POS
    # 24..44: clean hold + target lock ping
    # 44..52: dim to dropped
    # 52..66: hold
    for f in range(N_FRAMES):
        canvas = bg.copy()
        draw_target_reticle(canvas, TARGET_POS[0], TARGET_POS[1], f, active=(19 <= f <= 30))

        tint = None
        border_glow = None
        flash_col, flash_amt = None, 0.0

        if f < 6:
            cx, cy = HAND_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (1, 2), 0.35
        elif f < 15:
            t = ease_out_cubic((f - 6) / 9.0)
            cx = lerp(HAND_POS[0], SLOT_POS[0], t)
            cy = lerp(HAND_POS[1], SLOT_POS[1], t)
            sx = lerp(0.96, 1.12, t)
            sy = lerp(1.08, 1.12, t)
            ang = 0.0
            sh_off, sh_a = (2, 4), 0.45
            # Crisp vertical pixel speed-lines in the wake
            for lx_off in (-16, -6, 7, 17):
                lx = int(cx + lx_off)
                ly0 = int(cy + 28)
                ly1 = int(min(HAND_POS[1] + 20, cy + 28 + (1.0 - t) * 44))
                if ly1 > ly0:
                    draw_pixel_line(canvas, (lx, ly0), (lx, ly1), APOLLO["cyan_0"] if abs(lx_off) < 10 else APOLLO["blue_3"], 1)
        elif f < 23:
            t = ease_out_cubic((f - 15) / 8.0)
            cx, cy = SLOT_POS
            s = lerp(1.12, 1.0, t)
            sx, sy, ang = s, s, 0.0
            sh_off, sh_a = (2, 3), 0.55
            border_glow = APOLLO["white"] if f < 17 else APOLLO["gold_3"]
            if f == 15:
                flash_col, flash_amt = APOLLO["white"], 0.55
        else:
            cx, cy = SLOT_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (2, 3), 0.55
            if f >= 44:
                dt = clamp((f - 44) / 8.0)
                v = lerp(1.0, 0.62, dt)
                tint = (v, v, v)

        # Expanding rectangular activation seal around card (frames 15..26)
        if 15 <= f <= 26:
            dt = (f - 15) / 11.0
            pad = int(round(2 + ease_out_cubic(dt) * 14))
            hw, hh = 22 + pad, 28 + pad
            scol = APOLLO["white"] if f < 17 else (APOLLO["gold_3"] if f < 21 else APOLLO["gold_1"])
            draw_pixel_rect(canvas, int(SLOT_POS[0]) - hw, int(SLOT_POS[1]) - hh,
                            int(SLOT_POS[0]) + hw, int(SLOT_POS[1]) + hh, scol, thickness=1)

        # Crisp dotted tactical trajectory line from card -> target cell (frames 16..34)
        if 16 <= f <= 34:
            lt = clamp((f - 16) / 6.0)
            p_start = (SLOT_POS[0] - 24, SLOT_POS[1] - 4)
            p_end = (lerp(p_start[0], TARGET_POS[0], lt), lerp(p_start[1], TARGET_POS[1], lt))
            lcol = APOLLO["gold_3"] if f < 28 else APOLLO["gold_1"]
            draw_pixel_line(canvas, p_start, p_end, lcol, thickness=1, dashed=True, dash_phase=-f)
            if lt >= 0.99:
                # Target lock square pulse
                pt = (f - 22) / 12.0
                if 0 <= pt <= 1:
                    rp = int(round(6 + ease_out_quad(pt) * 10))
                    ix, iy = int(TARGET_POS[0]), int(TARGET_POS[1])
                    draw_pixel_rect(canvas, ix - rp, iy - rp, ix + rp, iy + rp,
                                    APOLLO["white"] if f < 25 else APOLLO["gold_3"], 1)

        blit_card(canvas, front, cx, cy, sx, sy, ang,
                  tint=tint, flash_color=flash_col, flash_amount=flash_amt,
                  shadow_offset=sh_off, shadow_alpha=sh_a, border_glow=border_glow)
        frames.append(canvas)
    return "E_tactical_slide_seal", frames


# ===========================================================================
# VARIANT F: Hover Showcase & Ribbon Orb (Juicy tapered ribbon + orb + tuck)
# ===========================================================================
def render_variant_f(bg: np.ndarray, front: np.ndarray, back: np.ndarray) -> tuple[str, list[np.ndarray]]:
    frames = []
    # Timeline:
    # 0..6:   idle in hand
    # 6..22:  smooth sweeping curve up to hover showcase (SLOT_POS + (0, -10)) with tapered Apollo pixel ribbon trail
    # 22..36: gentle hover pulse + 4 corner pixel sparkles + glowing orb arcs into TARGET_POS
    # 36..44: smooth tuck-in settle down into dropped pile (tilt -4 deg, scale 1.0, dim)
    # 44..66: hold settled
    trail_pts: list[tuple[float, float]] = []

    for f in range(N_FRAMES):
        canvas = bg.copy()
        draw_target_reticle(canvas, TARGET_POS[0], TARGET_POS[1], f, pulse_col=APOLLO["cyan_0"], active=(32 <= f <= 40))

        tint = None
        border_glow = None
        hover_pos = (SLOT_POS[0], SLOT_POS[1] - 10.0)

        if f < 6:
            cx, cy = HAND_POS
            sx, sy, ang = 1.0, 1.0, 0.0
            sh_off, sh_a = (1, 2), 0.35
        elif f < 22:
            t = ease_out_back((f - 6) / 16.0, s=0.9)
            tc = clamp((f - 6) / 16.0)
            p1 = (HAND_POS[0] + 32.0, 206.0)
            cx, cy = quad_bezier(HAND_POS, p1, hover_pos, tc)
            sx = lerp(1.0, 1.18, clamp(t, 0.0, 1.3))
            sy = sx
            ang = math.sin(tc * math.pi) * -12.0
            sh_off = (int(round(2 + tc * 5)), int(round(3 + tc * 9)))
            sh_a = 0.45
            trail_pts.append((cx, cy + 16))
        elif f < 36:
            t = (f - 22) / 14.0
            cx = hover_pos[0]
            cy = hover_pos[1] + math.sin(t * math.pi * 2.0) * 2.0
            sx = 1.18 + 0.04 * math.sin(t * math.pi)
            sy = sx
            ang = math.sin(t * math.pi * 2.0) * 2.5
            sh_off, sh_a = (6, 11), 0.45
            border_glow = APOLLO["cyan_1"] if t < 0.6 else APOLLO["gold_3"]
            if trail_pts:
                trail_pts.pop(0)
        elif f < 46:
            t = ease_in_out_cubic((f - 36) / 10.0)
            cx = lerp(hover_pos[0], SLOT_POS[0], t)
            cy = lerp(hover_pos[1], SLOT_POS[1], t)
            sx = lerp(1.18, 1.0, t)
            sy = sx
            ang = lerp(0.0, -4.0, t)
            sh_off = (int(round(lerp(6, 2, t))), int(round(lerp(11, 3, t))))
            sh_a = 0.55
            v = lerp(1.0, 0.65, t)
            tint = (v, v, v)
            trail_pts.clear()
        else:
            cx, cy = SLOT_POS
            sx, sy, ang = 1.0, 1.0, -4.0
            sh_off, sh_a = (2, 3), 0.55
            tint = (0.65, 0.65, 0.65)

        # Draw tapered pixel ribbon behind card during arc
        if len(trail_pts) >= 2:
            n_pts = len(trail_pts)
            for i in range(n_pts - 1):
                frac = (i + 1) / n_pts
                col = APOLLO["cyan_1"] if frac > 0.7 else (APOLLO["cyan_0"] if frac > 0.35 else APOLLO["blue_2"])
                th = 4 if frac > 0.75 else (3 if frac > 0.4 else 1)
                draw_pixel_line(canvas, trail_pts[i], trail_pts[i + 1], col, thickness=th)

        blit_card(canvas, front, cx, cy, sx, sy, ang,
                  tint=tint, shadow_offset=sh_off, shadow_alpha=sh_a, border_glow=border_glow)

        # 4 corner pixel sparkles during hover showcase (frames 22..35)
        if 22 <= f <= 35:
            st = (f - 22) / 13.0
            for idx, (ox, oy) in enumerate([(-27, -33), (27, -33), (-27, 29), (27, 29)]):
                phase = (st * 2.0 + idx * 0.25) % 1.0
                if phase < 0.7:
                    sx_p = int(hover_pos[0] + ox)
                    sy_p = int(hover_pos[1] + oy - phase * 4)
                    c_sp = APOLLO["white"] if phase < 0.3 else APOLLO["gold_3"]
                    draw_px(canvas, sx_p, sy_p, c_sp, 1)
                    if phase < 0.45:
                        draw_px(canvas, sx_p - 1, sy_p, c_sp, 1)
                        draw_px(canvas, sx_p + 1, sy_p, c_sp, 1)
                        draw_px(canvas, sx_p, sy_p - 1, c_sp, 1)
                        draw_px(canvas, sx_p, sy_p + 1, c_sp, 1)

        # Glowing orb arcing from hover card -> TARGET_POS (frames 24..34)
        if 24 <= f <= 34:
            ot = (f - 24) / 10.0
            p0 = (hover_pos[0] - 18, hover_pos[1] - 6)
            p1 = (182.0, 96.0)
            # Tail + orb
            for k in range(5):
                u = clamp(ot - k * 0.06)
                ox, oy = quad_bezier(p0, p1, TARGET_POS, ease_in_out_cubic(u))
                col = APOLLO["white"] if k == 0 else (APOLLO["cyan_1"] if k <= 2 else APOLLO["blue_3"])
                sz = 4 if k == 0 else (3 if k == 1 else (2 if k == 2 else 1))
                draw_px(canvas, int(ox) - sz // 2, int(oy) - sz // 2, col, sz)

        if 34 <= f <= 44:
            dt = (f - 34) / 10.0
            draw_pixel_circle(canvas, TARGET_POS[0], TARGET_POS[1], 4 + ease_out_cubic(dt) * 18,
                              APOLLO["cyan_1"] if dt < 0.4 else APOLLO["blue_3"], thickness=1.5 if dt < 0.5 else 1.0)

        frames.append(canvas)
    return "F_ribbon_showcase", frames


def encode_mp4(frames_rgb: list[np.ndarray], out_mp4: Path):
    """Upscale 2x nearest-neighbor (1024x576) and encode crisp H.264 MP4."""
    w2, h2 = W * 2, H * 2
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w2}x{h2}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-preset", "fast",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for fr in frames_rgb:
        up = cv2.resize(fr, (w2, h2), interpolation=cv2.INTER_NEAREST)
        proc.stdin.write(up.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed for {out_mp4} (code {ret})")


def save_gif(frames_rgb: list[np.ndarray], out_gif: Path):
    """Save native 512x288 palette-optimized GIF for contact sheet."""
    # Subsample every 2nd frame (15 fps) so the GIF stays snappy and light
    sub = frames_rgb[::2]
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS // 2),
        "-i", "-",
        "-vf", "split[s0][s1];[s0]palettegen=max_colors=64:stats_mode=single[p];[s1][p]paletteuse=dither=none",
        str(out_gif),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for fr in sub:
        proc.stdin.write(fr.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg gif failed for {out_gif} (code {ret})")


def _run_one(task):
    idx, key_frame = task
    bg, front, back = load_scene_assets()
    fns = [
        render_variant_a,
        render_variant_b,
        render_variant_c,
        render_variant_d,
        render_variant_e,
        render_variant_f,
    ]
    name, frames = fns[idx](bg, front, back)
    mp4_path = OUT_DIR / f"{name}.mp4"
    gif_path = OUT_DIR / f"{name}.gif"
    png_path = OUT_DIR / f"{name}.png"
    encode_mp4(frames, mp4_path)
    save_gif(frames, gif_path)
    # Save hero key-frame PNG (2x nearest)
    hero = cv2.resize(frames[key_frame], (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(str(png_path), cv2.cvtColor(hero, cv2.COLOR_RGB2BGR))
    return name


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Hero key-frames showing the signature moment of each variant
    tasks = [
        (0, 29),  # A: slam impact + dust ring
        (1, 20),  # B: target strike hit-stop + spark burst
        (2, 29),  # C: glint + energy bolt firing to target
        (3, 40),  # D: bottom-to-top fire dissolve + rising embers
        (4, 19),  # E: rectangular stamp seal + dotted tactical link
        (5, 29),  # F: hover showcase + sparkles + orb arc
    ]
    with ProcessPoolExecutor(max_workers=6) as ex:
        names = list(ex.map(_run_one, tasks))
    print("Generated:", ", ".join(names))


if __name__ == "__main__":
    main()
