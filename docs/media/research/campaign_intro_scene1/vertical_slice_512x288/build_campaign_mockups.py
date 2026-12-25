#!/usr/bin/env python3
"""
Builds two unified 256x144 (upscaled crisp 2x/4x for viewing) visual test prototypes
for the 15-stage Mines Leader Campaign ("The Cursed Tavern"):
1. Campaign Progress Map (15 stages across 3 tavern tiers: Hall 1-5 -> Cellar 6-10 -> Catacombs 11-15)
   with animated player pawn stepping forward, completed lantern-flags, pack nodes, cutscene scroll nodes,
   boss skulls, and our goofy rustic Mentor reacting in the corner.
2. Campaign Reward Screen (Choosing 1 of 3 sealed archetype packs -> Opening pack to pick 1 of 3 cards
   right on our 3D perspective tavern table with candle lighting!).
"""

import math
import os
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/campaign_mockups_256x144"
UNIFIED_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/unified_256x144"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"

sys.path.insert(0, SLICE_DIR)
from build_slice import (
    AW, AH, PAL,
    upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
)
from build_shots_1_2 import XPAL, line
from pipeline_processor import load_rgba_via_magick, save_png, block_medoid_downsample, map_to_palette
from assemble_unified_256x144 import (
    bayer_1x, paste_centered, table_256, candle_256, flame_256, draw_mine_256, draw_lantern_256,
)

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "map_frames"), exist_ok=True)

# Tiny crisp 3x5 pixel font for minimal labels (numbers 1-15, "I", "II", "III", "NEW")
FONT_3X5 = {
    "0": ["111", "1 1", "1 1", "1 1", "111"],
    "1": [" 1 ", "11 ", " 1 ", " 1 ", "111"],
    "2": ["111", "  1", "111", "1  ", "111"],
    "3": ["111", "  1", "111", "  1", "111"],
    "4": ["1 1", "1 1", "111", "  1", "  1"],
    "5": ["111", "1  ", "111", "  1", "111"],
    "6": ["111", "1  ", "111", "1 1", "111"],
    "7": ["111", "  1", "  1", " 1 ", " 1 "],
    "8": ["111", "1 1", "111", "1 1", "111"],
    "9": ["111", "1 1", "111", "  1", "111"],
    "/": ["  1", "  1", " 1 ", "1  ", "1  "],
    "I": ["111", " 1 ", " 1 ", " 1 ", "111"],
    "V": ["1 1", "1 1", "1 1", "1 1", " 1 "],
    "X": ["1 1", "1 1", " 1 ", "1 1", "1 1"],
    "N": ["1 1", "111", "111", "1 1", "1 1"],
    "E": ["111", "1  ", "11 ", "1  ", "111"],
    "W": ["1 1", "1 1", "111", "111", "1 1"],
    "+": ["   ", " 1 ", "111", " 1 ", "   "],
}

def draw_text(img, x, y, text, col, shadow=None):
    cx = x
    for ch in text:
        if ch == " ":
            cx += 2
            continue
        g = FONT_3X5.get(ch)
        if g:
            for r, row in enumerate(g):
                for c, bit in enumerate(row):
                    if bit == "1":
                        if shadow is not None:
                            px(img, cx + c + 1, y + r + 1, shadow)
                        px(img, cx + c, y + r, col)
            cx += 4

def draw_crown(img, cx, cy, col_main=PAL["gold_mid"], col_hi=PAL["gold_bright"]):
    rect(img, cx - 3, cy, cx + 4, cy + 3, col_main)
    px(img, cx - 3, cy - 1, col_hi)
    px(img, cx, cy - 2, col_hi)
    px(img, cx + 3, cy - 1, col_hi)
    hline(img, cx - 2, cx + 3, cy + 1, col_hi)

def draw_skull(img, cx, cy, col=PAL["bone"], dark=PAL["void"]):
    rect(img, cx - 3, cy - 3, cx + 4, cy + 1, col)
    rect(img, cx - 2, cy + 1, cx + 3, cy + 3, col)
    px(img, cx - 2, cy - 1, dark)
    px(img, cx + 2, cy - 1, dark)
    px(img, cx, cy + 1, dark)
    px(img, cx - 1, cy + 2, dark)
    px(img, cx + 1, cy + 2, dark)

def draw_pack_mini(img, cx, cy, seal_col):
    rect(img, cx - 3, cy - 4, cx + 4, cy + 5, PAL["wood_void"])
    rect(img, cx - 2, cy - 3, cx + 3, cy + 4, XPAL["parch_mid"])
    hline(img, cx - 2, cx + 3, cy - 1, PAL["wood_dark"])
    rect(img, cx - 1, cy - 1, cx + 2, cy + 2, seal_col)
    px(img, cx, cy, PAL["gold_bright"])

def draw_scroll_icon(img, cx, cy):
    """Tiny cutscene scroll icon between acts!"""
    rect(img, cx - 4, cy - 3, cx + 5, cy + 4, PAL["wood_void"])
    rect(img, cx - 3, cy - 2, cx + 4, cy + 3, XPAL["parch_light"])
    hline(img, cx - 4, cx + 5, cy - 3, PAL["gold_mid"])
    hline(img, cx - 4, cx + 5, cy + 3, PAL["gold_mid"])
    hline(img, cx - 2, cx + 2, cy, PAL["wood_mid"])
    hline(img, cx - 2, cx + 1, cy + 1, PAL["wood_mid"])

def draw_player_pawn(img, cx, cy, bob=0):
    """Cute wooden/hooded player token walking along the 15-stage tavern map!"""
    y = cy - bob
    ellipse(img, cx, cy + 2, 5, 2, (11, 14, 23, 150))
    # Wooden pedestal base
    ellipse(img, cx, y + 1, 4.5, 2, PAL["gold_dark"])
    ellipse(img, cx, y, 4, 1.5, PAL["gold_mid"])
    # Hooded pawn figure
    rect(img, cx - 3, y - 7, cx + 4, y, XPAL["cloak_dark"])
    rect(img, cx - 2, y - 6, cx + 3, y - 1, XPAL["cloak_mid"])
    ellipse(img, cx, y - 9, 3.5, 3.5, XPAL["cloak_dark"])
    rect(img, cx - 1, y - 10, cx + 2, y - 7, PAL["skin_mid"])
    px(img, cx + 1, y - 9, PAL["void"])
    # Tiny glowing lantern carried by pawn
    rect(img, cx + 3, y - 5, cx + 6, y - 2, PAL["gold_bright"])


# =========================================================================
# PROTOTYPE 1: 15-STAGE CAMPAIGN MAP (3 TAVERN TIERS ON SCROLL + TABLE)
# =========================================================================
def build_campaign_map(progress_stage=4, anim_t=0.0):
    """
    Layout (256x144):
    - Background: Dark oak tavern tabletop around the edges (so map feels like a physical parchment map
      unrolled on the tavern table!)
    - Main Map Parchment (x=10..192, y=10..136):
      3 visual architectural tiers descending down the Cursed Tavern!
      - Top tier (ACT I — Warm Tavern Hall, Stages 1-5): Left-to-right path, warm wood/amber parchment tint
      - Mid tier (ACT II — Wine Cellar, Stages 6-10): Right-to-left S-curve path, cool stone-slate tint
      - Bot tier (ACT III — Cursed Catacombs, Stages 11-15): Left-to-right path to Stage 15 Final Boss (Innkeeper Crown-Skull), eerie violet tint!
    - Right Sidebar (x=196..250, y=10..136):
      - Stage counter plate ("4/15")
      - Goofy Rustic Mentor portrait card (reacts to current act!)
      - Current Stage rival preview card + Pack reward preview + "PLAY" button icon!
    """
    img = new_canvas(AW, AH)
    # Dark scarred oak tabletop behind the unrolled map
    rect(img, 0, 0, AW, AH, PAL["wood_dark"])
    for x in range(0, AW, 18):
        vline(img, x, 0, AH, PAL["wood_void"])
        vline(img, x + 1, 0, AH, PAL["wood_mid"])

    # Rolled parchment map sheet on the left/center (x=8..190, y=8..136)
    mx0, my0, mx1, my1 = 8, 8, 190, 136
    # Shadow under parchment
    rect(img, mx0 + 3, my0 + 3, mx1 + 3, my1 + 3, (11, 14, 23, 170))
    # Wooden scroll rollers top & bottom
    rect(img, mx0 - 3, my0 - 2, mx1 + 3, my0 + 4, PAL["wood_mid"])
    hline(img, mx0 - 3, mx1 + 3, my0 - 2, PAL["wood_light"])
    hline(img, mx0 - 3, mx1 + 3, my0 + 3, PAL["wood_void"])
    rect(img, mx0 - 3, my1 - 4, mx1 + 3, my1 + 2, PAL["wood_mid"])
    hline(img, mx0 - 3, mx1 + 3, my1 - 4, PAL["wood_light"])
    hline(img, mx0 - 3, mx1 + 3, my1 + 1, PAL["wood_void"])
    # Brass scroll endcaps
    for rx in [mx0 - 4, mx1 + 1]:
        rect(img, rx, my0 - 3, rx + 3, my0 + 5, PAL["gold_mid"])
        rect(img, rx, my1 - 5, rx + 3, my1 + 3, PAL["gold_mid"])

    # Parchment base + 3 atmospheric tavern cross-section tiers!
    rect(img, mx0, my0 + 4, mx1, my1 - 4, XPAL["parch_dark"])
    # Tier I: Tavern Hall (y=13..51) — warm parchment & wooden hall beams
    rect(img, mx0 + 2, 13, mx1 - 2, 51, XPAL["parch_mid"])
    rect(img, mx0 + 4, 15, mx1 - 4, 49, XPAL["parch_light"])
    # Subtle timber rafters silhouette along top of Tier I
    hline(img, mx0 + 4, mx1 - 4, 15, PAL["wood_warm"])
    for bx in range(mx0 + 18, mx1 - 10, 32):
        vline(img, bx, 15, 22, PAL["wood_warm"])
    draw_text(img, mx0 + 7, 17, "I", PAL["wood_mid"])

    # Floor divider between Tier I & Tier II (with wooden trapdoor/stairs on right!)
    rect(img, mx0 + 2, 50, mx1 - 2, 54, PAL["wood_mid"])
    hline(img, mx0 + 2, mx1 - 2, 50, PAL["wood_void"])
    hline(img, mx0 + 2, mx1 - 2, 53, PAL["wood_void"])

    # Tier II: Wine Cellar (y=54..91) — cooler slate-parchment stone arches!
    rect(img, mx0 + 2, 54, mx1 - 2, 91, PAL["slate_light"])
    rect(img, mx0 + 4, 56, mx1 - 4, 89, XPAL["snow_light"])
    # Subtle stone arch silhouettes in cellar background
    for ax in [mx0 + 28, mx0 + 76, mx0 + 124, mx0 + 162]:
        ellipse(img, ax, 66, 14, 10, XPAL["snow_mid"])
        rect(img, ax - 14, 66, ax + 14, 89, XPAL["snow_mid"])
        ellipse(img, ax, 68, 10, 8, XPAL["snow_light"])
        rect(img, ax - 10, 68, ax + 10, 89, XPAL["snow_light"])
    draw_text(img, mx0 + 7, 58, "II", PAL["slate_dark"])

    # Floor divider between Tier II & Tier III (iron gate on left!)
    rect(img, mx0 + 2, 90, mx1 - 2, 94, PAL["steel_dark"])
    hline(img, mx0 + 2, mx1 - 2, 90, PAL["void"])
    hline(img, mx0 + 2, mx1 - 2, 93, PAL["void"])

    # Tier III: Cursed Catacombs (y=94..131) — dark moody indigo-violet stonework!
    rect(img, mx0 + 2, 94, mx1 - 2, 131, PAL["navy_mid"])
    rect(img, mx0 + 4, 96, mx1 - 4, 129, PAL["navy_deep"])
    # Subtle violet arcane glow around Stage 15 Boss Throne on far right!
    ellipse(img, 168, 113, 20, 15, XPAL["violet_dark"])
    draw_text(img, mx0 + 7, 98, "III", XPAL["violet_hi"])

    # Define the 15 stage node coordinates (S-curve descending through the 3 tavern tiers!)
    # Act 1 (1-5): left -> right
    # Act 2 (6-10): right -> left
    # Act 3 (11-15): left -> right to the Innkeeper Boss!
    nodes = [
        # Act 1: Tavern Hall (1..5)
        (28, 36), (60, 32), (94, 38), (128, 32), (166, 35),
        # Act 2: Cellar (6..10)
        (166, 74), (132, 70), (96, 76), (62, 70), (28, 74),
        # Act 3: Catacombs (11..15)
        (28, 114), (62, 110), (96, 116), (130, 110), (168, 113),
    ]
    pack_stages = {2, 4, 7, 9, 12, 14}  # stages awarding a Card Pack choice!
    boss_stages = {5, 10, 15}           # Act bosses (trigger major wordless cutscenes!)

    # Draw dotted trail connecting all 15 stages
    for i in range(len(nodes) - 1):
        x0, y0 = nodes[i]
        x1, y1 = nodes[i + 1]
        completed_seg = (i + 1) < progress_stage
        col = PAL["gold_dark"] if completed_seg else (XPAL["violet_mid"] if i >= 9 else PAL["wood_warm"])
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(0, steps, 4):
            t = s / max(1, steps)
            tx = int(round(x0 + (x1 - x0) * t))
            ty = int(round(y0 + (y1 - y0) * t))
            rect(img, tx, ty, tx + 2, ty + 2, col)

    # Draw cutscene scroll markers at Act transitions (between 5->6 and 10->11)
    draw_scroll_icon(img, 166, 52)
    draw_scroll_icon(img, 28, 92)

    # Draw all 15 stage nodes!
    pulse = 1 if int(anim_t * 4) % 2 == 0 else 0
    for idx, (nx, ny) in enumerate(nodes):
        stage_num = idx + 1
        is_boss = stage_num in boss_stages
        is_pack = stage_num in pack_stages
        r_node = 7 if is_boss else 5

        if stage_num < progress_stage:
            # Completed stage: dark green cleared medallion + tiny Mines Leader lantern flag!
            ellipse(img, nx, ny, r_node + 1, r_node + 1, PAL["void"])
            ellipse(img, nx, ny, r_node, r_node, PAL["green_mid"])
            draw_lantern_256(img, nx, ny - 1)
        elif stage_num == progress_stage:
            # Active current stage: pulsing bright gold ring!
            ellipse(img, nx, ny, r_node + 2 + pulse, r_node + 2 + pulse, PAL["gold_bright"])
            ellipse(img, nx, ny, r_node + 1, r_node + 1, PAL["void"])
            ellipse(img, nx, ny, r_node, r_node, PAL["gold_mid"])
            if is_boss:
                draw_skull(img, nx, ny, PAL["void"], PAL["gold_bright"])
            else:
                draw_text(img, nx - 1 if stage_num < 10 else nx - 3, ny - 2, str(stage_num), PAL["void"])
        else:
            # Locked future stage
            ring = XPAL["violet_hi"] if stage_num == 15 else (PAL["mine_red"] if is_boss else PAL["wood_void"])
            fill = XPAL["violet_mid"] if stage_num == 15 else (PAL["burg_mid"] if is_boss else PAL["slate_dark"])
            ellipse(img, nx, ny, r_node + 1, r_node + 1, ring)
            ellipse(img, nx, ny, r_node, r_node, fill)
            if stage_num == 15:
                draw_crown(img, nx, ny - 4, PAL["gold_mid"], PAL["gold_bright"])
                draw_skull(img, nx, ny + 1, PAL["bone"], PAL["void"])
            elif is_boss:
                draw_skull(img, nx, ny, PAL["bone"], PAL["void"])
            else:
                txt_col = XPAL["violet_hi"] if stage_num > 10 else PAL["wax_light"]
                draw_text(img, nx - 1 if stage_num < 10 else nx - 3, ny - 2, str(stage_num), txt_col)

        # Tiny pack reward badge tucked at bottom-right of pack stages!
        if is_pack and stage_num >= progress_stage:
            seal = PAL["green_hi"] if stage_num <= 5 else (PAL["mine_red"] if stage_num <= 10 else XPAL["violet_hi"])
            draw_pack_mini(img, nx + 7, ny + 6, seal)

    # Animate player pawn stepping from stage (progress-1) to (progress) or bobbing on active node!
    if anim_t < 0.45 and progress_stage > 1:
        p0 = nodes[progress_stage - 2]
        p1 = nodes[progress_stage - 1]
        u = anim_t / 0.45
        px_cur = int(round(p0[0] + (p1[0] - p0[0]) * u))
        py_cur = int(round(p0[1] + (p1[1] - p0[1]) * u - math.sin(u * math.pi) * 6))
        draw_player_pawn(img, px_cur, py_cur - 3, 0)
    else:
        p1 = nodes[progress_stage - 1]
        draw_player_pawn(img, p1[0], p1[1] - 4, bob=pulse)

    # --- RIGHT SIDEBAR: PROGRESS + UNCLE PORTRAIT + NEXT BATTLE + PACK PREVIEW (x=194..250) ---
    sx0, sy0, sx1, sy1 = 195, 8, 250, 136
    rect(img, sx0, sy0, sx1, sy1, PAL["void"])
    rect(img, sx0 + 1, sy0 + 1, sx1 - 1, sy1 - 1, PAL["navy_deep"])
    # Brass corner rivets
    for rx, ry in [(sx0 + 2, sy0 + 2), (sx1 - 4, sy0 + 2), (sx0 + 2, sy1 - 4), (sx1 - 4, sy1 - 4)]:
        rect(img, rx, ry, rx + 2, ry + 2, PAL["gold_mid"])

    # Stage progress header ("4/15")
    rect(img, sx0 + 4, sy0 + 4, sx1 - 4, sy0 + 16, PAL["wood_dark"])
    hline(img, sx0 + 4, sx1 - 4, sy0 + 4, PAL["gold_mid"])
    draw_crown(img, sx0 + 11, sy0 + 8)
    draw_text(img, sx0 + 20, sy0 + 8, f"{progress_stage}/15", PAL["gold_bright"], PAL["void"])

    # Goofy Rustic Uncle Portrait Box (loaded straight from our clean unified_256x144 mentor sprite!)
    px0, py0, px1, py1 = sx0 + 5, sy0 + 20, sx1 - 5, sy0 + 64
    rect(img, px0 - 1, py0 - 1, px1 + 1, py1 + 1, PAL["wood_warm"])
    rect(img, px0, py0, px1, py1, PAL["navy_mid"])
    uncle_path = os.path.join(UNIFIED_DIR, "scene1b_layers/01_mentor_wink_256x144.png")
    if os.path.exists(uncle_path):
        u_full = load_rgba_via_magick(uncle_path)
        # Crop cleanly around his cheerful head & fur collar (x=82..136, y=22..72)
        u_head = u_full[22:72, 82:136]
        u_small = block_medoid_downsample(u_head, px1 - px0, py1 - py0)
        img[py0:py1, px0:px1] = alpha_over(img[py0:py1, px0:px1], u_small)

    # Next Stage Reward Preview Box ("Pack +1" icon!)
    rx0, ry0, rx1, ry1 = sx0 + 5, sy0 + 69, sx1 - 5, sy0 + 104
    rect(img, rx0, ry0, rx1, ry1, PAL["wood_void"])
    rect(img, rx0 + 1, ry0 + 1, rx1 - 1, ry1 - 1, PAL["wood_dark"])
    # Show 3 mini fanned card packs reward icon
    draw_pack_mini(img, rx0 + 12, ry0 + 16, PAL["green_hi"])
    draw_pack_mini(img, rx0 + 22, ry0 + 14, PAL["mine_red"])
    draw_pack_mini(img, rx0 + 32, ry0 + 16, XPAL["violet_hi"])
    draw_text(img, rx0 + 11, ry0 + 26, "+1", PAL["gold_bright"], PAL["void"])
    draw_crown(img, rx0 + 27, ry0 + 27)

    # Chunky green "PLAY / BATTLE" button with crossed mine/sword icon (wordless!)
    bx0, by0, bx1, by1 = sx0 + 5, sy0 + 109, sx1 - 5, sy1 - 5
    rect(img, bx0, by0, bx1, by1, PAL["green_void"])
    rect(img, bx0 + 1, by0 + 1, bx1 - 1, by1 - 2, PAL["green_mid"])
    hline(img, bx0 + 1, bx1 - 1, by0 + 1, PAL["green_hi"])
    # Play triangle icon centered
    tcx, tcy = (bx0 + bx1) // 2, (by0 + by1) // 2
    for row in range(-4, 5):
        w_tri = max(1, 5 - abs(row))
        hline(img, tcx - 2, tcx - 2 + w_tri, tcy + row, PAL["gold_bright"])

    return img


# =========================================================================
# PROTOTYPE 2: CARD PACK SELECTION & PACK OPENING ON THE 3D TAVERN TABLE
# =========================================================================
def draw_big_sealed_pack(img, cx, cy, body_col, trim_col, seal_col, icon_kind, hovered=False):
    """Crisp wax-sealed medieval card booster pack lying/floating on the tavern table."""
    y = cy - (4 if hovered else 0)
    pw, ph = 38, 52
    x0, y0 = cx - pw // 2, y - ph // 2
    x1, y1 = x0 + pw, y0 + ph

    # Translucent drop shadow composited cleanly via alpha_over!
    sh = new_canvas(AW, AH)
    rect(sh, x0 + 3, y0 + 5 + (4 if hovered else 0), x1 + 3, y1 + 5 + (4 if hovered else 0), (11, 14, 23, 155))
    img[:] = alpha_over(img, sh)
    # Hover bright gold outline!
    if hovered:
        rect(img, x0 - 2, y0 - 2, x1 + 2, y1 + 2, PAL["gold_bright"])
    # Outer pack body
    rect(img, x0, y0, x1, y1, PAL["void"])
    rect(img, x0 + 1, y0 + 1, x1 - 1, y1 - 1, trim_col)
    rect(img, x0 + 3, y0 + 3, x1 - 3, y1 - 3, body_col)
    # Crimped top & bottom medieval pouch edges
    for cx_c in range(x0 + 2, x1 - 2, 4):
        vline(img, cx_c, y0 + 1, y0 + 5, PAL["void"])
        vline(img, cx_c, y1 - 5, y1 - 1, PAL["void"])
    # Envelope flap V-lines
    line(img, x0 + 3, y0 + 8, cx, y0 + 24, PAL["void"], 1)
    line(img, x1 - 4, y0 + 8, cx, y0 + 24, PAL["void"], 1)
    # Wax seal medallion in center!
    ellipse(img, cx, y0 + 26, 9, 9, PAL["void"])
    ellipse(img, cx, y0 + 26, 8, 8, seal_col)
    ellipse(img, cx, y0 + 25, 6, 6, PAL["gold_mid"] if icon_kind == "buff" else seal_col)
    # Archetype icon inside seal!
    if icon_kind == "scout":
        draw_lantern_256(img, cx, y0 + 26)
    elif icon_kind == "attack":
        draw_mine_256(img, cx, y0 + 26)
    else:  # debuff / arcane
        # Frost/arcane crystal rune
        vline(img, cx, y0 + 21, y0 + 32, PAL["gold_bright"])
        hline(img, cx - 4, cx + 5, y0 + 26, PAL["gold_bright"])
        px(img, cx - 2, y0 + 24, XPAL["violet_hi"])
        px(img, cx + 2, y0 + 28, XPAL["violet_hi"])
        px(img, cx + 2, y0 + 24, XPAL["violet_hi"])
        px(img, cx - 2, y0 + 28, XPAL["violet_hi"])

    # Bottom 3 tiny card-count pips inside pack
    for dx in [-6, 0, 6]:
        rect(img, cx + dx - 1, y1 - 10, cx + dx + 2, y1 - 7, PAL["gold_light"])


def draw_revealed_game_card(img, cx, cy, art_kind, mana_cost, is_new=False, hovered=False):
    """Crisp Mines Leader playable card (exact Game_Cards.aseprite style!) offered from an opened pack."""
    y = cy - (5 if hovered else 0)
    cw, ch = 46, 64
    x0, y0 = cx - cw // 2, y - ch // 2
    x1, y1 = x0 + cw, y0 + ch

    # Translucent drop shadow composited cleanly via alpha_over!
    sh = new_canvas(AW, AH)
    rect(sh, x0 + 3, y0 + 4 + (5 if hovered else 0), x1 + 3, y1 + 4 + (5 if hovered else 0), (11, 14, 23, 160))
    img[:] = alpha_over(img, sh)
    if hovered:
        rect(img, x0 - 2, y0 - 2, x1 + 2, y1 + 2, PAL["gold_bright"])

    # Wooden Mines Leader card frame (matching Game_Cards.aseprite!)
    rect(img, x0, y0, x1, y1, PAL["wood_void"])
    rect(img, x0 + 1, y0 + 1, x1 - 1, y1 - 1, PAL["wood_mid"])
    rect(img, x0 + 2, y0 + 2, x1 - 2, y1 - 2, PAL["wood_warm"])
    # Upper art window
    rect(img, x0 + 4, y0 + 4, x1 - 4, y0 + 36, PAL["navy_deep"])
    # Lower parchment description area
    rect(img, x0 + 4, y0 + 39, x1 - 4, y1 - 4, XPAL["parch_light"])
    hline(img, x0 + 4, x1 - 4, y0 + 38, PAL["wood_dark"])
    # Tiny moss leaves on card frame edges (Game_Cards signature!)
    rect(img, x0, y0 + 14, x0 + 3, y0 + 18, PAL["green_mid"])
    rect(img, x1 - 3, y0 + 26, x1, y0 + 30, PAL["green_hi"])

    # Distinct card art inside art window!
    acx, acy = cx, y0 + 20
    if art_kind == "zipzap":
        rect(img, x0 + 4, y0 + 4, x1 - 4, y0 + 36, PAL["navy_mid"])
        # Bright lightning bolt chaining 2 mines!
        line(img, acx - 12, acy - 8, acx + 2, acy, PAL["gold_bright"], 2)
        line(img, acx + 2, acy, acx - 4, acy + 4, PAL["moon_bright"], 2)
        line(img, acx - 4, acy + 4, acx + 12, acy + 10, PAL["gold_bright"], 2)
        draw_mine_256(img, acx - 10, acy + 6)
        draw_mine_256(img, acx + 10, acy - 6)
    elif art_kind == "frost":
        rect(img, x0 + 4, y0 + 4, x1 - 4, y0 + 36, XPAL["snow_deep"])
        # Bold ice crystal snowflake
        vline(img, acx, acy - 10, acy + 11, XPAL["snow_bright"])
        hline(img, acx - 10, acx + 11, acy, XPAL["snow_bright"])
        line(img, acx - 7, acy - 7, acx + 7, acy + 7, PAL["moon_bright"], 1)
        line(img, acx - 7, acy + 7, acx + 7, acy - 7, PAL["moon_bright"], 1)
        rect(img, acx - 3, acy - 3, acx + 4, acy + 4, XPAL["snow_bright"])
    elif art_kind == "trebuchet":
        rect(img, x0 + 4, y0 + 4, x1 - 4, y0 + 36, PAL["burg_dark"])
        # Medieval trebuchet arm launching fiery mine!
        line(img, acx - 12, acy + 10, acx, acy - 2, PAL["wood_light"], 2)
        line(img, acx + 10, acy + 10, acx, acy - 2, PAL["wood_light"], 2)
        line(img, acx - 10, acy + 6, acx + 10, acy - 10, PAL["gold_mid"], 2)
        draw_mine_256(img, acx + 11, acy - 9)

    # Mana cost badge drawn cleanly ON TOP of art corner (top-right blue mana orb + number)
    rect(img, x1 - 12, y0 + 3, x1 - 3, y0 + 13, PAL["wood_dark"])
    ellipse(img, x1 - 7, y0 + 8, 4.0, 4.0, PAL["moon_bright"])
    draw_text(img, x1 - 8, y0 + 6, str(mana_cost), PAL["void"])

    # Minimal iconographic effect hint on parchment bottom (e.g. mini 3x3 diamond or chain!)
    for dx in range(-8, 9, 4):
        rect(img, cx + dx - 1, y0 + 46, cx + dx + 2, y0 + 49, PAL["wood_mid"] if abs(dx) == 4 else PAL["green_mid"])
    hline(img, x0 + 8, x1 - 8, y0 + 54, PAL["wood_warm"])

    # "NEW" badge if card is newly unlocked!
    if is_new:
        rect(img, x0 + 2, y0 - 7, x0 + 18, y0, PAL["mine_red"])
        draw_text(img, x0 + 4, y0 - 6, "NEW", PAL["gold_bright"])


def build_pack_screens():
    hall_bg = load_rgba_via_magick(os.path.join(UNIFIED_DIR, "scene1b_layers/00_hall_bg_256x144.png"))
    tbl = table_256()
    cnd = candle_256()
    cfl = flame_256(62, 75, 1)

    # Dimmed cozy tavern table backdrop for reward overlay
    base_scene = alpha_over(alpha_over(hall_bg, tbl), cnd)
    # Apply warm dark tavern ambient so the 3 packs / 3 cards POP dramatically!
    h, w, _ = base_scene.shape
    yy, xx = np.mgrid[0:h, 0:w]
    cd = np.sqrt((xx - 128.0) ** 2 + ((yy - 76.0) * 1.1) ** 2)
    cb = bayer_1x(np.clip(1.0 - cd / 145.0, 0.0, 1.0), 8.0, yy, xx)
    lmap = np.array([0.28, 0.30, 0.40], dtype=np.float32) + cb[..., None] * np.array([0.85, 0.65, 0.38], dtype=np.float32)
    dim_bg = base_scene.copy()
    dim_bg[..., :3] = np.round(np.clip((base_scene[..., :3].astype(np.float32) / 255.0) * lmap, 0.0, 1.0) * 255.0).astype(np.uint8)
    dim_bg = alpha_over(dim_bg, cfl)

    # Screen 2A: Pick 1 of 3 Sealed Card Packs (Scout / Attack / Arcane-Debuff)
    s_packs = dim_bg.copy()
    # Clean top banner showing 3->1 choice icon (wordless!)
    rect(s_packs, 86, 8, 170, 22, PAL["wood_void"])
    rect(s_packs, 87, 9, 169, 21, PAL["wood_dark"])
    hline(s_packs, 87, 169, 9, PAL["gold_mid"])
    draw_pack_mini(s_packs, 114, 15, PAL["green_hi"])
    draw_pack_mini(s_packs, 128, 15, PAL["mine_red"])
    draw_pack_mini(s_packs, 142, 15, XPAL["violet_hi"])

    draw_big_sealed_pack(s_packs, 64, 78, PAL["green_dark"], PAL["green_mid"], PAL["green_hi"], "scout", hovered=False)
    draw_big_sealed_pack(s_packs, 128, 78, PAL["burg_dark"], PAL["burg_mid"], PAL["mine_red"], "attack", hovered=True)
    draw_big_sealed_pack(s_packs, 192, 78, PAL["navy_deep"], XPAL["violet_dark"], XPAL["violet_mid"], "arcane", hovered=False)

    # Screen 2B: Opened Pack -> Pick 1 of 3 Revealed Cards (with NEW badge & hover glow!)
    s_cards = dim_bg.copy()
    rect(s_cards, 92, 8, 164, 22, PAL["wood_void"])
    rect(s_cards, 93, 9, 163, 21, PAL["wood_dark"])
    hline(s_cards, 93, 163, 9, PAL["gold_mid"])
    draw_text(s_cards, 118, 13, "+1", PAL["gold_bright"], PAL["void"])
    draw_crown(s_cards, 134, 14)

    draw_revealed_game_card(s_cards, 62, 82, "zipzap", 3, is_new=True, hovered=False)
    draw_revealed_game_card(s_cards, 128, 82, "trebuchet", 3, is_new=True, hovered=True)
    draw_revealed_game_card(s_cards, 194, 82, "frost", 2, is_new=False, hovered=False)

    return s_packs, s_cards


def main():
    print("Building 15-stage Campaign Map + Pack & Card Selection mockups...")
    # Render 24 frames of animated map (pawn steps from stage 4 -> stage 5 & pulses!)
    for f in range(24):
        m = build_campaign_map(progress_stage=5, anim_t=f / 24.0)
        save_png(os.path.join(OUT_DIR, f"map_frames/frame_{f:02d}.png"), upscale_2x(m))
        if f == 14:
            save_png(os.path.join(OUT_DIR, "mockup_campaign_map_15stages.png"), upscale_2x(m))

    s_packs, s_cards = build_pack_screens()
    save_png(os.path.join(OUT_DIR, "mockup_pack_choice.png"), upscale_2x(s_packs))
    save_png(os.path.join(OUT_DIR, "mockup_card_pick.png"), upscale_2x(s_cards))

    # Build a crisp combined 3-panel showcase (or separate HD-scaled previews)
    print("Done! Saved all campaign mockups to", OUT_DIR)

if __name__ == "__main__":
    main()
