#!/usr/bin/env python3
"""
Vertical Bottom-to-Top Scrolling Campaign Map Prototype (Unified 256x144 pixel grid -> 2x/4x crisp output):
- Left/Center Viewport (x=0..188, y=0..144): Smoothly scrolls a tall 188x480 vertical tavern-tower map
  from Bottom (Stage 1: Cozy 1st Floor Tavern Hall) -> Middle (Stages 6-10: Shadowy 2nd Floor Gallery)
  -> Top (Stages 11-15: Cursed Attic Spire & Innkeeper Boss Throne!).
- Right Pinned HUD Sidebar (x=188..256):
  - Vertical progress rail (1..15)
  - Stage counter (5/15)
  - Goofy Rustic Uncle portrait (reacts dynamically as you scroll into cursed upper floors!)
  - Unlock / Pack reward preview for selected stage
  - Crisp PLAY button
"""

import math
import os
import sys
import numpy as np

OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_map_256x144"
UNIFIED_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/unified_256x144"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"

sys.path.insert(0, SLICE_DIR)
from build_slice import (
    AW, AH, PAL,
    upscale_2x, new_canvas, rect, px, ellipse, hline, vline, alpha_over,
)
from build_shots_1_2 import XPAL, line
from pipeline_processor import load_rgba_via_magick, save_png, block_medoid_downsample
from assemble_unified_256x144 import draw_lantern_256, draw_mine_256
from build_campaign_mockups import (
    draw_text, draw_crown, draw_skull, draw_pack_mini, draw_scroll_icon, draw_player_pawn,
)

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.join(OUT_DIR, "frames"), exist_ok=True)

MAP_W = 188
MAP_H = 480  # 3 floors x 160px tall each -> smooth bottom-to-top scroll!


def draw_padlock(img, cx, cy, col=PAL["gold_mid"]):
    rect(img, cx - 3, cy - 1, cx + 4, cy + 4, PAL["void"])
    rect(img, cx - 2, cy, cx + 3, cy + 3, col)
    rect(img, cx - 2, cy - 4, cx + 3, cy - 1, PAL["steel_light"])
    rect(img, cx - 1, cy - 3, cx + 2, cy - 1, PAL["void"])
    px(img, cx, cy + 1, PAL["void"])


def draw_stairs_up(img, cx, cy, col_wood=PAL["wood_mid"], col_hi=PAL["wood_light"]):
    """Crisp wooden/stone staircase icon marking the climb to the next tavern floor."""
    rect(img, cx - 10, cy - 7, cx + 11, cy + 8, PAL["void"])
    for step in range(4):
        sy = cy + 5 - step * 3
        sw = 9 - step
        rect(img, cx - sw, sy, cx + sw + 1, sy + 2, col_wood)
        hline(img, cx - sw, cx + sw + 1, sy, col_hi)


def build_tall_map(progress_stage=5, pulse=0):
    """
    Build the full 188x480 scrollable vertical tavern-tower map!
    Bottom (y=320..480) = Floor I (Stages 1-5, Cozy Tavern Hall, warm amber wood/parchment)
    Middle (y=160..320) = Floor II (Stages 6-10, 2nd Floor Gallery, cool slate-blue stone & arches)
    Top    (y=0..160)   = Floor III (Stages 11-15, Cursed Attic Spire, deep indigo & violet runes!)
    """
    m = new_canvas(MAP_W, MAP_H)

    # Outer dark wooden frame rails along left & right edges of the vertical scroll
    rect(m, 0, 0, MAP_W, MAP_H, PAL["wood_void"])
    rect(m, 3, 0, MAP_W - 3, MAP_H, PAL["wood_dark"])
    vline(m, 4, 0, MAP_H, PAL["wood_warm"])
    vline(m, MAP_W - 5, 0, MAP_H, PAL["wood_warm"])
    # Repeating brass rivets along the vertical scroll rail
    for ry in range(10, MAP_H, 24):
        rect(m, 1, ry, 3, ry + 2, PAL["gold_dark"])
        rect(m, MAP_W - 3, ry, MAP_W - 1, ry + 2, PAL["gold_dark"])

    ix0, ix1 = 7, MAP_W - 7  # inner map width = 174px

    # --- FLOOR III (TOP: y=0..160) — CURSED ATTIC SPIRE (Stages 11..15) ---
    rect(m, ix0, 0, ix1, 160, PAL["navy_deep"])
    # Pointed attic spire roof shadows in top corners
    for row in range(38):
        inset = max(0, 38 - row)
        hline(m, ix0, ix0 + inset, row, PAL["void"])
        hline(m, ix1 - inset, ix1, row, PAL["void"])
    # Subtle stone brick bands
    for y in range(20, 158, 12):
        hline(m, ix0, ix1, y, PAL["void"])
        off = ((y // 12) % 2) * 10
        for x in range(ix0 + off, ix1, 20):
            vline(m, x, y, y + 12, PAL["void"])
    # Glowing eerie violet altar halo around Stage 15 Boss Peak (cx=94, cy=36)
    ellipse(m, 94, 36, 36, 22, XPAL["violet_dark"])
    ellipse(m, 94, 36, 22, 14, (74, 37, 122, 255))
    # Subtle violet arcane runes carved on side walls
    for rx, ry in [(22, 74), (166, 74), (24, 128), (164, 128)]:
        vline(m, rx, ry - 4, ry + 5, XPAL["violet_mid"])
        px(m, rx + 2, ry - 2, XPAL["violet_hi"])
        px(m, rx - 2, ry + 2, XPAL["violet_hi"])
    # Act III label
    rect(m, ix0 + 3, 142, ix0 + 23, 153, PAL["void"])
    draw_text(m, ix0 + 6, 145, "III", XPAL["violet_hi"])

    # Floor divider II -> III (heavy iron ceiling/floor beam at y=156..164)
    rect(m, ix0, 156, ix1, 164, PAL["steel_dark"])
    hline(m, ix0, ix1, 156, PAL["void"])
    hline(m, ix0, ix1, 157, PAL["steel_mid"])
    hline(m, ix0, ix1, 163, PAL["void"])

    # --- FLOOR II (MIDDLE: y=164..320) — SHADOWY 2ND FLOOR GALLERY (Stages 6..10) ---
    rect(m, ix0, 164, ix1, 320, PAL["slate_dark"])
    rect(m, ix0 + 2, 166, ix1 - 2, 318, XPAL["snow_deep"])
    # Gothic arched gallery windows / alcoves along left and right sides
    for ay in [198, 254, 300]:
        for ax in [24, 164]:
            ellipse(m, ax, ay - 6, 10, 8, PAL["navy_deep"])
            rect(m, ax - 10, ay - 6, ax + 10, ay + 10, PAL["navy_deep"])
            ellipse(m, ax, ay - 6, 7, 6, PAL["navy_mid"])
            rect(m, ax - 7, ay - 6, ax + 7, ay + 8, PAL["navy_mid"])
            vline(m, ax, ay - 12, ay + 8, PAL["void"])
            hline(m, ax - 7, ax + 7, ay, PAL["void"])
    # Blue gallery rug / runner down center
    rect(m, 64, 166, 124, 318, PAL["navy_mid"])
    vline(m, 66, 166, 318, PAL["slate_light"])
    vline(m, 122, 166, 318, PAL["slate_light"])
    rect(m, ix0 + 3, 302, ix0 + 19, 313, PAL["navy_deep"])
    draw_text(m, ix0 + 6, 305, "II", XPAL["snow_bright"])

    # Floor divider I -> II (heavy oak ceiling beam at y=316..324)
    rect(m, ix0, 316, ix1, 324, PAL["wood_mid"])
    hline(m, ix0, ix1, 316, PAL["wood_void"])
    hline(m, ix0, ix1, 317, PAL["wood_light"])
    hline(m, ix0, ix1, 323, PAL["wood_void"])

    # --- FLOOR I (BOTTOM: y=324..480) — COZY 1ST FLOOR TAVERN HALL (Stages 1..5) ---
    rect(m, ix0, 324, ix1, 480, XPAL["parch_dark"])
    rect(m, ix0 + 2, 326, ix1 - 2, 476, XPAL["parch_mid"])
    rect(m, ix0 + 4, 328, ix1 - 4, 474, XPAL["parch_light"])
    # Cozy wooden tavern tables sketched along margins of Floor I
    for tx, ty in [(22, 434), (154, 412), (22, 366), (156, 356)]:
        rect(m, tx, ty, tx + 18, ty + 12, PAL["wood_warm"])
        rect(m, tx + 1, ty + 1, tx + 17, ty + 11, PAL["wood_mid"])
        rect(m, tx + 5, ty + 1, tx + 13, ty + 11, PAL["green_mid"])
    # Entrance archway mat at very bottom (Stage 1 starts here!)
    rect(m, 72, 466, 116, 476, PAL["wood_dark"])
    rect(m, 75, 468, 113, 475, PAL["burg_mid"])
    rect(m, ix0 + 3, 460, ix0 + 15, 471, PAL["wood_dark"])
    draw_text(m, ix0 + 7, 463, "I", PAL["gold_bright"])

    # 15 Stage coordinates climbing bottom-to-top in a natural winding S-path!
    nodes = [
        # Floor I (Bottom: Stages 1..5)
        (94, 452),   # 1: Drunkard (Entrance)
        (56, 422),   # 2: Bard (+ Pack)
        (128, 396),  # 3: Hunter
        (68, 368),   # 4: Goblin Scavenger (+ Pack)
        (118, 340),  # 5: ACT I BOSS — Blacksmith (+ Cutscene + Stairs Up!)
        # Floor II (Middle: Stages 6..10)
        (118, 298),  # 6: Alchemist
        (62, 270),   # 7: Thunder Mage (+ Pack)
        (128, 244),  # 8: Frost Witch
        (66, 214),   # 9: Shadow Thief (+ Pack)
        (94, 184),   # 10: ACT II BOSS — Inquisitor (+ Twist Cutscene + Iron Stairs!)
        # Floor III (Top: Stages 11..15)
        (94, 140),   # 11: Pyromancer
        (56, 114),   # 12: Necromancer (+ Pack)
        (132, 92),   # 13: Rift Keeper
        (64, 68),    # 14: Mirror Self (+ Pack)
        (94, 36),    # 15: FINAL BOSS — Innkeeper Demon!
    ]

    pack_stages = {2, 4, 7, 9, 12, 14}
    boss_stages = {5, 10, 15}

    # Draw winding dotted path from Stage 1 UP to Stage 15
    for i in range(len(nodes) - 1):
        x0, y0 = nodes[i]
        x1, y1 = nodes[i + 1]
        cleared = (i + 1) < progress_stage
        col = PAL["gold_dark"] if cleared else (XPAL["violet_hi"] if i >= 9 else (XPAL["snow_light"] if i >= 4 else PAL["wood_warm"]))
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(0, steps, 5):
            t = s / max(1, steps)
            tx = int(round(x0 + (x1 - x0) * t))
            ty = int(round(y0 + (y1 - y0) * t))
            rect(m, tx - 1, ty - 1, tx + 2, ty + 2, col)

    # Stairs + Cutscene Scroll gates between Floors I->II and II->III!
    draw_stairs_up(m, 118, 320, PAL["wood_mid"], PAL["wood_light"])
    draw_scroll_icon(m, 134, 320)
    if progress_stage <= 5:
        draw_padlock(m, 102, 320, PAL["gold_mid"])

    draw_stairs_up(m, 94, 160, PAL["steel_mid"], PAL["steel_light"])
    draw_scroll_icon(m, 110, 160)
    if progress_stage <= 10:
        draw_padlock(m, 78, 160, XPAL["violet_hi"])

    # Draw all 15 Stage Nodes + Unlock Milestone Cards/Packs alongside the path!
    for idx, (nx, ny) in enumerate(nodes):
        s_num = idx + 1
        is_boss = s_num in boss_stages
        is_pack = s_num in pack_stages
        r = 8 if is_boss else 6

        if s_num < progress_stage:
            # Cleared node: green shield + Mines Leader glowing lantern!
            ellipse(m, nx, ny, r + 1, r + 1, PAL["void"])
            ellipse(m, nx, ny, r, r, PAL["green_mid"])
            draw_lantern_256(m, nx, ny - 1)
        elif s_num == progress_stage:
            # Current active node: bright pulsing gold ring!
            ellipse(m, nx, ny, r + 3 + pulse, r + 3 + pulse, PAL["gold_bright"])
            ellipse(m, nx, ny, r + 1, r + 1, PAL["void"])
            ellipse(m, nx, ny, r, r, PAL["gold_mid"])
            if is_boss:
                draw_skull(m, nx, ny, PAL["void"], PAL["gold_bright"])
            else:
                draw_text(m, nx - (1 if s_num < 10 else 3), ny - 2, str(s_num), PAL["void"])
        else:
            # Future locked stage
            ring = XPAL["violet_hi"] if s_num == 15 else (PAL["mine_red"] if is_boss else PAL["void"])
            fill = XPAL["violet_mid"] if s_num == 15 else (PAL["burg_mid"] if is_boss else PAL["slate_dark"])
            ellipse(m, nx, ny, r + 1, r + 1, ring)
            ellipse(m, nx, ny, r, r, fill)
            if s_num == 15:
                draw_crown(m, nx, ny - 5, PAL["gold_mid"], PAL["gold_bright"])
                draw_skull(m, nx, ny + 1, PAL["bone"], PAL["void"])
            elif is_boss:
                draw_skull(m, nx, ny, PAL["bone"], PAL["void"])
            else:
                col_t = XPAL["violet_hi"] if s_num > 10 else PAL["wax_light"]
                draw_text(m, nx - (1 if s_num < 10 else 3), ny - 2, str(s_num), col_t)

        # Draw visible Unlock Card Pack badge sitting on a small shelf/banner next to Pack stages!
        if is_pack:
            side = 1 if nx < 94 else -1
            bx = nx + side * 22
            by = ny
            # Connector line to unlock badge
            hline(m, min(nx + side * 8, bx), max(nx + side * 8, bx), by, PAL["gold_dark"] if s_num < progress_stage else PAL["wood_mid"])
            # Small unlock plaque
            rect(m, bx - 10, by - 7, bx + 11, by + 8, PAL["void"])
            rect(m, bx - 9, by - 6, bx + 10, by + 7, PAL["green_void"] if s_num < progress_stage else PAL["wood_dark"])
            seal = PAL["green_hi"] if s_num <= 5 else (PAL["mine_red"] if s_num <= 10 else XPAL["violet_hi"])
            draw_pack_mini(m, bx - 3, by, seal)
            draw_text(m, bx + 3, by - 2, "+", PAL["gold_bright"])

    return m, nodes


def render_viewport(tall_map, nodes, scroll_y, progress_stage, uncle_portraits, pawn_pos=None, pulse=0):
    """Composite the scrolled 188x144 vertical viewport + pinned 68x144 right HUD sidebar onto 256x144."""
    frame = new_canvas(AW, AH)
    sy = int(np.clip(round(scroll_y), 0, MAP_H - AH))

    # Draw scrolled map slice (x=0..188)
    view = tall_map[sy:sy + AH, 0:MAP_W].copy()

    # Draw player pawn in map space (if visible in current viewport!)
    if pawn_pos is not None:
        px_m, py_m = pawn_pos
        vy = py_m - sy
        if -12 <= vy <= AH + 12:
            draw_player_pawn(view, px_m, vy, bob=pulse)

    # Subtle top/bottom scroll-edge shadows inside map viewport to signal vertical scrollability!
    if sy > 4:
        sh_top = new_canvas(MAP_W, AH)
        rect(sh_top, 5, 0, MAP_W - 5, 7, (11, 14, 23, 130))
        view = alpha_over(view, sh_top)
        # Tiny upward scroll chevron hint at top-center
        for i in range(3):
            hline(view, 94 - i, 95 + i, 2 + i, PAL["gold_bright"])
    if sy < MAP_H - AH - 4:
        sh_bot = new_canvas(MAP_W, AH)
        rect(sh_bot, 5, AH - 7, MAP_W - 5, AH, (11, 14, 23, 130))
        view = alpha_over(view, sh_bot)
        for i in range(3):
            hline(view, 94 - i, 95 + i, AH - 3 - i, PAL["gold_bright"])

    frame[0:AH, 0:MAP_W] = view

    # --- RIGHT PINNED SIDEBAR HUD (x=188..256) ---
    sx0, sx1 = MAP_W, AW
    rect(frame, sx0, 0, sx1, AH, PAL["void"])
    rect(frame, sx0 + 1, 1, sx1 - 1, AH - 1, PAL["navy_deep"])
    vline(frame, sx0 + 1, 1, AH - 1, PAL["wood_warm"])

    # Vertical Floor Progress Rail along left inner edge of sidebar (x=192..195, y=18..134)
    rail_y0, rail_y1 = 22, 134
    rect(frame, sx0 + 4, rail_y0, sx0 + 7, rail_y1, PAL["void"])
    # Filled progress from bottom up!
    fill_h = int((progress_stage / 15.0) * (rail_y1 - rail_y0))
    rect(frame, sx0 + 5, rail_y1 - fill_h, sx0 + 6, rail_y1, PAL["green_hi"])
    # Current camera viewport indicator tick on the rail!
    cam_norm = 1.0 - (sy / float(MAP_H - AH))  # 0=bottom, 1=top
    cam_y = int(rail_y1 - cam_norm * (rail_y1 - rail_y0))
    rect(frame, sx0 + 3, cam_y - 2, sx0 + 8, cam_y + 3, PAL["gold_bright"])

    # Top progress header ("5/15")
    hx0 = sx0 + 10
    rect(frame, hx0, 4, sx1 - 4, 17, PAL["wood_dark"])
    hline(frame, hx0, sx1 - 4, 4, PAL["gold_mid"])
    draw_crown(frame, hx0 + 7, 9)
    draw_text(frame, hx0 + 16, 8, f"{progress_stage}/15", PAL["gold_bright"], PAL["void"])

    # Uncle Portrait (reacts live to which floor camera is looking at: cheerful on Floor I, nervous on Floor II/III!)
    px0, py0, px1, py1 = hx0, 21, sx1 - 4, 67
    rect(frame, px0 - 1, py0 - 1, px1 + 1, py1 + 1, XPAL["violet_hi"] if sy < 110 else PAL["wood_warm"])
    rect(frame, px0, py0, px1, py1, XPAL["violet_dark"] if sy < 110 else PAL["navy_mid"])
    portrait = uncle_portraits["nervous"] if sy < 175 else uncle_portraits["wink"]
    frame[py0:py1, px0:px1] = alpha_over(frame[py0:py1, px0:px1], portrait)

    # Next Unlock / Boss Preview box
    ux0, uy0, ux1, uy1 = hx0, 72, sx1 - 4, 111
    rect(frame, ux0, uy0, ux1, uy1, PAL["wood_void"])
    rect(frame, ux0 + 1, uy0 + 1, ux1 - 1, uy1 - 1, PAL["wood_dark"])
    # Show unlocked/next pack reward + boss skull icon
    draw_pack_mini(frame, ux0 + 13, uy0 + 14, PAL["green_hi"])
    draw_pack_mini(frame, ux0 + 25, uy0 + 12, PAL["mine_red"])
    draw_pack_mini(frame, ux0 + 37, uy0 + 14, XPAL["violet_hi"])
    draw_text(frame, ux0 + 10, uy0 + 27, "+1", PAL["gold_bright"], PAL["void"])
    draw_scroll_icon(frame, ux0 + 34, uy0 + 29)

    # Big Green PLAY button at bottom of sidebar
    bx0, by0, bx1, by1 = hx0, 116, sx1 - 4, 138
    rect(frame, bx0, by0, bx1, by1, PAL["green_void"])
    rect(frame, bx0 + 1, by0 + 1, bx1 - 1, by1 - 2, PAL["green_mid"])
    hline(frame, bx0 + 1, bx1 - 1, by0 + 1, PAL["green_hi"])
    tcx, tcy = (bx0 + bx1) // 2, (by0 + by1) // 2
    for row in range(-4, 5):
        w_tri = max(1, 5 - abs(row))
        hline(frame, tcx - 2, tcx - 2 + w_tri, tcy + row, PAL["gold_bright"])

    return frame


def main():
    # Load Uncle portraits (wink for Floor I, nervous for Floor II/III!)
    def crop_uncle(fname):
        full = load_rgba_via_magick(os.path.join(UNIFIED_DIR, "scene1b_layers", fname))
        head = full[22:72, 82:136]
        return block_medoid_downsample(head, 54, 46)

    portraits = {
        "wink": crop_uncle("01_mentor_wink_256x144.png"),
        "nervous": crop_uncle("01_mentor_nervous_256x144.png"),
    }

    tall0, nodes = build_tall_map(progress_stage=5, pulse=0)
    tall1, _ = build_tall_map(progress_stage=5, pulse=1)

    # Save full tall map overview (188x480 upscaled 2x) for reference
    save_png(os.path.join(OUT_DIR, "full_vertical_map_tall.png"), upscale_2x(tall0))

    # Build 96 frames (6.0 seconds @ 16fps):
    # 0..18:  Start at Bottom (Floor I, Stages 1-5) — player pawn hops from Stage 4 -> Stage 5 Boss!
    # 19..56: Smooth vertical scroll UP through Floor II (6-10) -> Floor III (11-15 Boss Spire!) — Uncle turns nervous!
    # 57..72: Pause at Peak (Stage 15 Final Boss pulsing in violet attic)
    # 73..95: Smooth scroll back DOWN to active Stage 5 (ready to play!)
    max_scroll = MAP_H - AH  # 336
    p4, p5 = nodes[3], nodes[4]
    focus_scroll = max(0, min(max_scroll, p5[1] - 76))  # centers Stage 5 + stairs + Floor II teaser cleanly!

    for f in range(96):
        pulse = 1 if (f // 6) % 2 == 0 else 0
        tmap = tall1 if pulse else tall0

        if f < 22:
            # Start near bottom (Floor I) and smoothly follow pawn hopping 4 -> 5 up to focus_scroll!
            u = min(1.0, f / 14.0)
            ease = u * u * (3.0 - 2.0 * u)
            scroll_y = max_scroll + (focus_scroll - max_scroll) * ease
            px_c = int(round(p4[0] + (p5[0] - p4[0]) * u))
            py_c = int(round(p4[1] + (p5[1] - p4[1]) * u - math.sin(u * math.pi) * 8)) - 4
        elif f < 58:
            # Smooth ease-in-out scroll UP to peek at Floor II & Floor III (Stage 15 Boss Spire!)
            u = (f - 22) / 36.0
            ease = u * u * (3.0 - 2.0 * u)
            scroll_y = focus_scroll * (1.0 - ease)
            px_c, py_c = p5[0], p5[1] - 4
        elif f < 72:
            scroll_y = 0.0  # Peak (Floor III, Stage 15 Boss!)
            px_c, py_c = p5[0], p5[1] - 4
        else:
            u = (f - 72) / 23.0
            ease = u * u * (3.0 - 2.0 * u)
            scroll_y = focus_scroll * ease
            px_c, py_c = p5[0], p5[1] - 4

        vp = render_viewport(tmap, nodes, scroll_y, progress_stage=5, uncle_portraits=portraits, pawn_pos=(px_c, py_c), pulse=pulse)
        save_png(os.path.join(OUT_DIR, f"frames/frame_{f:03d}.png"), upscale_2x(vp))

        if f == 16:
            save_png(os.path.join(OUT_DIR, "preview_floor1_bottom.png"), upscale_2x(vp))
        elif f == 37:
            save_png(os.path.join(OUT_DIR, "preview_floor2_mid.png"), upscale_2x(vp))
        elif f == 64:
            save_png(os.path.join(OUT_DIR, "preview_floor3_top.png"), upscale_2x(vp))

    print("Vertical scrolling map build complete!")

if __name__ == "__main__":
    main()
