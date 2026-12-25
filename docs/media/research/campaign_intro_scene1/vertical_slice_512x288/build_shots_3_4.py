#!/usr/bin/env python3
"""
Clean modular 512x288 pixel-art layers + animated engine-lighting previews for
Scene 1 Shot 3 ("Tavern Interior & Innkeeper") and Shot 4 ("The Cellar Omen & Sliding Mug").
Reuses the exact Mines Leader palette and non-Santa medieval Mentor.
"""

import math
import os
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
sys.path.insert(0, OUT_DIR)
from build_slice import (
    W, H, AW, AH, PAL, hex_rgba,
    save_png, upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
)
from build_shots_1_2 import XPAL, line, bayer_quant


# =========================================================================
# SHOT 3: INSIDE THE TAVERN & SHADOW OF THE INNKEEPER (512x288)
# =========================================================================
def s3_layer0_hall_bg():
    img = new_canvas(AW, AH)
    # Stone wall back + wooden plank floor (y=88..144)
    rect(img, 0, 0, AW, 90, PAL["navy_deep"])
    # Subtle wall bricks
    for row, y in enumerate(range(14, 88, 7)):
        off = (row % 2) * 7
        hline(img, 0, AW, y, PAL["void"])
        for x in range(-off, AW, 14):
            vline(img, x, y, y + 7, PAL["void"])
            if (row * 5 + (x // 14) * 11) % 6 == 0:
                rect(img, x + 1, y + 1, x + 13, y + 6, PAL["slate_dark"])

    # Wooden ceiling & heavy rafters
    rect(img, 0, 0, AW, 14, PAL["wood_dark"])
    for bx in [36, 98, 162, 220]:
        rect(img, bx - 4, 0, bx + 4, 14, PAL["wood_mid"])
    rect(img, 0, 12, AW, 17, PAL["wood_mid"])
    hline(img, 0, AW, 12, PAL["wood_warm"])
    hline(img, 0, AW, 17, PAL["void"])

    # Perspective wooden plank floor (y=88..144)
    rect(img, 0, 88, AW, AH, PAL["wood_dark"])
    for y in range(88, AH, 8):
        hline(img, 0, AW, y, PAL["wood_void"])
        hline(img, 0, AW, y + 1, PAL["wood_mid"])
    for x in range(16, AW, 32):
        vline(img, x, 88, AH, PAL["wood_void"])

    # Left open entrance doorway (x=6..36, y=38..108) showing night sky outside
    rect(img, 4, 34, 38, 110, PAL["wood_void"])
    rect(img, 6, 36, 36, 108, PAL["void"])
    rect(img, 7, 37, 35, 106, PAL["navy_deep"])
    # Open heavy oak door swung inward (x=36..54)
    rect(img, 36, 36, 54, 108, PAL["wood_mid"])
    rect(img, 36, 36, 54, 38, PAL["wood_void"])
    vline(img, 36, 36, 108, PAL["wood_void"])
    vline(img, 53, 36, 108, PAL["wood_void"])
    rect(img, 37, 50, 52, 54, PAL["steel_dark"])
    rect(img, 37, 86, 52, 90, PAL["steel_dark"])

    # Roaring stone fireplace (left-center x=58..92, y=17..92)
    rect(img, 62, 17, 88, 52, PAL["slate_mid"])
    rect(img, 58, 52, 92, 92, PAL["slate_mid"])
    for fy in range(22, 90, 8):
        hline(img, 60, 90, fy, PAL["void"])
    # Mantelpiece
    rect(img, 56, 50, 94, 54, PAL["wood_warm"])
    hline(img, 56, 94, 54, PAL["void"])
    # Hearth opening (dark firebox — flames drawn on emissive layer!)
    ellipse(img, 75, 76, 12, 14, PAL["void"])
    rect(img, 63, 76, 87, 92, PAL["void"])
    # Logs
    rect(img, 67, 85, 83, 89, PAL["wood_mid"])

    # Long wooden bar counter (center-back x=104..196, y=64..90)
    # Back shelves with barrels & bottles behind bar
    rect(img, 108, 40, 192, 43, PAL["wood_mid"])
    for bx in [116, 124, 176, 184]:
        rect(img, bx, 32, bx + 4, 40, PAL["green_dark"] if bx % 2 == 0 else PAL["burg_mid"])
    # Bar barrels on left
    rect(img, 112, 50, 130, 64, PAL["wood_warm"])
    hline(img, 112, 130, 54, PAL["steel_dark"])
    hline(img, 112, 130, 60, PAL["steel_dark"])
    # Front bar counter
    rect(img, 104, 64, 198, 90, PAL["wood_mid"])
    rect(img, 102, 62, 200, 66, PAL["wood_warm"])
    hline(img, 102, 200, 62, PAL["wood_light"])
    hline(img, 102, 200, 66, PAL["wood_void"])
    for x in range(110, 196, 12):
        vline(img, x, 66, 90, PAL["wood_dark"])
    # Bar stools
    for sx in [116, 134, 152, 170, 186]:
        rect(img, sx - 4, 82, sx + 5, 85, PAL["wood_warm"])
        rect(img, sx - 3, 85, sx - 1, 95, PAL["wood_dark"])
        rect(img, sx + 2, 85, sx + 4, 95, PAL["wood_dark"])

    # Far right stone alcove for the cursed cellar door (x=212..246, y=38..94)
    ellipse(img, 229, 58, 19, 18, PAL["slate_mid"])
    rect(img, 210, 58, 248, 94, PAL["slate_mid"])
    for cy in [48, 60, 72, 84]:
        hline(img, 210, 248, cy, PAL["void"])

    return upscale_2x(img)


def s3_layer1_cellar_door():
    """Iron-bound wooden cellar door on far right wall (separate layer so it can open later!)."""
    img = new_canvas(AW, AH)
    ellipse(img, 229, 58, 13, 12, PAL["wood_dark"])
    rect(img, 216, 58, 242, 92, PAL["wood_dark"])
    for dx in [222, 229, 236]:
        vline(img, dx, 48, 92, PAL["wood_void"])
    # Heavy iron bands & ring pull
    rect(img, 216, 62, 242, 66, PAL["steel_dark"])
    rect(img, 216, 80, 242, 84, PAL["steel_dark"])
    rect(img, 234, 71, 238, 76, PAL["steel_mid"])
    rect(img, 235, 72, 237, 75, PAL["wood_dark"])
    return upscale_2x(img)


def s3_layer1b_rune_emissive():
    """Glowing violet rune carved onto the cellar door (emissive layer!)."""
    img = new_canvas(AW, AH)
    cx, cy = 228, 72
    # Crisp arcane rune symbol
    vline(img, cx, cy - 6, cy + 7, XPAL["violet_mid"])
    line(img, cx, cy - 5, cx + 4, cy - 1, XPAL["violet_hi"], 1)
    line(img, cx + 4, cy - 1, cx - 3, cy + 3, XPAL["violet_hi"], 1)
    line(img, cx - 3, cy + 3, cx + 3, cy + 6, XPAL["violet_mid"], 1)
    px(img, cx, cy, PAL["bone"])
    return upscale_2x(img)


def s3_layer2_innkeeper(wipe=0):
    """Tall gaunt hooded Innkeeper behind the bar wiping a mug + separate emissive eyes."""
    img = new_canvas(AW, AH)
    eyes = new_canvas(AW, AH)
    cx, cy = 158, 44
    # Tall shrouded shoulders & robes behind counter (y=42..64)
    ellipse(img, cx, 58, 14, 12, PAL["void"])
    ellipse(img, cx, 56, 12, 10, PAL["slate_dark"])
    # Deep hood silhouette
    ellipse(img, cx, cy, 9, 10, PAL["void"])
    ellipse(img, cx, cy - 1, 7, 8, PAL["slate_dark"])
    ellipse(img, cx, cy + 1, 5.5, 6.5, PAL["void"])  # pitch black face interior
    # Pale hands wiping a cloth/mug
    wx = wipe
    rect(img, cx - 5 + wx, 55, cx + 3 + wx, 61, PAL["bone"])
    rect(img, cx - 7, 56, cx - 3, 60, PAL["skin_shadow"])
    rect(img, cx + 2, 56, cx + 6, 60, PAL["skin_shadow"])

    # Clip cleanly at bar counter top (y=62) so Innkeeper stands BEHIND the bar!
    img[62:, :, :] = 0

    # Emissive tiny pale glowing eyes peeking from under hood!
    px(eyes, cx - 2, cy, PAL["gold_bright"])
    px(eyes, cx + 2, cy, PAL["gold_bright"])
    return upscale_2x(img), upscale_2x(eyes)


def s3_layer3_patrons(coin_frame=0):
    """Future campaign rivals sitting at tables: Bard flipping coin, Hunter + Hound, Cloaked Mage."""
    img = new_canvas(AW, AH)

    # --- TABLE 1 (center-left x=82..130, y=92..114): Bard & Hunter + Hound ---
    # Bard (left, red vest, feathered hat, flipping a gold coin!)
    bx, by = 92, 86
    rect(img, bx - 5, by - 2, bx + 6, by + 10, PAL["burg_mid"])
    ellipse(img, bx, by - 7, 4.5, 4.5, PAL["skin_mid"])
    rect(img, bx - 6, by - 12, bx + 7, by - 9, PAL["wood_dark"])  # brimmed hat
    line(img, bx + 4, by - 12, bx + 9, by - 16, PAL["bone"], 1)  # feather!
    # Coin flipping in air above hand
    cy_coin = by - 11 - [0, 4, 6, 4][coin_frame % 4]
    rect(img, bx - 9, cy_coin, bx - 7, cy_coin + 2, PAL["gold_bright"])

    # Hunter (right of table 1, green cloak)
    hx, hy = 122, 88
    rect(img, hx - 5, hy - 2, hx + 6, hy + 12, PAL["green_dark"])
    ellipse(img, hx, hy - 7, 4.5, 4.5, PAL["skin_mid"])
    ellipse(img, hx, hy - 10, 5, 3, PAL["beard_dark"])

    # Table 1 wooden top & green cloth runner
    rect(img, 84, 94, 130, 108, PAL["wood_warm"])
    rect(img, 84, 94, 130, 96, PAL["wood_light"])
    rect(img, 96, 94, 118, 108, PAL["green_mid"])
    rect(img, 86, 108, 90, 118, PAL["wood_dark"])
    rect(img, 124, 108, 128, 118, PAL["wood_dark"])
    # Mugs on table 1
    rect(img, 98, 89, 102, 95, PAL["wood_light"])
    rect(img, 112, 90, 116, 96, PAL["wood_light"])

    # Dark Bloodhound lying peacefully on floor in front of Table 1 (x=104..126, y=116..126)
    ellipse(img, 115, 122, 10, 4, PAL["void"])
    ellipse(img, 115, 121, 8, 3, PAL["slate_dark"])
    ellipse(img, 107, 119, 4, 3, PAL["slate_dark"])
    px(img, 105, 118, PAL["gold_mid"])  # alert dog eye

    # --- TABLE 2 (foreground-right x=156..210, y=108..134): Cloaked Mage with staff ---
    mx, my = 166, 102
    ellipse(img, mx, my + 8, 9, 12, XPAL["cloak_dark"])
    ellipse(img, mx, my - 4, 6.5, 7, XPAL["cloak_dark"])
    ellipse(img, mx, my - 4, 5, 5.5, XPAL["cloak_mid"])
    rect(img, mx - 3, my - 5, mx + 2, my - 1, PAL["void"])  # shadowed face
    # Wooden staff with warm crystal orb
    vline(img, mx + 9, my - 14, my + 16, PAL["wood_warm"])
    ellipse(img, mx + 9, my - 16, 2.5, 2.5, PAL["gold_bright"])

    # Table 2 top & green cloth
    rect(img, 158, 112, 208, 128, PAL["wood_warm"])
    rect(img, 170, 112, 196, 128, PAL["green_mid"])
    rect(img, 162, 128, 166, 140, PAL["wood_dark"])
    rect(img, 200, 128, 204, 140, PAL["wood_dark"])
    rect(img, 186, 106, 191, 113, PAL["wood_light"])
    hline(img, 186, 191, 105, PAL["wax_light"])

    return upscale_2x(img)


def s3_layer4_entrants(step=0):
    """Non-Santa Mentor striding cheerfully through open door with arms spread wide + hooded player behind."""
    img = new_canvas(AW, AH)
    bob = 1 if step % 2 == 1 else 0
    # Player stepping in doorway (x=22, y=104)
    px0, py0 = 22, 104
    rect(img, px0 - 5, py0 - 18, px0 + 5, py0 - 2, XPAL["cloak_dark"])
    rect(img, px0 - 4, py0 - 17, px0 + 4, py0 - 3, XPAL["cloak_mid"])
    ellipse(img, px0, py0 - 23, 5, 5, XPAL["cloak_dark"])
    rect(img, px0 + 1, py0 - 24, px0 + 4, py0 - 20, PAL["skin_mid"])
    rect(img, px0 - 3, py0 - 2, px0 - 1, py0 + 6, PAL["wood_dark"])
    rect(img, px0 + 1, py0 - 2, px0 + 3, py0 + 6, PAL["wood_dark"])

    # Non-Santa Mentor striding in with open arms! (x=52, y=112)
    mx, my = 52 + step * 2, 112 + bob
    ellipse(img, mx, 118, 13, 3, (16, 19, 28, 125))
    # Boots
    rect(img, mx - 6, my - 2, mx - 2, my + 7, PAL["wood_void"])
    rect(img, mx + 2, my - 2, mx + 6, my + 7, PAL["wood_dark"])
    # Open arms welcoming the tavern!
    line(img, mx - 18, my - 19, mx - 6, my - 16, PAL["coat_mid"], 4)
    line(img, mx + 6, my - 16, mx + 18, my - 19, PAL["coat_mid"], 4)
    ellipse(img, mx - 20, my - 18, 3, 2.5, PAL["skin_mid"])
    ellipse(img, mx + 20, my - 18, 3, 2.5, PAL["skin_mid"])
    # Bulky bear-fur coat + green vest
    ellipse(img, mx, my - 11, 11, 12, PAL["coat_dark"])
    ellipse(img, mx, my - 12, 9, 10, PAL["coat_mid"])
    rect(img, mx - 3, my - 18, mx + 3, my - 4, PAL["green_dark"])
    ellipse(img, mx, my - 21, 9, 4, PAL["fur_mid"])
    # Head (brown hair, brown beard, big grin!)
    ellipse(img, mx, my - 27, 6, 6, PAL["skin_mid"])
    ellipse(img, mx, my - 24, 6, 4.5, PAL["beard_mid"])
    ellipse(img, mx, my - 31, 6, 3, PAL["beard_dark"])
    hline(img, mx - 2, mx + 3, my - 25, PAL["bone"])

    return upscale_2x(img)


def s3_fireplace_flame(f=0):
    img = new_canvas(AW, AH)
    cx, wy = 75, 84
    sway = [-1, 0, 1][f % 3]
    ellipse(img, cx, wy - 6, 8, 9, PAL["flame_out"])
    ellipse(img, cx + sway, wy - 11, 4, 6, PAL["flame_out"])
    ellipse(img, cx, wy - 5, 5, 6, PAL["flame_mid"])
    ellipse(img, cx, wy - 3, 3, 3.5, PAL["flame_core"])
    return upscale_2x(img)


def s3_apply_lighting(comp, fire_img, rune_img, eyes_img, frame_idx):
    h, w, _ = comp.shape
    base = comp[..., :3].astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    qx, qy = (xx // 2) * 2, (yy // 2) * 2

    ambient = np.array([0.34, 0.34, 0.44], dtype=np.float32)
    flick = math.sin(frame_idx * 1.8) * 14.0

    # Warm fireplace light (left-center x=150, y=164)
    fd = np.sqrt((qx - 150.0) ** 2 + (qy - 164.0) ** 2)
    fb = bayer_quant(np.clip(1.0 - fd / (220.0 + flick), 0.0, 1.0) ** 1.25, 8.0, yy, xx)

    # Mage staff tiny warm lantern light (x=350, y=172)
    md = np.sqrt((qx - 350.0) ** 2 + (qy - 172.0) ** 2)
    mb = bayer_quant(np.clip(1.0 - md / 90.0, 0.0, 1.0) ** 1.3, 5.0, yy, xx)

    # Eerie pulsing violet cellar rune glow (far right x=456, y=144)
    pulse = 0.8 + 0.3 * math.sin(frame_idx * 0.7)
    rd = np.sqrt((qx - 456.0) ** 2 + (qy - 144.0) ** 2)
    rb = bayer_quant(np.clip(1.0 - rd / (105.0 * pulse), 0.0, 1.0) ** 1.3, 6.0, yy, xx)

    light_map = (
        ambient
        + fb[..., None] * np.array([1.15, 0.82, 0.42], dtype=np.float32)
        + mb[..., None] * np.array([0.65, 0.50, 0.25], dtype=np.float32)
        + rb[..., None] * np.array([0.55, 0.22, 0.95], dtype=np.float32)
    )

    lit = np.clip(base * light_map, 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(lit * 255.0).astype(np.uint8)
    out[..., 3] = 255

    # Emissive layers on top: fireplace flame, violet rune, and Innkeeper's glowing eyes (glinting!)
    out = alpha_over(out, fire_img)
    out = alpha_over(out, rune_img)
    if frame_idx >= 6:  # Innkeeper's eyes glint open after you enter!
        out = alpha_over(out, eyes_img)
    return out


# =========================================================================
# SHOT 4: THE CELLAR OMEN & SLIDING MUG (512x288)
# =========================================================================
def s4_layer0_cellar_hall():
    img = new_canvas(AW, AH)
    # Stone basement hall & archway on the left
    rect(img, 0, 0, AW, AH, PAL["navy_deep"])
    for row, y in enumerate(range(12, 112, 8)):
        off = (row % 2) * 8
        hline(img, 0, AW, y, PAL["void"])
        for x in range(-off, AW, 16):
            vline(img, x, y, y + 8, PAL["void"])
            if (row * 5 + (x // 16) * 7) % 5 == 0:
                rect(img, x + 1, y + 1, x + 15, y + 7, PAL["slate_dark"])
    # Ceiling timber beams
    rect(img, 0, 0, AW, 14, PAL["wood_dark"])
    rect(img, 0, 12, AW, 17, PAL["wood_mid"])
    # Stone tile floor on left
    rect(img, 0, 102, AW, AH, PAL["slate_dark"])
    for fy in [110, 120, 132]:
        hline(img, 0, AW, fy, PAL["void"])
    for fx in range(12, 140, 22):
        vline(img, fx, 102, AH, PAL["void"])

    # Heavy stone archway for the open cellar gate (left-center x=34..86, y=28..102)
    ellipse(img, 60, 56, 30, 28, PAL["slate_mid"])
    rect(img, 30, 56, 90, 102, PAL["slate_mid"])
    # Inner glowing/dark cellar opening (base violet-teal tinted void; engine amplifies light!)
    ellipse(img, 60, 56, 22, 20, XPAL["violet_dark"])
    rect(img, 38, 56, 82, 102, XPAL["violet_dark"])
    # Iron portcullis teeth at top of arch
    hline(img, 42, 78, 46, PAL["void"])
    for bx in range(44, 78, 5):
        vline(img, bx, 38, 53, PAL["void"])

    # Heavy iron-bound wooden cellar door swung wide open to the right of arch (x=82..106)
    rect(img, 82, 38, 106, 102, PAL["wood_mid"])
    vline(img, 82, 38, 102, PAL["wood_void"])
    vline(img, 105, 38, 102, PAL["wood_void"])
    for dx in [90, 98]:
        vline(img, dx, 38, 102, PAL["wood_dark"])
    rect(img, 82, 50, 106, 55, PAL["steel_dark"])
    rect(img, 82, 82, 106, 87, PAL["steel_dark"])

    # Scorched broken minesweeper table on far bottom-left (x=0..56, y=96..136)
    rect(img, 0, 98, 52, 114, PAL["wood_warm"])
    rect(img, 0, 114, 52, 118, PAL["wood_dark"])
    rect(img, 38, 118, 44, 140, PAL["wood_dark"])
    # Charred blast crater on table surface!
    ellipse(img, 24, 105, 11, 5, PAL["void"])
    ellipse(img, 24, 105, 7, 3, PAL["wood_void"])

    # Right tavern pillar framing the Mentor's table booth
    rect(img, 214, 12, 228, 118, PAL["wood_mid"])
    vline(img, 214, 12, 118, PAL["wood_void"])
    vline(img, 215, 12, 118, PAL["wood_warm"])

    return upscale_2x(img)


def s4_layer1_knight_escort(walk_shift=0):
    """Slumped defeated knight with broken shield escorted by 2 tall dark hooded figures into the cellar."""
    img = new_canvas(AW, AH)
    cx = 60
    cy = 84 - walk_shift  # walking deeper into cellar arch!
    # Two tall hooded escorts flanking him
    for dx in [-14, 14]:
        ex = cx + dx
        ellipse(img, ex, cy - 16, 6, 7, PAL["void"])
        rect(img, ex - 7, cy - 12, ex + 7, cy + 16, PAL["void"])
        vline(img, ex - 5 if dx < 0 else ex + 4, cy - 10, cy + 14, PAL["slate_dark"])
    # Slumped armored knight in center
    # Legs
    rect(img, cx - 5, cy + 4, cx - 1, cy + 16, PAL["steel_dark"])
    rect(img, cx + 1, cy + 4, cx + 5, cy + 16, PAL["steel_dark"])
    # Torso plate
    rect(img, cx - 6, cy - 8, cx + 7, cy + 6, PAL["steel_mid"])
    rect(img, cx - 4, cy - 6, cx + 4, cy + 4, PAL["steel_light"])
    # Drooped helmeted head
    ellipse(img, cx, cy - 13, 4.5, 5, PAL["steel_light"])
    hline(img, cx - 3, cx + 3, cy - 13, PAL["void"])  # visor slit
    # Cracked wooden shield hanging from arm
    ellipse(img, cx + 8, cy + 2, 5, 7, PAL["wood_warm"])
    ellipse(img, cx + 8, cy + 2, 3.5, 5.5, PAL["wood_mid"])
    line(img, cx + 6, cy - 2, cx + 10, cy + 6, PAL["void"], 1)  # crack

    return upscale_2x(img)


def s4_layer2_mentor_fg(mood="nervous"):
    """Close-up of non-Santa Mentor on right: transitions from nervous sweating glance -> forced wide grin!"""
    img = new_canvas(AW, AH)
    cx, cy = 186, 60

    # Bulky bear-fur coat shoulders (lower body hidden behind foreground table y=106+)
    ellipse(img, cx, 108, 56, 36, PAL["coat_dark"])
    ellipse(img, cx, 106, 50, 32, PAL["coat_mid"])
    rect(img, cx - 10, 82, cx + 10, 120, PAL["green_dark"])
    # Bear-fur collar
    ellipse(img, cx - 18, 84, 14, 14, PAL["fur_shadow"])
    ellipse(img, cx + 18, 84, 14, 14, PAL["fur_shadow"])
    ellipse(img, cx - 16, 82, 11, 11, PAL["fur_mid"])
    ellipse(img, cx + 16, 82, 11, 11, PAL["fur_mid"])

    # Large expressive close-up head (0% Santa: chestnut tousled hair, scar, gold earring!)
    ellipse(img, cx, cy + 2, 18, 19, PAL["skin_shadow"])
    ellipse(img, cx, cy + 1, 16, 17, PAL["skin_mid"])
    rect(img, cx - 12, cy + 3, cx - 7, cy + 7, PAL["cheek"])
    rect(img, cx + 7, cy + 3, cx + 12, cy + 7, PAL["cheek"])
    # Hair & earring
    ellipse(img, cx, cy - 13, 19, 9, PAL["beard_dark"])
    ellipse(img, cx - 2, cy - 15, 15, 6, PAL["beard_mid"])
    rect(img, cx + 17, cy + 3, cx + 19, cy + 6, PAL["gold_bright"])
    # Bushy brown beard
    ellipse(img, cx, cy + 16, 18, 12, PAL["beard_dark"])
    ellipse(img, cx, cy + 15, 15, 9, PAL["beard_mid"])
    # Nose
    rect(img, cx - 2, cy + 1, cx + 3, cy + 6, PAL["cheek"])
    rect(img, cx - 1, cy + 1, cx + 2, cy + 4, PAL["skin_light"])

    if mood == "nervous":
        # Worried angled eyebrows + eyes darting left toward cellar door!
        line(img, cx - 11, cy - 5, cx - 4, cy - 7, PAL["beard_dark"], 2)
        line(img, cx + 4, cy - 7, cx + 11, cy - 5, PAL["beard_dark"], 2)
        for ex in [cx - 9, cx + 4]:
            rect(img, ex, cy - 3, ex + 5, cy + 1, PAL["bone"])
            rect(img, ex, cy - 3, ex + 2, cy + 1, PAL["void"])  # pupils left!
        # Tight nervous grimace
        hline(img, cx - 6, cx + 6, cy + 10, PAL["wood_void"])
        # Bright blue pixel sweat-drop on right temple!
        rect(img, cx + 12, cy - 4, cx + 14, cy, PAL["moon_bright"])
        px(img, cx + 13, cy - 5, PAL["bone"])
    else:
        # Forced huge jovial distracting grin (still 1 tiny sweat-drop!)
        rect(img, cx - 11, cy - 6, cx - 4, cy - 4, PAL["beard_dark"])
        rect(img, cx + 4, cy - 6, cx + 11, cy - 4, PAL["beard_dark"])
        for ex in [cx - 9, cx + 4]:
            rect(img, ex, cy - 3, ex + 5, cy + 1, PAL["bone"])
            rect(img, ex + 1, cy - 3, ex + 3, cy + 1, PAL["void"])
        # Big bright toothy grin!
        rect(img, cx - 8, cy + 8, cx + 8, cy + 13, PAL["wood_void"])
        rect(img, cx - 7, cy + 9, cx + 7, cy + 12, PAL["bone"])
        # Tiny lingering sweat drop
        rect(img, cx + 12, cy - 2, cx + 14, cy + 1, PAL["moon_bright"])

    return upscale_2x(img)


def s4_layer3_table_candle_mug(mug_dx=0):
    """Foreground table corner on right + unlit candle + sliding wooden ale mug!"""
    img = new_canvas(AW, AH)
    # Angled wooden table surface in bottom-right foreground (x=104..256, y=106..144)
    rect(img, 102, 106, AW, AH, PAL["wood_mid"])
    hline(img, 102, AW, 106, PAL["wood_void"])
    hline(img, 102, AW, 107, PAL["wood_light"])
    vline(img, 102, 106, AH, PAL["wood_void"])
    for py in [118, 131]:
        hline(img, 103, AW, py, PAL["wood_dark"])
        hline(img, 103, AW, py + 1, PAL["wood_warm"])

    # Unlit brass candle on far right of table (x=230, y=118)
    cx, by = 230, 120
    ellipse(img, cx, by, 8, 2.5, PAL["gold_mid"])
    rect(img, cx - 2, by - 16, cx + 3, by - 1, PAL["wax_mid"])
    vline(img, cx - 1, by - 15, by - 2, PAL["wax_light"])
    vline(img, cx, by - 19, by - 16, PAL["void"])

    # Movable foaming wooden ale mug sliding left-forward across table!
    mx = 178 - mug_dx
    my = 126 + mug_dx // 3
    ellipse(img, mx, my + 2, 12, 3, (16, 19, 28, 120))
    # Mentor's hand pushing the mug!
    ellipse(img, mx + 12, my - 8, 8, 6, PAL["skin_mid"])
    # Mug body
    rect(img, mx - 10, my - 22, mx + 11, my + 1, PAL["wood_dark"])
    rect(img, mx - 9, my - 22, mx + 10, my, PAL["wood_mid"])
    for sx in [mx - 5, mx, mx + 5]:
        vline(img, sx, my - 21, my, PAL["wood_dark"])
    rect(img, mx - 10, my - 17, mx + 11, my - 14, PAL["steel_mid"])
    rect(img, mx - 10, my - 6, mx + 11, my - 3, PAL["steel_mid"])
    # Creamy foam spilling over rim
    ellipse(img, mx, my - 23, 10, 3.5, PAL["wax_light"])
    rect(img, mx - 5, my - 22, mx - 1, my - 14, PAL["wax_light"])

    return upscale_2x(img)


def s4_candle_flame(f=0):
    img = new_canvas(AW, AH)
    cx, wy = 230, 100
    sway = [-1, 0, 1][f % 3]
    ellipse(img, cx, wy - 3, 2.6, 4.5, PAL["flame_out"])
    px(img, cx + sway, wy - 9, PAL["flame_mid"])
    ellipse(img, cx, wy - 2, 1.8, 3, PAL["flame_mid"])
    rect(img, cx, wy - 3, cx + 1, wy, PAL["flame_core"])
    return upscale_2x(img)


def s4_apply_split_lighting(comp, flame_img, frame_idx):
    """Dramatic split lighting: eerie violet-emerald cellar spill on left vs warm candlelight on right!"""
    h, w, _ = comp.shape
    base = comp[..., :3].astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    qx, qy = (xx // 2) * 2, (yy // 2) * 2

    ambient = np.array([0.28, 0.28, 0.40], dtype=np.float32)
    flick = math.sin(frame_idx * 1.9) * 10.0

    # Left cellar arcane spill (x=120, y=140)
    cd = np.sqrt((qx - 120.0) ** 2 + ((qy - 140.0) * 0.85) ** 2)
    cb = bayer_quant(np.clip(1.0 - cd / (210.0 + flick * 0.8), 0.0, 1.0) ** 1.25, 8.0, yy, xx)

    # Right warm candle light on Mentor & mug
    wd = np.sqrt((qx - 405.0) ** 2 + (qy - 170.0) ** 2)
    wb = bayer_quant(np.clip(1.0 - wd / (275.0 + flick), 0.0, 1.0) ** 1.25, 8.0, yy, xx)

    light_map = (
        ambient
        + cb[..., None] * np.array([0.78, 0.42, 1.30], dtype=np.float32)
        + wb[..., None] * np.array([1.28, 0.94, 0.54], dtype=np.float32)
    )

    lit = np.clip(base * light_map, 0.0, 1.0)
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(lit * 255.0).astype(np.uint8)
    out[..., 3] = 255
    out = alpha_over(out, flame_img)

    # Rising translucent smoke wisps from scorched table on far bottom-left (x=48, y=206)
    smoke_layer = new_canvas(w, h)
    for k in range(5):
        sy = 200 - ((frame_idx * 5 + k * 14) % 62)
        sx = 48 + int(math.sin(frame_idx * 0.6 + k) * 6)
        ellipse(smoke_layer, sx, sy, 6 + k, 3 + k // 2, (130, 140, 165, 85 - k * 14))
    out = alpha_over(out, smoke_layer)

    return out


def main():
    s3_dir = os.path.join(OUT_DIR, "shot3_interior")
    s4_dir = os.path.join(OUT_DIR, "shot4_cellar")
    for d in [s3_dir, os.path.join(s3_dir, "layers"), os.path.join(s3_dir, "frames"),
              s4_dir, os.path.join(s4_dir, "layers"), os.path.join(s4_dir, "frames")]:
        os.makedirs(d, exist_ok=True)

    # --- SHOT 3 ---
    h_bg = s3_layer0_hall_bg()
    cdoor = s3_layer1_cellar_door()
    rune = s3_layer1b_rune_emissive()
    inn0, eyes = s3_layer2_innkeeper(0)
    inn1, _ = s3_layer2_innkeeper(1)
    pat0 = s3_layer3_patrons(0)
    ent0 = s3_layer4_entrants(0)
    fires = [s3_fireplace_flame(i) for i in range(3)]

    save_png(os.path.join(s3_dir, "layers/00_hall_bg_unlit.png"), h_bg)
    save_png(os.path.join(s3_dir, "layers/01_cellar_door_unlit.png"), cdoor)
    save_png(os.path.join(s3_dir, "layers/01b_rune_emissive.png"), rune)
    save_png(os.path.join(s3_dir, "layers/02_innkeeper_unlit.png"), inn0)
    save_png(os.path.join(s3_dir, "layers/02b_innkeeper_eyes.png"), eyes)
    save_png(os.path.join(s3_dir, "layers/03_patrons_unlit.png"), pat0)
    save_png(os.path.join(s3_dir, "layers/04_entrants_unlit.png"), ent0)

    for f in range(28):
        inn = inn1 if (f // 4) % 2 else inn0
        pat = s3_layer3_patrons(f // 2)
        ent = s3_layer4_entrants(min(f // 4, 4))
        comp = alpha_over(alpha_over(alpha_over(alpha_over(h_bg, cdoor), inn), pat), ent)
        lit = s3_apply_lighting(comp, fires[f % 3], rune, eyes, f)
        save_png(os.path.join(s3_dir, f"frames/frame_{f:02d}.png"), lit)
        if f == 16:
            save_png(os.path.join(s3_dir, "preview_shot3.png"), lit)

    # --- SHOT 4 ---
    c_bg = s4_layer0_cellar_hall()
    kn0 = s4_layer1_knight_escort(0)
    m_nerv = s4_layer2_mentor_fg("nervous")
    m_grin = s4_layer2_mentor_fg("grin")
    tb0 = s4_layer3_table_candle_mug(0)
    tb_slide = s4_layer3_table_candle_mug(16)
    fls = [s4_candle_flame(i) for i in range(3)]

    save_png(os.path.join(s4_dir, "layers/00_cellar_hall_unlit.png"), c_bg)
    save_png(os.path.join(s4_dir, "layers/01_knight_escort_unlit.png"), kn0)
    save_png(os.path.join(s4_dir, "layers/02_mentor_nervous.png"), m_nerv)
    save_png(os.path.join(s4_dir, "layers/02b_mentor_grin.png"), m_grin)
    save_png(os.path.join(s4_dir, "layers/03_table_mug_candle_unlit.png"), tb_slide)

    for f in range(28):
        walk = min(f // 3, 7)
        kn = s4_layer1_knight_escort(walk)
        # First half: Mentor looks nervous & sweats; second half: snaps into forced grin & slides mug!
        if f < 13:
            mentor = m_nerv
            tb = tb0
        else:
            mentor = m_grin
            slide = min((f - 13) * 2, 16)
            tb = s4_layer3_table_candle_mug(slide)
        comp = alpha_over(alpha_over(alpha_over(c_bg, kn), mentor), tb)
        lit = s4_apply_split_lighting(comp, fls[f % 3], f)
        save_png(os.path.join(s4_dir, f"frames/frame_{f:02d}.png"), lit)
        if f == 18:
            save_png(os.path.join(s4_dir, "preview_shot4.png"), lit)

    print("Built Shot 3 & Shot 4 cleanly!")

if __name__ == "__main__":
    main()
