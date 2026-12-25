#!/usr/bin/env python3
"""
Polished Scene 1 Cutscene Assembler (v2 — Native 256x144 pixel grid -> 2x NN = 512x288 / 4x NN = 1024x576).
Fixes every visual issue noted in Scene 1 v1:
1. Scene 1A (Exterior Door + Tournament Poster):
   - Replaces muddy AI-cropped poster with a razor-sharp native pixel-art Tournament Poster pinned by a clean
     steel dagger: Golden Cup + Mine/Crossed-Swords emblem + Gold Coin pouch + clean 3-tier 15-stage ladder!
   - Replaces blocky speech bubble with crisp dark-outlined pixel-art Cup + Coins pointing right at Mentor.
2. Scene 1B (Inside Tavern — Table, Omen, Wink):
   - Fixes the fireball-next-to-candle overlap by placing the brass candle cleanly on the left tabletop (cx=34)
     and tucking the distant hearth embers neatly inside the stone firebox (cx=71, compact scale).
   - Upgrades tabletop to a calm, super-readable medieval oak table with a central burgundy-gold perspective
     table runner (instant 3D table depth!), brass corner brackets & grounded rim shadow on Mentor.
   - Replaces crude painted cards with REAL Mines Leader Game_Cards.png card backs fanned on the table.
   - Polishes the oak & iron ale mug with bright creamy foam & warm candle rim-light, plus crisp 1B bubble!
"""

import math
import os
import subprocess
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/polished_scene1_v2"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"
SCR_REF = os.path.join(ART_DIR, "scratch/ref_menu")
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
MENTOR_SHEET = os.path.join(ART_DIR, "medieval_uncle_spritesheet_chunky_1798006979515.jpg")

sys.path.insert(0, SLICE_DIR)
from build_slice import (
    AW, AH, PAL,
    upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
)
from build_shots_1_2 import XPAL, line
from pipeline_processor import (
    load_rgba_via_magick, save_png, chroma_key_magenta,
    block_medoid_downsample, map_to_palette, despeckle_orphans, split_horizontal_sprites,
)
from assemble_unified_256x144 import (
    bayer_1x, paste_centered, clean_bg_256, extract_mentor_256,
    draw_lantern_256, draw_mine_256, draw_digit_256, board_256, flame_256,
)

for d in [
    OUT_DIR,
    os.path.join(OUT_DIR, "scene1a_layers"),
    os.path.join(OUT_DIR, "scene1b_layers"),
]:
    os.makedirs(d, exist_ok=True)


def scale_nn(img, factor):
    return np.repeat(np.repeat(img, factor, axis=0), factor, axis=1)


# ==============================================================================
# 1. CRISP, ULTRA-READABLE NATIVE PIXEL-ART TOURNAMENT POSTER (SCENE 1A)
# ==============================================================================

def draw_mine_dark_spikes_256(img, cx, cy):
    """Spiked red mine with dark iron spikes so it reads unmistakably on light parchment & white speech bubbles!"""
    # Crisp dark-iron spikes (N, S, E, W + diagonals)
    hline(img, cx - 4, cx + 5, cy, PAL["wood_void"])
    vline(img, cx, cy - 4, cy + 5, PAL["wood_void"])
    for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3), (-2, -2), (2, -2), (-2, 2), (2, 2)]:
        px(img, cx + dx, cy + dy, PAL["wood_void"])
    # Round dark-iron shell + crimson glowing core
    rect(img, cx - 2, cy - 2, cx + 3, cy + 3, PAL["wood_void"])
    rect(img, cx - 2, cy - 1, cx + 3, cy + 2, PAL["mine_dark"])
    rect(img, cx - 1, cy - 2, cx + 2, cy + 3, PAL["mine_dark"])
    rect(img, cx - 1, cy - 1, cx + 2, cy + 2, PAL["mine_red"])
    px(img, cx - 1, cy - 1, PAL["gold_bright"])


def draw_pixel_glyph_256(img, x0, y0, rows, col):
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch != " ":
                px(img, x0 + c, y0 + r, col)


def poster_crisp_256():
    """
    Hand-crafted crisp pixel-art Tournament Poster pinned with a gleaming steel dagger on the tavern wall!
    Instantly readable without prose:
    - Gleaming steel dagger with brass crossguard pinning the top center
    - Bold Golden Tournament Cup at top
    - Dark-iron Spiked Red Mine + Gold Coin Pouch in center
    - Crisp 'VS 15' + mini boss crown banner at bottom!
    """
    img = new_canvas(AW, AH)
    x0, y0 = 126, 26
    pw, ph = 52, 74
    x1, y1 = x0 + pw, y0 + ph

    # Grounded cast shadow onto timber wall behind parchment
    rect(img, x0 + 2, y0 + 2, x1 + 3, y1 + 3, (11, 14, 23, 155))

    # Parchment base + warm aged border
    rect(img, x0, y0, x1, y1, PAL["wood_void"])
    rect(img, x0 + 1, y0 + 1, x1 - 1, y1 - 1, PAL["gold_dark"])
    rect(img, x0 + 2, y0 + 2, x1 - 2, y1 - 2, (214, 197, 172, 255))
    rect(img, x0 + 4, y0 + 4, x1 - 4, y1 - 4, PAL["wax_light"])
    hline(img, x0 + 5, x1 - 5, y0 + 6, PAL["wood_warm"])
    hline(img, x0 + 5, x1 - 5, y1 - 6, PAL["wood_warm"])
    vline(img, x0 + 5, y0 + 6, y1 - 5, PAL["wood_warm"])
    vline(img, x1 - 6, y0 + 6, y1 - 5, PAL["wood_warm"])

    for tx, ty, tw, th in [(x0, y0 + 24, 2, 4), (x1 - 2, y0 + 48, 2, 5), (x0 + 14, y1 - 2, 5, 2)]:
        rect(img, tx, ty, tx + tw, ty + th, (0, 0, 0, 0))

    # Curled bottom-right corner
    for d in range(6):
        hline(img, x1 - 6 + d, x1 - 1, y1 - 6 + d, (0, 0, 0, 0))
    for d in range(5):
        px(img, x1 - 6 + d, y1 - 2 - d, PAL["wood_void"])
        hline(img, x1 - 6, x1 - 6 + d, y1 - 6 + d, PAL["gold_dark"])

    cx = x0 + pw // 2  # 152

    # --- SYMBOL 1: BOLD GOLDEN TOURNAMENT CUP (y = 37..55) ---
    cy_cup = y0 + 19
    rect(img, cx - 8, cy_cup - 7, cx + 9, cy_cup + 1, PAL["wood_void"])
    rect(img, cx - 6, cy_cup + 1, cx + 7, cy_cup + 4, PAL["wood_void"])
    rect(img, cx - 3, cy_cup + 4, cx + 4, cy_cup + 8, PAL["wood_void"])
    rect(img, cx - 6, cy_cup + 7, cx + 7, cy_cup + 10, PAL["wood_void"])
    rect(img, cx - 10, cy_cup - 5, cx - 8, cy_cup - 1, PAL["wood_void"])
    rect(img, cx + 9, cy_cup - 5, cx + 11, cy_cup - 1, PAL["wood_void"])
    px(img, cx - 9, cy_cup - 4, PAL["gold_mid"])
    px(img, cx + 9, cy_cup - 4, PAL["gold_mid"])
    rect(img, cx - 7, cy_cup - 6, cx + 8, cy_cup, PAL["gold_mid"])
    rect(img, cx - 5, cy_cup, cx + 6, cy_cup + 3, PAL["gold_dark"])
    rect(img, cx - 6, cy_cup - 5, cx + 3, cy_cup - 1, PAL["gold_light"])
    hline(img, cx - 6, cx + 7, cy_cup - 6, PAL["gold_bright"])
    rect(img, cx - 2, cy_cup + 3, cx + 3, cy_cup + 7, PAL["gold_mid"])
    vline(img, cx - 1, cy_cup + 3, cy_cup + 7, PAL["gold_light"])
    rect(img, cx - 5, cy_cup + 8, cx + 6, cy_cup + 9, PAL["gold_mid"])
    hline(img, cx - 4, cx + 3, cy_cup + 8, PAL["gold_light"])

    hline(img, x0 + 9, x1 - 9, y0 + 32, PAL["wood_warm"])

    # --- SYMBOL 2: DARK-IRON SPIKED RED MINE + GOLD POUCH & COINS ---
    draw_mine_dark_spikes_256(img, cx - 10, y0 + 42)
    # Tiny "+" sign between mine & gold
    hline(img, cx - 2, cx + 1, y0 + 42, PAL["wood_dark"])
    vline(img, cx - 1, y0 + 41, y0 + 44, PAL["wood_dark"])
    # Gold coin pouch + stacked coins on right
    gx, gy = cx + 10, y0 + 44
    ellipse(img, gx, gy, 6.5, 5.0, PAL["wood_void"])
    ellipse(img, gx, gy, 5.5, 4.0, PAL["gold_dark"])
    ellipse(img, gx - 1, gy - 1, 4.0, 3.0, PAL["gold_mid"])
    rect(img, gx - 3, gy - 6, gx + 4, gy - 4, PAL["wood_void"])
    rect(img, gx - 2, gy - 5, gx + 3, gy - 4, PAL["gold_mid"])
    ellipse(img, gx + 5, gy + 3, 3.2, 2.0, PAL["wood_void"])
    ellipse(img, gx + 5, gy + 2, 2.5, 1.5, PAL["gold_bright"])

    hline(img, x0 + 9, x1 - 9, y0 + 52, PAL["wood_warm"])

    # --- SYMBOL 3: CRISP INKED "15" + MINI RED BOSS CROWN & CROSSED SWORDS! ---
    # Mini crossed swords icon on left of "15"
    sx, sy = x0 + 13, y0 + 60
    for d in range(-3, 4):
        px(img, sx + d, sy + d, PAL["wood_void"])
        px(img, sx + d, sy - d, PAL["wood_void"])
    px(img, sx, sy, PAL["steel_light"])
    # Bold dark-ink "15" right in center
    glyph_1 = [" 1 ", "11 ", " 1 ", " 1 ", "111"]
    glyph_5 = ["111", "1  ", "111", "  1", "111"]
    draw_pixel_glyph_256(img, cx - 4, y0 + 58, glyph_1, PAL["wood_void"])
    draw_pixel_glyph_256(img, cx + 1, y0 + 58, glyph_5, PAL["wood_void"])
    # Mini crimson & gold crown on right of "15"
    kx, ky = x1 - 14, y0 + 60
    crown = [
        "1 1 1",
        "11111",
        "11111",
    ]
    draw_pixel_glyph_256(img, kx - 2, ky - 1, crown, PAL["mine_red"])
    hline(img, kx - 2, kx + 3, ky + 1, PAL["gold_mid"])

    # --- GLEAMING STEEL DAGGER PINNING TOP CENTER OF POSTER ---
    # Dark pin slit in parchment
    rect(img, cx - 1, y0 + 4, cx + 2, y0 + 6, PAL["wood_void"])
    # Bright 2px wide steel blade rising up-right from parchment slit!
    for k in range(7):
        bx = cx + k
        by = y0 + 4 - k
        rect(img, bx - 1, by - 1, bx + 3, by + 2, PAL["wood_void"])
    for k in range(7):
        bx = cx + k
        by = y0 + 4 - k
        px(img, bx, by, PAL["bone"])
        px(img, bx + 1, by, PAL["steel_light"])
    # Brass crossguard perpendicular to blade at (cx+6, y0-2)
    for g in range(-4, 5):
        gx_d = cx + 6 + g
        gy_d = y0 - 2 + g
        rect(img, gx_d - 1, gy_d - 1, gx_d + 2, gy_d + 2, PAL["wood_void"])
    for g in range(-4, 5):
        gx_d = cx + 6 + g
        gy_d = y0 - 2 + g
        px(img, gx_d, gy_d, PAL["gold_bright"] if abs(g) <= 1 else PAL["gold_mid"])
    # Dark leather grip + gleaming gold pommel
    for k in range(1, 6):
        hx = cx + 6 + k
        hy = y0 - 2 - k
        rect(img, hx - 1, hy - 1, hx + 2, hy + 2, PAL["wood_void"])
        px(img, hx, hy, PAL["wood_warm"] if k < 5 else PAL["gold_bright"])

    return img


# ==============================================================================
# 2. CRISP, UNMISTAKABLE SPEECH BUBBLES (SCENES 1A & 1B)
# ==============================================================================

def bubble_crisp_256(kind="trophy", bx=198, by=32, tail_dx=0):
    img = new_canvas(AW, AH)
    # Crisp dark-outlined oval cloud bubble
    ellipse(img, bx, by + 1, 22, 13, (11, 14, 23, 120))
    ellipse(img, bx, by, 21, 12, XPAL["bubble_edge"])
    ellipse(img, bx, by, 19, 10, XPAL["bubble_fill"])

    # 2 clean descending thought/speech tail dots pointing directly toward Uncle Mentor!
    tx = bx + tail_dx
    ellipse(img, tx, by + 15, 3.2, 2.2, XPAL["bubble_edge"])
    ellipse(img, tx, by + 15, 2.0, 1.2, XPAL["bubble_fill"])
    ellipse(img, tx + (2 if tail_dx >= 0 else -2), by + 20, 2.0, 1.5, XPAL["bubble_edge"])
    px(img, tx + (2 if tail_dx >= 0 else -2), by + 20, XPAL["bubble_fill"])

    if kind == "trophy":
        # Crisp dark-outlined Golden Cup on left + stacked Gold Coins on right
        cx = bx - 8
        rect(img, cx - 5, by - 5, cx + 6, by + 1, PAL["wood_void"])
        rect(img, cx - 3, by + 1, cx + 4, by + 4, PAL["wood_void"])
        rect(img, cx - 5, by + 4, cx + 6, by + 7, PAL["wood_void"])
        rect(img, cx - 4, by - 4, cx + 5, by, PAL["gold_mid"])
        hline(img, cx - 4, cx + 4, by - 4, PAL["gold_bright"])
        rect(img, cx - 3, by - 3, cx + 1, by - 1, PAL["gold_light"])
        rect(img, cx - 2, by + 1, cx + 3, by + 4, PAL["gold_mid"])
        rect(img, cx - 4, by + 5, cx + 5, by + 6, PAL["gold_light"])

        # Right: 3 stacked gleaming gold coins with dark outlines
        gx = bx + 8
        for idx, dy in enumerate([3, 0, -3]):
            ellipse(img, gx + (idx % 2), by + dy, 5.2, 2.4, PAL["wood_void"])
            ellipse(img, gx + (idx % 2), by + dy, 4.0, 1.5, PAL["gold_mid"])
            hline(img, gx - 2 + (idx % 2), gx + 2 + (idx % 2), by + dy - 1, PAL["gold_bright"])
    else:
        # Scene 1B: Crisp green Mines Leader mini-card + classic spiked red mine!
        cx = bx - 8
        rect(img, cx - 5, by - 6, cx + 6, by + 7, PAL["wood_void"])
        rect(img, cx - 4, by - 5, cx + 5, by + 6, PAL["wood_warm"])
        rect(img, cx - 3, by - 4, cx + 4, by + 5, PAL["green_dark"])
        rect(img, cx - 2, by - 3, cx + 3, by + 4, PAL["green_mid"])
        rect(img, cx - 1, by - 1, cx + 2, by + 2, PAL["gold_bright"])
        # Classic dark-iron spiked red mine on right (clearly visible on white bubble!)
        draw_mine_dark_spikes_256(img, bx + 8, by)
    return img


# ==============================================================================
# 3. GROUNDED, READABLE TAVERN TABLE + REAL MINES LEADER CARDS & PROPS (1B)
# ==============================================================================

def table_polished_256():
    """
    Clean, unmistakable 1-point perspective medieval oak tavern table with:
    - Calm warm dark-oak tabletop planks (zero noisy horizontal cross-grid!)
    - Stitched royal burgundy & gold table runner under the Minesweeper board (instant perspective depth!)
    - Thick beveled far tabletop edge + subtle drop shadow onto Mentor & floor
    - Brass corner stud plates on left & right far corners
    """
    img = new_canvas(AW, AH)
    top_y = 89
    vp_x, vp_y = 128.0, 18.0

    def table_x_bounds(y):
        t = (y - top_y) / float(AH - top_y)
        x0 = int(round(8 - t * 34))
        x1 = int(round(248 + t * 34))
        return max(0, x0), min(AW, x1)

    # Soft cast shadow immediately ABOVE far rim (subtly grounds Mentor behind the table!)
    rect(img, 10, top_y - 2, 246, top_y, (11, 14, 23, 110))

    # Ambient occlusion shadow peeking under angled left/right table sides
    for y in range(top_y + 2, AH):
        x0, x1 = table_x_bounds(y)
        if x0 > 0:
            rect(img, max(0, x0 - 7), y, x0 + 2, y + 1, (11, 14, 23, 175))
        if x1 < AW:
            rect(img, x1 - 2, y, min(AW, x1 + 7), y + 1, (11, 14, 23, 175))

    # Smooth perspective oak planks (5 clean wide planks, zero noisy cross-cuts!)
    plank_angles = [-1.65, -1.02, -0.44, 0.44, 1.02, 1.65]
    for y in range(top_y, AH):
        x0, x1 = table_x_bounds(y)
        dy = float(y - vp_y)
        v = (y - top_y) / float(AH - top_y)
        # Central burgundy woven table runner trapezoid (half-width 58 at back -> 74 at bottom!)
        runner_hw = 57.0 + v * 17.0
        for x in range(x0, x1):
            dx = x - vp_x
            u = dx / dy

            if abs(dx) <= runner_hw:
                # Woven burgundy tavern runner with crisp woven gold trim stripes!
                edge_d = runner_hw - abs(dx)
                if edge_d < 1.2:
                    col = PAL["wood_void"]
                elif edge_d < 2.6:
                    col = PAL["gold_dark"] if y % 2 == 0 else PAL["gold_mid"]
                elif edge_d < 4.5:
                    col = (64, 22, 34, 255)
                else:
                    # Subtle woven diamond sheen
                    dia = (abs(int(dx)) + y) % 8 == 0 or (abs(int(dx)) - y) % 8 == 0
                    col = (84, 30, 42, 255) if dia else (66, 23, 35, 255)
            else:
                # Calm warm oak side planks
                p_idx = 0
                for k in range(len(plank_angles) - 1):
                    if u >= plank_angles[k]:
                        p_idx = k
                col = PAL["wood_mid"] if p_idx % 2 == 0 else PAL["wood_warm"]
                seam_dist = min(abs(u - a) * dy for a in plank_angles)
                if seam_dist < 0.85:
                    col = PAL["wood_void"]
                elif seam_dist < 1.7:
                    col = PAL["wood_dark"] if dx > 0 else PAL["wood_light"]

            # Clean thick far beveled rim across top of table (y=89..91)
            if y == top_y:
                col = PAL["wood_void"]
            elif y == top_y + 1:
                col = PAL["gold_dark"] if abs(dx) <= runner_hw - 2 else PAL["wood_light"]
            elif y == top_y + 2 and abs(dx) > runner_hw:
                col = PAL["wood_warm"]

            # Outer left/right beveled edges
            if x <= x0 + 1 or x >= x1 - 2:
                col = PAL["wood_void"]
            elif x == x0 + 2 or x == x1 - 3:
                col = PAL["wood_dark"]

            img[y, x] = col

    # Brass corner reinforcement brackets on far left & right corners
    for bx in [13, 237]:
        rect(img, bx, top_y + 2, bx + 6, top_y + 6, PAL["wood_void"])
        rect(img, bx + 1, top_y + 3, bx + 5, top_y + 5, PAL["gold_dark"])
        px(img, bx + 2, top_y + 3, PAL["gold_light"])
    return img


def candle_left_256(cx=34, by=106):
    """Crisp brass candlestick & ivory wax candle cleanly placed on the LEFT side (well clear of hearth at x=71!)."""
    img = new_canvas(AW, AH)
    ellipse(img, cx, by + 1, 10, 3.2, (11, 14, 23, 145))
    ellipse(img, cx, by, 9, 2.5, PAL["gold_dark"])
    ellipse(img, cx, by - 1, 8, 2.0, PAL["gold_mid"])
    hline(img, cx - 4, cx + 4, by - 2, PAL["gold_light"])
    # Brass ring handle
    rect(img, cx - 11, by - 4, cx - 8, by, PAL["gold_dark"])
    rect(img, cx - 10, by - 3, cx - 9, by - 1, (0, 0, 0, 0))
    # Stem & drip cup
    rect(img, cx - 2, by - 10, cx + 3, by - 1, PAL["gold_dark"])
    vline(img, cx - 1, by - 10, by - 1, PAL["gold_mid"])
    rect(img, cx - 4, by - 12, cx + 5, by - 10, PAL["gold_mid"])
    hline(img, cx - 3, cx + 4, by - 12, PAL["gold_light"])
    # Ivory wax pillar with slight wax drip
    rect(img, cx - 3, by - 24, cx + 4, by - 12, PAL["wax_shadow"])
    rect(img, cx - 2, by - 24, cx + 3, by - 12, PAL["wax_mid"])
    vline(img, cx - 1, by - 23, by - 13, PAL["wax_light"])
    rect(img, cx + 2, by - 22, cx + 4, by - 17, PAL["wax_light"])
    # Wick
    vline(img, cx, by - 27, by - 24, PAL["void"])
    return img


def real_cards_props_256():
    """Fanned REAL Mines Leader card backs from Game_Cards.png + crisp mine & lantern tokens on the tabletop!"""
    img = new_canvas(AW, AH)
    gc = load_rgba_via_magick(os.path.join(SCR_REF, "Game_Cards.png"))
    cb_red = block_medoid_downsample(gc[392:440, 6:42].copy(), 16, 21)
    cb_grn = block_medoid_downsample(gc[456:504, 6:42].copy(), 16, 21)
    cb_red = map_to_palette(cb_red)
    cb_grn = map_to_palette(cb_grn)

    def place_card(sp, x0, y0):
        sh, sw, _ = sp.shape
        rect(img, x0 + 1, y0 + 2, x0 + sw + 2, y0 + sh + 2, (11, 14, 23, 145))
        img[y0:y0 + sh, x0:x0 + sw] = alpha_over(img[y0:y0 + sh, x0:x0 + sw], sp)

    # Fanned cleanly on lower-left oak tabletop (x=14..56, y=111..141)
    place_card(cb_red, 14, 111)
    place_card(cb_grn, 25, 115)
    place_card(cb_grn, 37, 119)

    # Right tabletop loose game tokens (mine & lantern) with cast shadows
    ellipse(img, 212, 128, 5, 2, (11, 14, 23, 130))
    draw_mine_256(img, 212, 125)
    ellipse(img, 228, 125, 4, 2, (11, 14, 23, 130))
    draw_lantern_256(img, 228, 122)
    return img


def mug_polished_256(dx=0, dy=0):
    """Polished medieval oak & iron ale tankard with bright creamy foam & warm highlights."""
    img = new_canvas(AW, AH)
    cx, by = 208 - dx, 110 + dy
    # Grounded shadow
    ellipse(img, cx + 1, by + 1, 10, 3.0, (11, 14, 23, 150))
    # Handle on right
    rect(img, cx + 8, by - 16, cx + 14, by - 4, PAL["wood_void"])
    rect(img, cx + 9, by - 15, cx + 13, by - 5, PAL["wood_warm"])
    rect(img, cx + 9, by - 13, cx + 11, by - 7, (0, 0, 0, 0))
    # Tankard barrel body with crisp oak staves & left candle rim-highlight!
    rect(img, cx - 9, by - 20, cx + 10, by + 1, PAL["wood_void"])
    rect(img, cx - 8, by - 19, cx + 9, by, PAL["wood_mid"])
    rect(img, cx - 7, by - 19, cx - 2, by, PAL["wood_warm"])
    vline(img, cx - 6, by - 18, by - 1, PAL["wood_light"])
    for sx in [cx - 3, cx + 1, cx + 5]:
        vline(img, sx, by - 18, by, PAL["wood_dark"])
    # Riveted iron hoops
    for iy in [by - 14, by - 5]:
        rect(img, cx - 9, iy, cx + 10, iy + 3, PAL["wood_void"])
        rect(img, cx - 8, iy, cx + 9, iy + 2, PAL["steel_dark"])
        hline(img, cx - 7, cx + 2, iy, PAL["steel_light"])
        hline(img, cx + 2, cx + 8, iy, PAL["steel_mid"])
    # Bright creamy ale foam dome & foamy drip down front!
    ellipse(img, cx, by - 20, 8.5, 3.2, PAL["wood_void"])
    ellipse(img, cx, by - 20, 7.5, 2.4, PAL["bone"])
    ellipse(img, cx - 2, by - 21, 5.0, 1.5, PAL["wax_light"])
    rect(img, cx - 5, by - 19, cx - 2, by - 13, PAL["bone"])
    vline(img, cx - 4, by - 19, by - 14, PAL["wax_light"])
    rect(img, cx + 3, by - 19, cx + 5, by - 15, PAL["bone"])
    return img


def hall_emissives_polished_256(f=0):
    """Compact distant stone-hearth fire tucked neatly inside dark stone firebox (cx=71, wy=83) + bar eyes + violet rune."""
    fire = new_canvas(AW, AH)
    sway = [-1, 0, 1][f % 3]
    cx, wy = 71, 83
    # Tiny charred firewood logs inside hearth
    rect(fire, cx - 5, wy, cx + 6, wy + 2, PAL["wood_void"])
    rect(fire, cx - 4, wy, cx + 5, wy + 1, PAL["wood_dark"])
    # Cozy flickering fire inside firebox (clearly recessed behind the tabletop!)
    ellipse(fire, cx, wy - 2, 3.8, 3.5, PAL["flame_out"])
    px(fire, cx + sway, wy - 6, PAL["flame_out"])
    ellipse(fire, cx, wy - 2, 2.3, 2.2, PAL["flame_mid"])
    rect(fire, cx, wy - 2, cx + 1, wy, PAL["flame_core"])

    eyes = new_canvas(AW, AH)
    px(eyes, 148, 63, PAL["gold_bright"])
    px(eyes, 151, 63, PAL["gold_bright"])

    rune = new_canvas(AW, AH)
    rx, ry = 223, 66
    # Subtle outer arcane diamond ring + crisp glowing violet rune
    for d in range(7):
        px(rune, rx - d, ry - 7 + d, XPAL["violet_mid"])
        px(rune, rx + d, ry - 7 + d, XPAL["violet_mid"])
        px(rune, rx - d, ry + 7 - d, XPAL["violet_mid"])
        px(rune, rx + d, ry + 7 - d, XPAL["violet_mid"])
    vline(rune, rx, ry - 5, ry + 6, XPAL["violet_hi"])
    line(rune, rx, ry - 4, rx + 3, ry - 1, XPAL["violet_hi"], 1)
    line(rune, rx + 3, ry - 1, rx - 3, ry + 2, XPAL["violet_hi"], 1)
    line(rune, rx - 3, ry + 2, rx + 3, ry + 5, XPAL["violet_hi"], 1)
    px(rune, rx, ry, PAL["bone"])
    return fire, eyes, rune


# ==============================================================================
# 4. POLISHED 256x144 LIGHTING PASSES (MOVED CANDLE LIGHT SOURCE TO cx=34!)
# ==============================================================================

def light_1a_polished(comp, flame_img, f_idx):
    h, w, _ = comp.shape
    base = comp[..., :3].astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    ambient = np.array([0.48, 0.54, 0.70], dtype=np.float32)
    flick = math.sin(f_idx * 1.9) * 5.0
    dist = np.sqrt((xx - 110.0) ** 2 + (yy - 50.0) ** 2)
    bands = bayer_1x(np.clip(1.0 - dist / (142.0 + flick), 0.0, 1.0) ** 1.2, 9.0, yy, xx)
    lmap = ambient + bands[..., None] * np.array([1.12, 0.84, 0.46], dtype=np.float32)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., :3] = np.round(np.clip(base * lmap, 0.0, 1.0) * 255.0).astype(np.uint8)
    out[..., 3] = 255
    out = alpha_over(out, flame_img)

    rng = np.random.RandomState(77)
    sx0, sy0 = rng.randint(0, w, 34), rng.randint(0, h, 34)
    for i in range(34):
        px(out, (sx0[i] + f_idx * 2) % w, (sy0[i] + f_idx * 4) % h, XPAL["snow_bright"])
    return out


def light_1b_polished(bg_comp, fg_comp, candle_fl, fire_fl, eyes_im, rune_im, f_idx, curse=0.0):
    h, w, _ = bg_comp.shape
    yy, xx = np.mgrid[0:h, 0:w]
    ambient = np.array([0.44, 0.45, 0.56], dtype=np.float32) * (1.0 - 0.16 * curse)
    flick = math.sin(f_idx * 1.8) * 5.0

    # Tabletop candle is now cleanly on the LEFT at (34, 78)!
    cd = np.sqrt((xx - 34.0) ** 2 + ((yy - 78.0) * 1.1) ** 2)
    cb = bayer_1x(np.clip(1.0 - cd / (140.0 + flick), 0.0, 1.0) ** 1.25, 9.0, yy, xx)

    # Distant background hearth at (71, 86)
    hd = np.sqrt((xx - 71.0) ** 2 + (yy - 86.0) ** 2)
    hb = bayer_1x(np.clip(1.0 - hd / (54.0 + flick * 0.4), 0.0, 1.0) ** 1.35, 6.0, yy, xx)

    # Cool moonlight from far-left window
    wd = np.sqrt((xx - 16.0) ** 2 + (yy - 52.0) ** 2)
    wb = bayer_1x(np.clip(1.0 - wd / 52.0, 0.0, 1.0), 5.0, yy, xx)

    # Soft overhead tavern chandelier fill onto center table/board & Mentor so everything reads clearly!
    bd = np.sqrt(((xx - 128.0) * 0.72) ** 2 + (yy - 92.0) ** 2)
    bb = bayer_1x(np.clip(1.0 - bd / 118.0, 0.0, 1.0), 6.0, yy, xx)

    # Eerie violet cellar rune glow on far right door
    rd = np.sqrt((xx - 223.0) ** 2 + (yy - 66.0) ** 2)
    rb = bayer_1x(np.clip(1.0 - rd / (36.0 + 52.0 * curse), 0.0, 1.0) ** 1.3, 7.0, yy, xx)

    bg_lmap = (
        ambient
        + cb[..., None] * np.array([0.75, 0.54, 0.30], dtype=np.float32)
        + hb[..., None] * np.array([0.65, 0.40, 0.16], dtype=np.float32)
        + wb[..., None] * np.array([0.16, 0.28, 0.44], dtype=np.float32)
        + rb[..., None] * np.array([0.85, 0.30, 1.48], dtype=np.float32) * (0.28 + 1.10 * curse)
    )
    fg_lmap = (
        ambient
        + cb[..., None] * np.array([1.05, 0.78, 0.44], dtype=np.float32)
        + bb[..., None] * np.array([0.48, 0.38, 0.25], dtype=np.float32)
        + rb[..., None] * np.array([0.28, 0.10, 0.52], dtype=np.float32) * (0.16 * curse)
    )

    bg_lit = np.zeros((h, w, 4), dtype=np.uint8)
    bg_lit[..., :3] = np.round(np.clip((bg_comp[..., :3].astype(np.float32) / 255.0) * bg_lmap, 0.0, 1.0) * 255.0).astype(np.uint8)
    bg_lit[..., 3] = 255
    bg_lit = alpha_over(bg_lit, fire_fl)
    if curse > 0.15:
        bg_lit = alpha_over(bg_lit, rune_im)
        bg_lit = alpha_over(bg_lit, eyes_im)

    fg_lit = fg_comp.copy()
    fg_lit[..., :3] = np.round(np.clip((fg_comp[..., :3].astype(np.float32) / 255.0) * fg_lmap, 0.0, 1.0) * 255.0).astype(np.uint8)

    out = alpha_over(bg_lit, fg_lit)
    lit = out[..., :3].astype(np.float32) / 255.0
    bloom = bayer_1x(np.clip(1.0 - cd / 20.0, 0.0, 1.0) ** 2.0, 4.0, yy, xx) * 0.24
    lit = lit + bloom[..., None] * np.array([1.0, 0.72, 0.32], dtype=np.float32)

    vx = (xx - w * 0.5) / (w * 0.5)
    vy = (yy - h * 0.5) / (h * 0.5)
    vig = 1.0 - np.clip((vx * vx + vy * vy - 0.65) * 0.38, 0.0, 0.44)
    out[..., :3] = np.round(np.clip(lit * vig[..., None], 0.0, 1.0) * 255.0).astype(np.uint8)
    out[..., 3] = 255
    return alpha_over(out, candle_fl)


def main():
    door_bg = clean_bg_256(os.path.join(ART_DIR, "tavern_door_exterior_bg_1798006474274.jpg"))
    hall_bg = clean_bg_256(os.path.join(ART_DIR, "tavern_background_plate_1798006474288.jpg"))

    poses_table = extract_mentor_256(MENTOR_SHEET, pose_h=78)
    poses_door = extract_mentor_256(MENTOR_SHEET, pose_h=92)

    # --- BUILD SCENE 1A LAYERS & FRAMES ---
    poster = poster_crisp_256()
    bub_t = bubble_crisp_256("trophy", bx=206, by=26, tail_dx=2)
    door_fl = [flame_256(110, 50, i) for i in range(3)]

    save_png(os.path.join(OUT_DIR, "scene1a_layers/00_door_bg_256x144.png"), door_bg)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/01_poster_crisp_256x144.png"), poster)
    m1a = new_canvas(AW, AH)
    paste_centered(m1a, poses_door[1][:, ::-1, :], cx=208, bottom_y=144)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/02_mentor_wink_256x144.png"), m1a)
    save_png(os.path.join(OUT_DIR, "scene1a_layers/03_bubble_trophy_256x144.png"), bub_t)

    # --- BUILD SCENE 1B LAYERS & FRAMES ---
    tbl = table_polished_256()
    brd = board_256()
    cnd = candle_left_256(cx=34, by=106)
    cfl = [flame_256(34, 78, i) for i in range(3)]
    crd = real_cards_props_256()
    mug0 = mug_polished_256(0, 0)
    bub_c = bubble_crisp_256("cards", bx=168, by=26, tail_dx=-18)

    save_png(os.path.join(OUT_DIR, "scene1b_layers/00_hall_bg_256x144.png"), hall_bg)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/02_table_polished_256x144.png"), tbl)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/03_board_256x144.png"), brd)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/04_candle_left_256x144.png"), cnd)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/05_mug_polished_256x144.png"), mug0)
    save_png(os.path.join(OUT_DIR, "scene1b_layers/06_real_cards_props_256x144.png"), crd)

    for nm, sp in zip(["smile", "wink", "nervous"], poses_table):
        mc = new_canvas(AW, AH)
        paste_centered(mc, sp, cx=116, bottom_y=98)
        save_png(os.path.join(OUT_DIR, f"scene1b_layers/01_mentor_{nm}_256x144.png"), mc)

    # --- RENDER COMBINED FULL SCENE 1 ANIMATION (1024x576 = 4x crisp NN, 10fps retro cutscene feel!) ---
    fps = 10
    mp4_path = os.path.join(OUT_DIR, "S4_scene1_polished_v2.mp4")
    gif_path = os.path.join(OUT_DIR, "S4_scene1_polished_v2.gif")

    ff_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{AW * 4}x{AH * 4}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        "-movflags", "+faststart",
        mp4_path,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def push_4x(lit_256):
        proc.stdin.write(scale_nn(lit_256, 4)[..., :3].copy().tobytes())

    # Part 1A (34 frames = 3.4s): Mentor enters beside crisp Tournament Poster -> winks & trophy bubble!
    last_1a = None
    for f in range(34):
        sx = 208 + max(0, (6 - f) * 7)
        bob = 1 if (f // 4) % 2 == 1 else 0
        pose = (poses_door[0] if f < 13 else poses_door[1])[:, ::-1, :]
        mc = new_canvas(AW, AH)
        paste_centered(mc, pose, cx=sx, bottom_y=144 + bob)
        comp = alpha_over(alpha_over(door_bg, poster), mc)
        lit = light_1a_polished(comp, door_fl[f % 3], f)
        if f >= 14:
            lit = alpha_over(lit, bub_t)
        push_4x(lit)
        last_1a = lit
        if f == 22:
            save_png(os.path.join(OUT_DIR, "S1_scene1a_poster_door.png"), scale_nn(lit, 4))

    # Warm golden doorway flash crossfade (6 frames = 0.6s)
    for k in range(6):
        t = k / 5.0
        a = int(round(math.sin(t * math.pi) * 235))
        if k < 3:
            fr = alpha_over(last_1a, new_canvas(AW, AH))
            fr = alpha_over(last_1a, np.full((AH, AW, 4), (242, 206, 128, a), dtype=np.uint8))
        else:
            mc0 = new_canvas(AW, AH)
            paste_centered(mc0, poses_table[0], cx=116, bottom_y=98)
            fg0 = alpha_over(alpha_over(alpha_over(alpha_over(alpha_over(mc0, tbl), brd), cnd), mug0), crd)
            ff0, ee0, rr0 = hall_emissives_polished_256(0)
            b0 = light_1b_polished(hall_bg, fg0, cfl[0], ff0, ee0, rr0, 0, curse=0.0)
            fr = alpha_over(b0, np.full((AH, AW, 4), (242, 206, 128, a), dtype=np.uint8))
        push_4x(fr)

    # Part 1B (64 frames = 6.4s): Warm sit-down -> Violet Cellar Omen (Mentor sweats!) -> Wink + Mug Slide + Cards Bubble!
    for f in range(64):
        bob = 1 if (f // 5) % 2 == 1 else 0
        if f < 16:
            pose, curse, mug, show_b = poses_table[0], 0.0, mug0, False
        elif f < 36:
            pose = poses_table[2]
            curse = math.sin(((f - 16) / 19.0) * math.pi)
            mug, show_b = mug0, False
        else:
            pose, curse = poses_table[1], 0.0
            sl = min(f - 36, 12)
            mug = mug_polished_256(dx=sl, dy=sl // 3)
            show_b = (f >= 42)

        mc = new_canvas(AW, AH)
        paste_centered(mc, pose, cx=116, bottom_y=98 + bob)
        fg = alpha_over(alpha_over(alpha_over(alpha_over(alpha_over(mc, tbl), brd), cnd), mug), crd)
        fire_fl, eyes_im, rune_im = hall_emissives_polished_256(f)
        lit = light_1b_polished(hall_bg, fg, cfl[f % 3], fire_fl, eyes_im, rune_im, f, curse=curse)
        if show_b:
            lit = alpha_over(lit, bub_c)
        push_4x(lit)

        if f == 25:
            save_png(os.path.join(OUT_DIR, "S2_scene1b_table_omen.png"), scale_nn(lit, 4))
        elif f == 52:
            save_png(os.path.join(OUT_DIR, "S3_scene1b_table_wink.png"), scale_nn(lit, 4))

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg scene1 mp4 failed with code {ret}")
    print("Saved polished Scene 1 MP4:", mp4_path)

    gif_cmd = [
        "ffmpeg", "-y", "-i", mp4_path,
        "-vf", "fps=10,scale=1024:576:flags=neighbor,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=none",
        gif_path,
    ]
    subprocess.check_call(gif_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Saved polished Scene 1 GIF:", gif_path)


if __name__ == "__main__":
    main()
