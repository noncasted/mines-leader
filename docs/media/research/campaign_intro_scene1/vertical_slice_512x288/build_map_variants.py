#!/usr/bin/env python3
"""
Composites 4 distinct Campaign Map Background Themes (A: Parchment Scroll, B: Tavern-Tower Cross-Section,
C: Snowy Night Climb, D: Tactical Slate & Moss Board) onto our unified 256x144 pixel grid with:
- Clean 15-stage vertical bottom-to-top progression nodes + cleared lantern-flags + active Boss node + pack badges
- Upgraded Right Rival & Battle Info Sidebar (Stage 5/15, Rival Name "GORN", Portrait, 4 HP Hearts,
  3 Key Card Threat Icons, Reward Badge, Play button)
"""

import os
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/map_theme_variants"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
UNIFIED_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/unified_256x144"

sys.path.insert(0, SLICE_DIR)
from build_slice import (
    AW, AH, PAL,
    upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
)
from build_shots_1_2 import XPAL, line
from pipeline_processor import load_rgba_via_magick, save_png, block_medoid_downsample, map_to_palette, despeckle_orphans
from assemble_unified_256x144 import draw_lantern_256, draw_mine_256
from build_campaign_mockups import (
    FONT_3X5, draw_text, draw_crown, draw_skull, draw_pack_mini, draw_scroll_icon, draw_player_pawn,
)

os.makedirs(OUT_DIR, exist_ok=True)

# Extend tiny 3x5 font with letters needed for rival names ("GORN", "HP")
FONT_3X5.update({
    "G": ["111", "1  ", "1 1", "1 1", "111"],
    "O": ["111", "1 1", "1 1", "1 1", "111"],
    "R": ["11 ", "1 1", "11 ", "1 1", "1 1"],
    "H": ["1 1", "1 1", "111", "1 1", "1 1"],
    "P": ["11 ", "1 1", "11 ", "1  ", "1  "],
    "B": ["11 ", "1 1", "11 ", "1 1", "11 "],
    "S": ["111", "1  ", "111", "  1", "111"],
})

def draw_heart(img, cx, cy, col=PAL["mine_red"], hi=PAL["gold_bright"]):
    rect(img, cx - 2, cy - 1, cx + 3, cy + 1, col)
    px(img, cx - 1, cy - 2, col)
    px(img, cx + 1, cy - 2, col)
    rect(img, cx - 1, cy + 1, cx + 2, cy + 2, col)
    px(img, cx, cy + 2, col)
    px(img, cx - 1, cy - 1, hi)

def draw_shield_mini(img, cx, cy):
    rect(img, cx - 3, cy - 3, cx + 4, cy + 1, PAL["steel_light"])
    rect(img, cx - 2, cy - 2, cx + 3, cy + 1, PAL["steel_mid"])
    rect(img, cx - 2, cy + 1, cx + 3, cy + 3, PAL["steel_light"])
    px(img, cx, cy + 3, PAL["steel_mid"])
    vline(img, cx, cy - 2, cy + 2, PAL["gold_mid"])
    hline(img, cx - 2, cx + 3, cy - 1, PAL["gold_mid"])

def draw_blacksmith_portrait(img, x0, y0, x1, y1):
    """Crisp iconic portrait of Act I Boss: Forgemaster Gorn (horned/leather blacksmith with glowing ember eyes)."""
    rect(img, x0, y0, x1, y1, PAL["burg_dark"])
    # Subtle warm forge firelight glow behind him
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 2
    ellipse(img, cx, cy + 6, 20, 14, PAL["wood_mid"])
    # Huge broad armored/leather apron shoulders
    ellipse(img, cx, y1 + 2, 22, 16, PAL["steel_dark"])
    ellipse(img, cx, y1 + 1, 18, 13, PAL["wood_dark"])
    # Leather apron straps & steel shoulder pauldrons
    rect(img, cx - 18, y1 - 12, cx - 10, y1, PAL["steel_mid"])
    rect(img, cx + 10, y1 - 12, cx + 18, y1, PAL["steel_mid"])
    rect(img, cx - 9, y1 - 11, cx + 9, y1, PAL["wood_mid"])
    hline(img, cx - 9, cx + 9, y1 - 11, PAL["gold_mid"])
    # Grizzled blacksmith head
    ellipse(img, cx, cy - 4, 10, 11, PAL["skin_shadow"])
    ellipse(img, cx, cy - 5, 8.5, 9.5, PAL["skin_mid"])
    # Thick soot-dark braided beard + brass beard rings!
    ellipse(img, cx, cy + 5, 11, 8, PAL["void"])
    ellipse(img, cx, cy + 4, 9, 6, PAL["slate_dark"])
    rect(img, cx - 5, cy + 8, cx - 3, cy + 10, PAL["gold_mid"])
    rect(img, cx + 3, cy + 8, cx + 5, cy + 10, PAL["gold_mid"])
    # Heavy iron brow/forge visor + fierce glowing eyes!
    rect(img, cx - 11, cy - 15, cx + 11, cy - 8, PAL["steel_dark"])
    rect(img, cx - 10, cy - 14, cx + 10, cy - 10, PAL["steel_mid"])
    hline(img, cx - 9, cx + 9, cy - 13, PAL["steel_light"])
    rect(img, cx - 7, cy - 7, cx - 2, cy - 5, PAL["void"])
    rect(img, cx + 2, cy - 7, cx + 7, cy - 5, PAL["void"])
    rect(img, cx - 5, cy - 6, cx - 3, cy - 5, PAL["flame_mid"])
    rect(img, cx + 3, cy - 6, cx + 5, cy - 5, PAL["flame_mid"])
    # Nose
    rect(img, cx - 1, cy - 4, cx + 2, cy, PAL["skin_light"])


def draw_rival_sidebar(frame, progress_stage=5):
    """Right pinned HUD sidebar (x=184..256) showing Stage Progress + Selected Rival & Battle Info!"""
    sx0, sx1 = 184, AW
    rect(frame, sx0, 0, sx1, AH, PAL["void"])
    rect(frame, sx0 + 1, 1, sx1 - 1, AH - 1, PAL["navy_deep"])
    vline(frame, sx0 + 1, 1, AH - 1, PAL["wood_warm"])

    # Vertical progress bar rail (x=187..190)
    ry0, ry1 = 18, 136
    rect(frame, sx0 + 3, ry0, sx0 + 6, ry1, PAL["void"])
    fill_h = int((progress_stage / 15.0) * (ry1 - ry0))
    rect(frame, sx0 + 4, ry1 - fill_h, sx0 + 5, ry1, PAL["green_hi"])
    rect(frame, sx0 + 2, ry1 - fill_h - 1, sx0 + 7, ry1 - fill_h + 2, PAL["gold_bright"])

    hx0 = sx0 + 9
    # Header: "5/15  GORN"
    rect(frame, hx0, 4, sx1 - 4, 15, PAL["wood_dark"])
    hline(frame, hx0, sx1 - 4, 4, PAL["gold_mid"])
    draw_text(frame, hx0 + 3, 7, "5/15", PAL["gold_bright"], PAL["void"])
    draw_text(frame, hx0 + 27, 7, "GORN", PAL["bone"], PAL["void"])

    # Rival Portrait Box (Boss #5 Forgemaster Gorn!)
    px0, py0, px1, py1 = hx0, 18, sx1 - 4, 62
    rect(frame, px0 - 1, py0 - 1, px1 + 1, py1 + 1, PAL["mine_red"])
    draw_blacksmith_portrait(frame, px0, py0, px1, py1)
    # Tiny Boss crown badge in top-left of portrait
    draw_crown(frame, px0 + 6, py0 + 5)

    # Battle Info Box: Rival HP (4 Hearts) + 3 Signature Deck Card Threats!
    bx0, by0, bx1, by1 = hx0, 66, sx1 - 4, 108
    rect(frame, bx0, by0, bx1, by1, PAL["wood_void"])
    rect(frame, bx0 + 1, by0 + 1, bx1 - 1, by1 - 1, PAL["wood_dark"])
    # Row 1: Enemy HP (4 hearts!)
    for i in range(4):
        draw_heart(frame, bx0 + 10 + i * 11, by0 + 8)
    hline(frame, bx0 + 4, bx1 - 4, by0 + 14, PAL["wood_mid"])
    # Row 2: 3 Key Deck Card Threat Mini-Icons (Trebuchet Mine, Shield, Excavator/Bomb)
    for ix, kind in [(bx0 + 11, "mine"), (bx0 + 29, "shield"), (bx0 + 47, "pack")]:
        rect(frame, ix - 7, by0 + 18, ix + 8, by0 + 36, PAL["void"])
        rect(frame, ix - 6, by0 + 19, ix + 7, by0 + 35, PAL["navy_mid"] if kind != "pack" else PAL["burg_dark"])
        if kind == "mine":
            draw_mine_256(frame, ix, by0 + 27)
        elif kind == "shield":
            draw_shield_mini(frame, ix, by0 + 27)
        else:
            draw_pack_mini(frame, ix, by0 + 27, PAL["mine_red"])

    # Big Green PLAY button at bottom!
    px0_b, py0_b, px1_b, py1_b = hx0, 113, sx1 - 4, 138
    rect(frame, px0_b, py0_b, px1_b, py1_b, PAL["green_void"])
    rect(frame, px0_b + 1, py0_b + 1, px1_b - 1, py1_b - 2, PAL["green_mid"])
    hline(frame, px0_b + 1, px1_b - 1, py0_b + 1, PAL["green_hi"])
    tcx, tcy = (px0_b + px1_b) // 2, (py0_b + py1_b) // 2
    for row in range(-5, 6):
        w_tri = max(1, 6 - abs(row))
        hline(frame, tcx - 2, tcx - 2 + w_tri, tcy + row, PAL["gold_bright"])


def composite_map_variant(bg_raw_path, nodes, light_bg=False):
    """
    Takes a raw generated map background plate, processes it cleanly through our unified 256x144
    Master Palette pipeline into the 184x144 left/center map viewport, draws a crisp 15-stage
    bottom-to-top progression path (showing stages 1-15 overview so user sees the full vibe),
    and attaches the Rival Battle Info Sidebar!
    """
    raw = load_rgba_via_magick(bg_raw_path)
    # Center-crop/fit nicely to 184x144 aspect (4:3-ish) so artwork isn't squashed!
    rh, rw, _ = raw.shape
    target_aspect = 184.0 / 144.0
    crop_w = int(round(rh * target_aspect))
    x0 = max(0, (rw - crop_w) // 2)
    cropped = raw[:, x0:x0 + crop_w]

    ds = block_medoid_downsample(cropped, 184, AH)
    mapped = map_to_palette(ds)
    cleaned = despeckle_orphans(mapped, passes=1)
    cleaned[..., 3] = 255

    # Slight soft darkening on very bright spots or subtle vignette so glowing nodes pop crisply
    frame = new_canvas(AW, AH)
    frame[0:AH, 0:184] = cleaned

    progress_stage = 5
    pack_stages = {2, 4, 7, 9, 12, 14}
    boss_stages = {5, 10, 15}

    # Draw subtle path line with dark outline so it reads on BOTH light parchment and dark slate!
    for i in range(len(nodes) - 1):
        x0_n, y0_n = nodes[i]
        x1_n, y1_n = nodes[i + 1]
        cleared = (i + 1) < progress_stage
        col = PAL["gold_bright"] if cleared else (XPAL["violet_hi"] if i >= 9 else (PAL["wood_dark"] if light_bg else XPAL["snow_light"]))
        steps = max(abs(x1_n - x0_n), abs(y1_n - y0_n))
        for s in range(0, steps, 4):
            t = s / max(1, steps)
            tx = int(round(x0_n + (x1_n - x0_n) * t))
            ty = int(round(y0_n + (y1_n - y0_n) * t))
            rect(frame, tx - 1, ty - 1, tx + 2, ty + 2, PAL["void"])
            px(frame, tx, ty, col)

    # Draw nodes (1..15 climbing bottom to top!)
    for idx, (nx, ny) in enumerate(nodes):
        s_num = idx + 1
        is_boss = s_num in boss_stages
        is_pack = s_num in pack_stages
        r = 6 if is_boss else 4

        if s_num < progress_stage:
            ellipse(frame, nx, ny, r + 1, r + 1, PAL["void"])
            ellipse(frame, nx, ny, r, r, PAL["green_mid"])
            px(frame, nx, ny - 1, PAL["gold_bright"])
            px(frame, nx, ny, PAL["moon_bright"])
        elif s_num == progress_stage:
            ellipse(frame, nx, ny, r + 3, r + 3, PAL["gold_bright"])
            ellipse(frame, nx, ny, r + 1, r + 1, PAL["void"])
            ellipse(frame, nx, ny, r, r, PAL["gold_mid"])
            draw_skull(frame, nx, ny, PAL["void"], PAL["gold_bright"])
            # Player pawn standing right beside/on active Stage 5!
            draw_player_pawn(frame, nx - 12, ny + 2, bob=0)
        else:
            ring = XPAL["violet_hi"] if s_num == 15 else (PAL["mine_red"] if is_boss else PAL["void"])
            fill = XPAL["violet_mid"] if s_num == 15 else (PAL["burg_mid"] if is_boss else PAL["slate_dark"])
            ellipse(frame, nx, ny, r + 1, r + 1, ring)
            ellipse(frame, nx, ny, r, r, fill)
            if s_num == 15:
                draw_crown(frame, nx, ny - 4, PAL["gold_mid"], PAL["gold_bright"])
                px(frame, nx - 1, ny + 1, PAL["bone"])
                px(frame, nx + 1, ny + 1, PAL["bone"])
            elif is_boss:
                draw_skull(frame, nx, ny, PAL["bone"], PAL["void"])
            else:
                px(frame, nx, ny, XPAL["violet_hi"] if s_num > 10 else PAL["wax_light"])

        if is_pack and s_num >= progress_stage:
            seal = PAL["green_hi"] if s_num <= 5 else (PAL["mine_red"] if s_num <= 10 else XPAL["violet_hi"])
            draw_pack_mini(frame, nx + 9, ny + 2, seal)

    # Subtle scroll-up arrow hint at top of map viewport
    for i in range(3):
        hline(frame, 92 - i, 93 + i, 3 + i, PAL["gold_bright"])

    draw_rival_sidebar(frame, progress_stage=5)
    return frame


def main():
    # Winding bottom-to-top 15-stage path tuned to each background's visual landmarks!
    path_generic = [
        # Act I (Bottom: Stages 1..5)
        (88, 132), (62, 122), (112, 114), (72, 104), (104, 94),
        # Act II (Middle: Stages 6..10)
        (126, 82), (88, 74), (56, 66), (96, 58), (124, 48),
        # Act III (Top: Stages 11..15)
        (84, 40), (58, 32), (112, 26), (76, 18), (94, 12),
    ]
    # Floor-aligned S-curve specifically for B (3-story Tavern Cross-Section)
    path_tavern = [
        # 1st floor (y=118..126)
        (46, 124), (72, 122), (96, 124), (120, 122), (142, 118),
        # 2nd floor (y=78..88)
        (138, 86), (114, 82), (92, 86), (68, 82), (48, 78),
        # 3rd floor attic spire (y=42..52)
        (54, 48), (78, 46), (102, 48), (124, 44), (92, 34),
    ]

    variants = [
        ("A_parchment_scroll",     "parchment_map_bg_1798015773997.jpg",            path_generic, True),
        ("B_tavern_cross_section", "tavern_tower_cross_section_plate_1798015773010.jpg", path_tavern,  False),
        ("C_snowy_night_climb",    "snowy_night_climb_map_plate_1798015783165.jpg", path_generic, False),
        ("D_tactical_slate_moss",  "tactical_stone_moss_board_map_1798015766167.jpg", path_generic, False),
    ]

    for name, fname, path, is_light in variants:
        comp = composite_map_variant(os.path.join(ART_DIR, fname), path, light_bg=is_light)
        # Save crisp 4x nearest-neighbor (1024x576) for razor-sharp Lightbox comparison!
        up4 = np.repeat(np.repeat(comp, 4, axis=0), 4, axis=1)
        save_png(os.path.join(OUT_DIR, f"{name}.png"), up4)
        print("Saved", name)

if __name__ == "__main__":
    main()
