#!/usr/bin/env python3
"""
Campaign Card Pack Reward Flow (Native 512x288 Mines Leader Style, exported 2x NN = 1024x576).
Uses REAL Mines Leader game assets:
- Menu_Backgrounds.png native diamond tapestry tiles
- Game_Cards.png actual mossy card frame (42x48 @ exact 3x NN = 126x144!) & real card backs
- Real 32x21 card icons from client/Assets/Art/Cards/Icons/ (@ exact 2x & 3x NN!)
- Real Apollo-47 palette & m5x7.ttf pixel font (+antialias)

Outputs:
1. P1_pack_select_fullscreen.png  — Step 1 Variant A: Fullscreen Theme A Pack Selection (1 of 3 Packs)
2. P2_pack_select_map_overlay.png — Step 1 Variant B: Framed Tavern Modal directly over dimmed Campaign Map
3. P3_card_pick_3_cards.png       — Step 2: Opened Scout Pack — Pick 1 of 3 Real Mines Leader Cards
4. P4_pack_open_animation.gif/.mp4— Animated transition: Pack Select -> Seal Burst -> Card Deal & Flip -> Pick
"""

import math
import os
import subprocess
import sys
import numpy as np

W, H = 512, 288
OUT_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/campaign_packs_v1"
ART_DIR = "/home/nndd/.gemini/antigravity/brain/daa9e0af-5b71-40da-bc36-f00b0ec6fd79"
SCR_REF = os.path.join(ART_DIR, "scratch/ref_menu")
FONT_M5X7 = "/projects/mines-leader/client/Assets/Art/Fonts/m5x7.ttf"
SLICE_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/vertical_slice_512x288"
TOWER_V3_DIR = "/projects/mines-leader/docs/media/research/campaign_intro_scene1/campaign_tower_v3"

sys.path.insert(0, SLICE_DIR)
from pipeline_processor import load_rgba_via_magick, save_png, block_medoid_downsample
from build_campaign_tower_v3 import (
    AP, new_img, rect, hline, vline, frame_box, ellipse, blit, scale_nn,
    trim_alpha, render_text, draw_text, draw_moss_cluster, extract_all_portraits,
)

os.makedirs(OUT_DIR, exist_ok=True)


def load_pack_sprites():
    mb = load_rgba_via_magick(os.path.join(SCR_REF, "Menu_Backgrounds.png"))
    gc = load_rgba_via_magick(os.path.join(SCR_REF, "Game_Cards.png"))
    md = load_rgba_via_magick(os.path.join(SCR_REF, "Menu_Deck.png"))
    cells = load_rgba_via_magick(os.path.join(SCR_REF, "Game_Cells.png"))

    sprites = {
        "bg_tile_green":   mb[419:457, 11:49].copy(),
        "bg_tile_burg":    mb[371:409, 11:49].copy(),
        "bg_tile_violet":  mb[323:361, 11:49].copy(),
        "card_back_red":   gc[392:440, 6:42].copy(),
        "card_back_grn":   gc[456:504, 6:42].copy(),
        "card_frame":      gc[456:504, 51:93].copy(),   # 42x48 real mossy frame!
        "card_mystery":    md[431:496, 16:65].copy(),   # 49x65 real '?' card back
        "lantern":         cells[499:510, 3:12].copy(),
    }

    icon_names = [
        "Trebuchet", "CarpetBomb", "MineCluster",
        "MinefieldScout", "Sonar", "Adrenaline",
        "CardThief", "Frost", "Smoke",
    ]
    for name in icon_names:
        ic = load_rgba_via_magick(os.path.join(SCR_REF, "icons", f"{name}.png"))
        sprites[f"icon_{name}"] = trim_alpha(ic, pad=0)

    return sprites


def build_fullscreen_tapestry_bg(sprites):
    """Native 512x288 Mines Leader Theme A backdrop (green diamond tapestry + dark oak rails + moss)."""
    bg = new_img(W, H, AP["bg_deep"])
    tile = sprites["bg_tile_green"]
    th, tw = tile.shape[0], tile.shape[1]
    for y in range(0, H, th):
        for x in range(0, W, tw):
            sub_h, sub_w = min(th, H - y), min(tw, W - x)
            bg[y:y + sub_h, x:x + sub_w] = tile[:sub_h, :sub_w]

    # Soft radial focus vignette around center so packs & cards glow cleanly
    vig = new_img(W, H)
    yy, xx = np.ogrid[0:H, 0:W]
    dx = (xx - W * 0.5) / (W * 0.52)
    dy = (yy - H * 0.5) / (H * 0.55)
    r = np.sqrt(dx * dx + dy * dy)
    alpha = np.clip((r - 0.55) * 180.0, 0, 145).astype(np.uint8)
    vig[..., :3] = AP["black"][:3]
    vig[..., 3] = alpha
    blit(bg, vig, 0, 0)

    # Dark timber side rails + brass rivets + green moss (consistent with approved Map Theme A!)
    for sx, is_r in [(0, False), (W - 12, True)]:
        rect(bg, sx, 0, sx + 12, H, AP["black"])
        rect(bg, sx + 2, 0, sx + 10, H, AP["burg_void"])
        vline(bg, sx + (2 if is_r else 9), 0, H, AP["wood_dark"])
    for ry in range(24, H - 16, 48):
        for rx in (4, W - 8):
            rect(bg, rx, ry, rx + 4, ry + 4, AP["amber_dark"])
            rect(bg, rx + 1, ry, rx + 3, ry + 2, AP["gold_hi"])
    for my, is_r in [(36, False), (96, True), (196, False), (236, True)]:
        draw_moss_cluster(bg, W - 12 if is_r else 12, my, flip=is_r)
    return bg


def draw_wax_seal(img, cx, cy, col_dark, col_mid, col_hi):
    """Crisp pixel-art medieval wax seal stamped on each sealed booster pack."""
    ellipse(img, cx, cy + 1, 11, 11, AP["black"])
    ellipse(img, cx, cy, 10, 10, col_dark)
    ellipse(img, cx, cy, 8, 8, col_mid)
    # Embossed mine-star crest inside wax seal
    rect(img, cx - 3, cy - 3, cx + 4, cy + 4, col_hi)
    rect(img, cx - 2, cy - 2, cx + 3, cy + 3, col_dark)
    rect(img, cx - 1, cy - 1, cx + 2, cy + 2, col_hi)
    for dx, dy in [(0, -5), (0, 5), (-5, 0), (5, 0), (-4, -4), (4, -4), (-4, 4), (4, 4)]:
        rect(img, cx + dx, cy + dy, cx + dx + 1, cy + dy + 1, col_hi)


def build_sealed_pack_sprite(pack_cfg, sprites, selected=False, compact=False):
    """
    Build a crisp native pixel-art medieval booster pouch sprite:
    - Standard fullscreen size: 118x152
    - Compact modal size:       106x138
    Features crimped zigzag foil/wax-paper top & bottom seals, native diamond tapestry weave,
    embossed border, 2x NN real card emblem window, stamped wax seal, archetype title & 3 mini preview icons.
    """
    pw, ph = (106, 138) if compact else (118, 152)
    pad = 8
    surf = new_img(pw + pad * 2, ph + pad * 2)
    x0, y0 = pad, pad
    x1, y1 = x0 + pw, y0 + ph

    # Outer selection glow halo if selected
    if selected:
        glow = new_img(surf.shape[1], surf.shape[0])
        rect(glow, x0 - 4, y0 - 4, x1 + 4, y1 + 4, (232, 193, 112, 68))
        rect(glow, x0 - 2, y0 - 2, x1 + 2, y1 + 2, (232, 193, 112, 135))
        blit(surf, glow, 0, 0)
        frame_box(surf, x0 - 3, y0 - 3, x1 + 3, y1 + 3, AP["gold_hi"], None, thickness=2)

    # Dark outer silhouette + crimped top/bottom foil tabs
    crimp_h = 9
    rect(surf, x0, y0 + 2, x1, y1 - 2, AP["black"])
    # Zigzag notched top & bottom booster edges
    for zx in range(x0 + 2, x1 - 2, 6):
        rect(surf, zx, y0, zx + 4, y0 + 3, AP["black"])
        rect(surf, zx + 1, y0 + 1, zx + 3, y0 + 3, pack_cfg["trim_hi"])
        rect(surf, zx, y1 - 3, zx + 4, y1, AP["black"])
        rect(surf, zx + 1, y1 - 3, zx + 3, y1 - 1, pack_cfg["trim_dk"])

    # Crimped metal/foil header & footer bands
    rect(surf, x0 + 2, y0 + 3, x1 - 2, y0 + crimp_h + 2, pack_cfg["trim_dk"])
    hline(surf, x0 + 2, x1 - 2, y0 + 4, pack_cfg["trim_hi"])
    for rx in range(x0 + 6, x1 - 5, 6):
        vline(surf, rx, y0 + 5, y0 + crimp_h + 1, AP["black"])
    rect(surf, x0 + 2, y1 - crimp_h - 2, x1 - 2, y1 - 3, pack_cfg["trim_dk"])
    hline(surf, x0 + 2, x1 - 2, y1 - crimp_h - 2, pack_cfg["trim_hi"])
    for rx in range(x0 + 6, x1 - 5, 6):
        vline(surf, rx, y1 - crimp_h - 1, y1 - 4, AP["black"])

    # Pack body filled with native Mines Leader diamond tapestry!
    by0, by1 = y0 + crimp_h + 3, y1 - crimp_h - 3
    tile = sprites[pack_cfg["tile"]]
    th, tw = tile.shape[0], tile.shape[1]
    body_w, body_h = (x1 - 2) - (x0 + 2), by1 - by0
    for ty in range(0, body_h, th):
        for tx in range(0, body_w, tw):
            sh, sw = min(th, body_h - ty), min(tw, body_w - tx)
            surf[by0 + ty:by0 + ty + sh, x0 + 2 + tx:x0 + 2 + tx + sw] = tile[:sh, :sw]

    # Embossed stitched inner border around pouch body
    frame_box(surf, x0 + 2, by0, x1 - 2, by1, pack_cfg["trim_mid"], None, thickness=2)
    frame_box(surf, x0 + 5, by0 + 3, x1 - 5, by1 - 3, pack_cfg["accent_dk"], None, thickness=1)

    # Top Archetype Header Plaque
    cx = (x0 + x1) // 2
    draw_text(surf, cx, by0 + 6, pack_cfg["title"], 16, pack_cfg["title_col"], "#090a14", align="center")
    draw_text(surf, cx, by0 + 17, pack_cfg["tag"], 16, "#c7cfcc", "#090a14", align="center")

    # Center Emblem Artwork Window (REAL 32x21 card icon at exact 2x NN = 64x42!)
    ew, eh = 68, 46
    ex0, ey0 = cx - ew // 2, by0 + (30 if compact else 34)
    frame_box(surf, ex0 - 1, ey0 - 1, ex0 + ew + 1, ey0 + eh + 1, AP["black"], AP["bg_deep"])
    frame_box(surf, ex0, ey0, ex0 + ew, ey0 + eh, pack_cfg["trim_hi"] if selected else pack_cfg["trim_mid"], AP["navy_dark"])
    main_ic = scale_nn(sprites[f"icon_{pack_cfg['emblem']}"], 2)  # exact 64x42!
    blit(surf, main_ic, cx - main_ic.shape[1] // 2, ey0 + (eh - main_ic.shape[0]) // 2)

    # Stamped medieval wax seal overlapping bottom edge of emblem window!
    seal_y = ey0 + eh + (1 if compact else 2)
    draw_wax_seal(surf, cx, seal_y, pack_cfg["seal_dk"], pack_cfg["seal_mid"], pack_cfg["seal_hi"])

    # Bottom 3 mini preview icons strip ("inside this archetype")
    mini_y = by1 - (26 if compact else 29)
    slot_w, slot_h, gap = (26, 18, 4) if compact else (28, 20, 5)
    start_x = cx - (3 * slot_w + 2 * gap) // 2
    for i, cname in enumerate(pack_cfg["previews"]):
        sx = start_x + i * (slot_w + gap)
        frame_box(surf, sx, mini_y, sx + slot_w, mini_y + slot_h, pack_cfg["accent_dk"], AP["bg_deep"])
        ic = sprites[f"icon_{cname}"]
        sc = min((slot_w - 4) / float(ic.shape[1]), (slot_h - 4) / float(ic.shape[0]))
        sm = block_medoid_downsample(ic, max(1, int(round(ic.shape[1] * sc))), max(1, int(round(ic.shape[0] * sc))))
        blit(surf, sm, sx + (slot_w - sm.shape[1]) // 2, mini_y + (slot_h - sm.shape[0]) // 2)

    return surf


def build_real_card_sprite(card_cfg, sprites, selected=False, show_new=True):
    """
    Build a large, razor-sharp Mines Leader card using the ACTUAL Game_Cards.png mossy frame (42x48)
    at exact integer 3x nearest-neighbor scale (126x144) + ACTUAL 32x21 card icon at exact 3x NN (96x63)!
    """
    frame3 = scale_nn(sprites["card_frame"], 3)  # 126x144 exact integer pixels!
    cw, ch = frame3.shape[1], frame3.shape[0]
    pad = 10
    surf = new_img(cw + pad * 2, ch + pad * 2)
    ox, oy = pad, pad

    # Selection golden aura behind selected card
    if selected:
        glow = new_img(surf.shape[1], surf.shape[0])
        rect(glow, ox + 4, oy - 4, ox + cw - 4, oy + ch + 4, (232, 193, 112, 62))
        rect(glow, ox + 6, oy - 2, ox + cw - 6, oy + ch + 2, (232, 193, 112, 130))
        blit(surf, glow, 0, 0)
        # Crisp golden double outline tucked cleanly around wooden border (frame inner edge x=9..117)
        frame_box(surf, ox + 6, oy - 3, ox + cw - 6, oy + ch + 3, AP["gold_hi"], None, thickness=2)

    # Grounded drop shadow
    sh = new_img(cw - 18, ch - 4, (9, 10, 20, 145))
    blit(surf, sh, ox + 12, oy + 7)

    # 1. Backdrop inside transparent card art window (x=15..111, y=6..72 in 3x coords)
    rect(surf, ox + 15, oy + 6, ox + 111, oy + 72, AP["bg_deep"])
    # 2. REAL 32x21 card artwork at EXACT 3x nearest-neighbor (96x63) — zero resampling blur!
    art3 = scale_nn(sprites[f"icon_{card_cfg['icon']}"], 3)
    # Center cleanly behind the frame window (window center x=63, y=39)
    blit(surf, art3, ox + 63 - art3.shape[1] // 2, oy + 39 - art3.shape[0] // 2)

    # 3. Overlay ACTUAL Game_Cards.png mossy wood frame at exact 3x NN!
    blit(surf, frame3, ox, oy)

    # 4. Crisp Mana Cost numeral centered inside top-right dark oak corner box
    mana_cx = ox + 100
    mana_cy = oy + 11
    draw_text(surf, mana_cx, mana_cy, str(card_cfg["mana"]), 16, "#a4dddb", "#090a14", align="center")

    # 5. Card Title cleanly inside the brown wooden title strip (oy+71..oy+90)
    #    + 2-line crisp effect centered inside the warm cream parchment plate (oy+93..oy+135)!
    cx = ox + cw // 2
    draw_text(surf, cx, oy + 76, card_cfg["name"], 16, "#e8c170" if selected else "#ebede9", "#090a14", align="center")
    draw_text(surf, cx, oy + 101, card_cfg["desc1"], 16, "#241527", shadow=None, align="center")
    draw_text(surf, cx, oy + 116, card_cfg["desc2"], 16, "#4d2b32", shadow=None, align="center")

    # 6. Crisp "NEW!" ribbon badge centered cleanly at top-left corner of card
    if show_new:
        nx0, ny0, nx1, ny1 = ox + 5, oy - 4, ox + 37, oy + 11
        frame_box(surf, nx0, ny0, nx1, ny1, AP["black"], AP["gold_mid"] if selected else AP["green_mid"])
        draw_text(surf, (nx0 + nx1) // 2, ny0 + 3, "NEW!", 16, "#090a14" if selected else "#ebede9", shadow=None, align="center")

    return surf


def build_card_back_3x(sprites):
    """Real Game_Cards.png emerald card back at exact 3x NN (108x144) for card-flip animation."""
    cb = scale_nn(sprites["card_back_grn"], 3)  # 108x144
    surf = new_img(126 + 20, 144 + 20)
    blit(surf, cb, (surf.shape[1] - cb.shape[1]) // 2, 10)
    return surf


def horiz_squeeze_nn(img, scale_x):
    """Crisp nearest-neighbor horizontal squeeze for retro 16-bit card-flip animation."""
    h, w, _ = img.shape
    nw = max(2, int(round(w * max(0.02, min(1.0, scale_x)))))
    xs = np.linspace(0, w - 1, nw).round().astype(int)
    squeezed = img[:, xs, :]
    out = new_img(w, h)
    ox = (w - nw) // 2
    out[:, ox:ox + nw] = squeezed
    return out


def draw_green_cta_button(img, x0, y0, x1, y1, label, font_pt=16, arrow=True):
    rect(img, x0 + 2, y0 + 2, x1 + 2, y1 + 2, AP["black"])
    frame_box(img, x0, y0, x1, y1, AP["green_hi"], AP["green_mid"], thickness=1)
    rect(img, x0 + 1, y1 - 4, x1 - 1, y1 - 1, AP["green_dark"])
    hline(img, x0 + 1, x1 - 1, y0 + 1, AP["lime_pale"])
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    if font_pt == 32:
        draw_text(img, cx + (6 if arrow else 0), y0 + 4, label, 32, "#ebede9", "#090a14", align="center")
    else:
        draw_text(img, cx + (5 if arrow else 0), cy - 5, label, 16, "#ebede9", "#090a14", align="center")
    if arrow:
        surf_w = render_text(label, font_pt, "#ebede9", "#090a14").shape[1]
        ax = cx - surf_w // 2 - 6
        for r in range(-4, 5):
            hline(img, ax, ax + max(1, 5 - abs(r)), cy + r, AP["gold_hi"])


def draw_top_chevr_down(img, cx, cy, col):
    """Crisp downward golden selection chevron hovering above the selected pack or card."""
    for r in range(6):
        x0, x1 = cx - (5 - r), cx + (5 - r) + 1
        hline(img, x0 + 1, x1 + 1, cy + r + 1, AP["black"])
        hline(img, x0, x1, cy + r, col)


# ==============================================================================
# PACK & CARD DATA (100% REAL MINES LEADER CARDS)
# ==============================================================================

PACKS = [
    {
        "id": "siege", "title": "SIEGE PACK", "tag": "OFFENSE", "title_col": "#cf573c",
        "tile": "bg_tile_burg", "emblem": "Trebuchet",
        "previews": ["Trebuchet", "CarpetBomb", "MineCluster"],
        "trim_hi": AP["orange"], "trim_mid": AP["red_hi"], "trim_dk": AP["crimson_dk"],
        "accent_dk": AP["crimson"],
        "seal_dk": AP["crimson_dk"], "seal_mid": AP["red_mid"], "seal_hi": AP["gold_hi"],
    },
    {
        "id": "scout", "title": "SCOUT PACK", "tag": "RECON", "title_col": "#a8ca58",
        "tile": "bg_tile_green", "emblem": "MinefieldScout",
        "previews": ["MinefieldScout", "Sonar", "Adrenaline"],
        "trim_hi": AP["gold_hi"], "trim_mid": AP["gold_mid"], "trim_dk": AP["green_dark"],
        "accent_dk": AP["green_mid"],
        "seal_dk": AP["amber_dark"], "seal_mid": AP["gold_mid"], "seal_hi": AP["white"],
    },
    {
        "id": "trickster", "title": "TRICK PACK", "tag": "CONTROL", "title_col": "#c65197",
        "tile": "bg_tile_violet", "emblem": "CardThief",
        "previews": ["CardThief", "Frost", "Smoke"],
        "trim_hi": AP["pink"], "trim_mid": AP["violet_hi"], "trim_dk": AP["violet_dk"],
        "accent_dk": AP["violet_mid"],
        "seal_dk": AP["violet_dk"], "seal_mid": AP["violet_hi"], "seal_hi": AP["ice"],
    },
]

REVEAL_CARDS = [
    {
        "icon": "Sonar", "name": "SONAR", "mana": 2,
        "desc1": "SCAN 3x3 AREA", "desc2": "SHOW MINE COUNT",
        "summary": "SONAR  -  REVEALS EXACT MINE COUNT IN A 3x3 ZONE",
    },
    {
        "icon": "MinefieldScout", "name": "MINE SCOUT", "mana": 2,
        "desc1": "OPEN 4 CELLS", "desc2": "GUARANTEED SAFE",
        "summary": "MINEFIELD SCOUT  -  OPENS 4 SAFE CELLS",
    },
    {
        "icon": "Adrenaline", "name": "ADRENALINE", "mana": 1,
        "desc1": "+2 MANA NEXT", "desc2": "FAST TEMPO PLAY",
        "summary": "ADRENALINE  -  GAIN +2 BONUS MANA ON YOUR NEXT TURN",
    },
]


# ==============================================================================
# SCREEN COMPOSITORS
# ==============================================================================

def render_step1_fullscreen(sprites, portraits, selected_idx=1, lift_px=10):
    """Variant A: Dedicated fullscreen native Theme A Pack Picker (512x288)."""
    frame = build_fullscreen_tapestry_bg(sprites)

    # Top Header Banner with Uncle Mentor mini-portrait + Pack 1/6 progress pips
    hx0, hy0, hx1, hy1 = 22, 10, W - 22, 46
    frame_box(frame, hx0, hy0, hx1, hy1, AP["gold_mid"], AP["bg_deep"], thickness=2)
    hline(frame, hx0 + 2, hx1 - 2, hy0 + 2, AP["gold_hi"])
    # Uncle Mentor cheering portrait box on left of banner
    frame_box(frame, hx0 + 5, hy0 + 5, hx0 + 35, hy1 - 5, AP["amber_dark"], AP["navy_dark"])
    mp = portraits[26]["mentor"]
    blit(frame, mp, hx0 + 20 - mp.shape[1] // 2, hy1 - 6 - mp.shape[0])
    draw_text(frame, hx0 + 44, hy0 + 7, "STAGE 2 CLEARED!  CHOOSE A CARD PACK", 16, "#e8c170")
    draw_text(frame, hx0 + 44, hy0 + 20, "OPEN 1 ARCHETYPE PACK  -  KEEP 1 OF 3 CARDS", 16, "#a8b5b2")

    # Pack milestone counter pips (1 of 6) on top-right
    draw_text(frame, hx1 - 10, hy0 + 7, "PACK 1/6", 16, "#a8ca58", align="right")
    for p_i in range(6):
        px = hx1 - 62 + p_i * 9
        py = hy0 + 23
        col = AP["gold_hi"] if p_i == 0 else AP["slate_dark"]
        frame_box(frame, px, py, px + 7, py + 7, AP["black"], col)

    # 3 Sealed Archetype Packs side by side
    pack_xs = [96, 256, 416]
    base_y = 66
    for i, pcfg in enumerate(PACKS):
        is_sel = (i == selected_idx)
        psurf = build_sealed_pack_sprite(pcfg, sprites, selected=is_sel, compact=False)
        py = base_y - (lift_px if is_sel else 0)
        blit(frame, psurf, pack_xs[i] - psurf.shape[1] // 2, py)
        if is_sel:
            draw_top_chevr_down(frame, pack_xs[i], py - 1, AP["gold_hi"])

    # Bottom Action Bar: hint on left + green OPEN SCOUT PACK button on right
    bx0, by0, bx1, by1 = 22, 238, W - 22, 278
    frame_box(frame, bx0, by0, bx1, by1, AP["slate_mid"], AP["bg_deep"], thickness=1)
    sel_name = PACKS[selected_idx]["title"]
    draw_text(frame, bx0 + 12, by0 + 8, f"SELECTED: {sel_name}", 16, "#e8c170")
    draw_text(frame, bx0 + 12, by0 + 22, "UNLOCKS PERMANENTLY FOR CAMPAIGN & PVP", 16, "#819796")
    draw_green_cta_button(frame, bx1 - 154, by0 + 6, bx1 - 8, by1 - 6, "OPEN PACK", font_pt=16, arrow=True)
    return frame


def render_step1_map_overlay(sprites, portraits, selected_idx=1):
    """Variant B: Framed Mines Leader Tavern Reward Modal floating directly over the dimmed Campaign Map!"""
    # Load our approved Act I campaign map keyframe (1024x576) and downsample 2x back to exact 512x288 native!
    map_2x = load_rgba_via_magick(os.path.join(TOWER_V3_DIR, "A1_act1_tavern_hall.png"))
    frame = map_2x[::2, ::2].copy()  # Exact 512x288 native!

    # Dim the underlying campaign map smoothly so the reward modal pops with high contrast
    veil = new_img(W, H, (9, 10, 20, 178))
    blit(frame, veil, 0, 0)

    # Centered Framed Wooden & Moss Reward Modal Window (460x252)
    mx0, my0, mx1, my1 = 26, 18, W - 26, H - 18
    sh = new_img(mx1 - mx0, my1 - my0, (9, 10, 20, 185))
    blit(frame, sh, mx0 + 4, my0 + 4)

    # Modal outer wooden frame + dark slate/tapestry interior
    frame_box(frame, mx0, my0, mx1, my1, AP["black"], AP["burg_void"], thickness=2)
    frame_box(frame, mx0 + 3, my0 + 3, mx1 - 3, my1 - 3, AP["gold_mid"], AP["navy_dark"], thickness=2)
    hline(frame, mx0 + 5, mx1 - 5, my0 + 5, AP["gold_hi"])

    # Hanging signature Mines Leader moss tufts on modal top corners!
    draw_moss_cluster(frame, mx0 + 6, my0 + 3, flip=False)
    draw_moss_cluster(frame, mx1 - 6, my0 + 3, flip=True)

    # Modal Title Bar
    draw_text(frame, W // 2, my0 + 11, "STAGE 2 REWARD  -  CHOOSE A CARD PACK", 16, "#e8c170", align="center")
    hline(frame, mx0 + 18, mx1 - 18, my0 + 25, AP["slate_mid"])

    # 3 Compact Sealed Packs cleanly centered inside modal
    pack_xs = [118, 256, 394]
    base_y = my0 + 40
    for i, pcfg in enumerate(PACKS):
        is_sel = (i == selected_idx)
        psurf = build_sealed_pack_sprite(pcfg, sprites, selected=is_sel, compact=True)
        py = base_y - (8 if is_sel else 0)
        blit(frame, psurf, pack_xs[i] - psurf.shape[1] // 2, py)
        if is_sel:
            draw_top_chevr_down(frame, pack_xs[i], py - 1, AP["gold_hi"])

    # Bottom Modal Footer inside window
    fy0 = my1 - 38
    hline(frame, mx0 + 18, mx1 - 18, fy0 - 4, AP["slate_mid"])
    mp = portraits[26]["mentor"]
    frame_box(frame, mx0 + 14, fy0, mx0 + 44, fy0 + 30, AP["amber_dark"], AP["bg_deep"])
    blit(frame, mp, mx0 + 29 - mp.shape[1] // 2, fy0 + 29 - mp.shape[0])
    draw_text(frame, mx0 + 52, fy0 + 4, "SCOUT PACK  (3 CARDS, PICK 1)", 16, "#a8ca58")
    draw_text(frame, mx0 + 52, fy0 + 16, "ADDS TO COLLECTION FOR ALL MODES", 16, "#a8b5b2")
    draw_green_cta_button(frame, mx1 - 144, fy0 + 2, mx1 - 14, fy0 + 28, "OPEN PACK", font_pt=16, arrow=True)
    return frame


def render_step2_card_pick(sprites, portraits, selected_idx=1, lift_px=10):
    """Step 2: Opened Scout Pack — Pick 1 of 3 REAL Mines Leader Cards (Game_Cards.png @ 3x NN!)."""
    frame = build_fullscreen_tapestry_bg(sprites)

    # Subtle golden light shaft behind the center selected card
    shaft = new_img(W, H)
    ellipse(shaft, 256, 134, 150, 96, (222, 158, 65, 22))
    ellipse(shaft, 256, 134, 78, 68, (232, 193, 112, 28))
    blit(frame, shaft, 0, 0)

    # Top Header Banner
    hx0, hy0, hx1, hy1 = 22, 10, W - 22, 42
    frame_box(frame, hx0, hy0, hx1, hy1, AP["gold_mid"], AP["bg_deep"], thickness=2)
    hline(frame, hx0 + 2, hx1 - 2, hy0 + 2, AP["gold_hi"])
    draw_wax_seal(frame, hx0 + 20, (hy0 + hy1) // 2, AP["amber_dark"], AP["gold_mid"], AP["white"])
    draw_text(frame, hx0 + 38, hy0 + 6, "SCOUT PACK OPENED!  PICK 1 CARD TO UNLOCK", 16, "#a8ca58")
    draw_text(frame, hx0 + 38, hy0 + 18, "ADDED PERMANENTLY TO YOUR DECK BUILDER", 16, "#a8b5b2")

    # 3 REAL Mines Leader Cards (exact 3x NN Game_Cards.png + 3x NN Icons!)
    card_xs = [98, 256, 414]
    base_y = 64
    for i, ccfg in enumerate(REVEAL_CARDS):
        is_sel = (i == selected_idx)
        csurf = build_real_card_sprite(ccfg, sprites, selected=is_sel, show_new=True)
        cy = base_y - (lift_px if is_sel else 0)
        blit(frame, csurf, card_xs[i] - csurf.shape[1] // 2, cy)
        if is_sel:
            draw_top_chevr_down(frame, card_xs[i], cy - 1, AP["gold_hi"])
            # Crisp 2px pixel sparkles around the selected card!
            for sx, sy in [(-72, 20), (70, 26), (-68, 120), (74, 108), (-56, 4), (58, 6)]:
                rect(frame, card_xs[i] + sx, cy + sy, card_xs[i] + sx + 2, cy + sy + 2, AP["gold_hi"])

    # Bottom Summary + Green CLAIM CARD CTA Bar
    bx0, by0, bx1, by1 = 22, 236, W - 22, 278
    frame_box(frame, bx0, by0, bx1, by1, AP["gold_mid"], AP["bg_deep"], thickness=2)
    sel_c = REVEAL_CARDS[selected_idx]
    draw_text(frame, bx0 + 12, by0 + 8, sel_c["summary"], 16, "#ebede9")
    draw_text(frame, bx0 + 12, by0 + 22, "CAMPAIGN REWARD  -  NEW COLLECTION UNLOCK", 16, "#a8ca58")
    draw_green_cta_button(frame, bx1 - 154, by0 + 6, bx1 - 8, by1 - 6, "CLAIM CARD", font_pt=16, arrow=True)
    return frame


# ==============================================================================
# ANIMATED PACK-OPENING SEQUENCE (STEP 1 -> SEAL BURST -> CARD FLIP -> STEP 2)
# ==============================================================================

def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


def render_pack_open_animation(sprites, portraits):
    """Crisp ~6.5s 30fps pixel-art animation of choosing Scout Pack, bursting seal, dealing & flipping 3 real cards."""
    bg_base = build_fullscreen_tapestry_bg(sprites)
    pack_surfs_idle = [build_sealed_pack_sprite(p, sprites, selected=False, compact=False) for p in PACKS]
    pack_scout_sel = build_sealed_pack_sprite(PACKS[1], sprites, selected=True, compact=False)
    card_back = build_card_back_3x(sprites)
    card_faces_idle = [build_real_card_sprite(c, sprites, selected=False, show_new=True) for c in REVEAL_CARDS]
    card_face_mid_sel = build_real_card_sprite(REVEAL_CARDS[1], sprites, selected=True, show_new=True)

    fps = 30
    mp4_path = os.path.join(OUT_DIR, "P4_pack_open_animation.mp4")
    gif_path = os.path.join(OUT_DIR, "P4_pack_open_animation.gif")

    ff_cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W * 2}x{H * 2}", "-pix_fmt", "rgb24", "-r", str(fps),
        "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "medium",
        "-movflags", "+faststart",
        mp4_path,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def push_frame(fr):
        proc.stdin.write(scale_nn(fr, 2)[..., :3].copy().tobytes())

    # Phase 1 (1.3s): Step 1 Pack selection with gentle bob on selected Scout Pack
    for f in range(int(1.3 * fps)):
        bob = int(round(math.sin(f * 0.22) * 2))
        push_frame(render_step1_fullscreen(sprites, portraits, selected_idx=1, lift_px=10 + bob))

    # Phase 2 (0.7s): Side packs slide down/away, Scout Pack shakes with golden energy build-up!
    n2 = int(0.7 * fps)
    for f in range(n2):
        t = f / float(max(1, n2 - 1))
        fr = bg_base.copy()
        drop = int(round(ease_in_out(t) * 240))
        # Side packs slide off bottom
        blit(fr, pack_surfs_idle[0], 96 - pack_surfs_idle[0].shape[1] // 2, 66 + drop)
        blit(fr, pack_surfs_idle[2], 416 - pack_surfs_idle[2].shape[1] // 2, 66 + drop)
        # Center Scout Pack builds golden glow & shakes rapidly before bursting!
        glow = new_img(W, H)
        rad = int(40 + t * 90)
        ellipse(glow, 256, 134, rad, rad, (232, 193, 112, int(45 + t * 110)))
        blit(fr, glow, 0, 0)
        shake_x = int(round(math.sin(f * 2.4) * (1.5 + t * 5.0)))
        shake_y = int(round(math.cos(f * 3.1) * (1.0 + t * 3.0)))
        blit(fr, pack_scout_sel, 256 - pack_scout_sel.shape[1] // 2 + shake_x, 56 + shake_y)
        push_frame(fr)

    # Phase 3 (0.45s): Wax Seal Burst + Crisp Golden Flash + Radial Pixel Sparks!
    n3 = int(0.45 * fps)
    spark_angles = [i * (2 * math.pi / 16.0) + 0.15 for i in range(16)]
    for f in range(n3):
        t = f / float(max(1, n3 - 1))
        fr = bg_base.copy()
        # Expanding radial gold & white pixel motes
        for k, ang in enumerate(spark_angles):
            dist = 18 + ease_out(t) * (120 + (k % 3) * 35)
            sx = int(round(256 + math.cos(ang) * dist))
            sy = int(round(134 + math.sin(ang) * dist * 0.72))
            sz = 4 if t < 0.4 else 2
            col = AP["white"] if k % 2 == 0 else AP["gold_hi"]
            rect(fr, sx - sz // 2, sy - sz // 2, sx + sz // 2, sy + sz // 2, col)
        # Warm flash fade-out
        flash_a = int(max(0, (1.0 - t) ** 1.6 * 220))
        if flash_a > 0:
            blit(fr, new_img(W, H, (235, 237, 233, flash_a)), 0, 0)
        push_frame(fr)

    # Phase 4 (0.75s): 3 Real Card Backs deal cleanly from center out to (98, 256, 414)!
    n4 = int(0.75 * fps)
    target_xs = [98, 256, 414]
    for f in range(n4):
        t = ease_out(f / float(max(1, n4 - 1)))
        fr = bg_base.copy()
        # Header slides in from top
        hy_off = int(round((1.0 - t) * -48))
        hx0, hy0, hx1, hy1 = 22, 10 + hy_off, W - 22, 42 + hy_off
        frame_box(fr, hx0, hy0, hx1, hy1, AP["gold_mid"], AP["bg_deep"], thickness=2)
        draw_text(fr, hx0 + 38, hy0 + 6, "SCOUT PACK OPENED!  PICK 1 CARD TO UNLOCK", 16, "#a8ca58")
        draw_text(fr, hx0 + 38, hy0 + 18, "ADDED PERMANENTLY TO YOUR DECK BUILDER", 16, "#a8b5b2")
        for i in range(3):
            cx = int(round(256 + (target_xs[i] - 256) * t))
            cy = int(round(120 + (64 - 120) * t))
            blit(fr, card_back, cx - card_back.shape[1] // 2, cy)
        push_frame(fr)

    # Phase 5 (0.85s): Staggered crisp 16-bit horizontal card flip (Left -> Center -> Right)!
    n5 = int(0.85 * fps)
    for f in range(n5):
        fr = bg_base.copy()
        hx0, hy0, hx1, hy1 = 22, 10, W - 22, 42
        frame_box(fr, hx0, hy0, hx1, hy1, AP["gold_mid"], AP["bg_deep"], thickness=2)
        draw_wax_seal(fr, hx0 + 20, (hy0 + hy1) // 2, AP["amber_dark"], AP["gold_mid"], AP["white"])
        draw_text(fr, hx0 + 38, hy0 + 6, "SCOUT PACK OPENED!  PICK 1 CARD TO UNLOCK", 16, "#a8ca58")
        draw_text(fr, hx0 + 38, hy0 + 18, "ADDED PERMANENTLY TO YOUR DECK BUILDER", 16, "#a8b5b2")

        for i in range(3):
            # Stagger each card by 4 frames
            local_t = (f - i * 4) / 14.0
            if local_t <= 0.0:
                surf = card_back
            elif local_t < 0.5:
                surf = horiz_squeeze_nn(card_back, 1.0 - local_t * 2.0)
            elif local_t < 1.0:
                surf = horiz_squeeze_nn(card_faces_idle[i], (local_t - 0.5) * 2.0)
            else:
                surf = card_faces_idle[i]
            blit(fr, surf, target_xs[i] - surf.shape[1] // 2, 64)
        push_frame(fr)

    # Phase 6 (2.2s): Center card (Minefield Scout) lifts smoothly into golden selection focus + Claim CTA!
    n6 = int(2.2 * fps)
    for f in range(n6):
        lift_t = ease_out(min(1.0, f / 12.0))
        bob = int(round(math.sin(max(0, f - 12) * 0.22) * 2)) if f >= 12 else 0
        lift = int(round(lift_t * 10)) + bob
        push_frame(render_step2_card_pick(sprites, portraits, selected_idx=1, lift_px=lift))

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg pack animation failed with code {ret}")
    print("Saved pack animation MP4:", mp4_path)

    gif_cmd = [
        "ffmpeg", "-y", "-i", mp4_path,
        "-vf", "fps=15,scale=1024:576:flags=neighbor,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=none",
        gif_path,
    ]
    subprocess.check_call(gif_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("Saved pack animation GIF:", gif_path)


def main():
    sprites = load_pack_sprites()
    portraits = extract_all_portraits()

    outputs = [
        ("P1_pack_select_fullscreen.png",  render_step1_fullscreen(sprites, portraits, selected_idx=1)),
        ("P2_pack_select_map_overlay.png", render_step1_map_overlay(sprites, portraits, selected_idx=1)),
        ("P3_card_pick_3_cards.png",       render_step2_card_pick(sprites, portraits, selected_idx=1)),
    ]
    for fname, native in outputs:
        out_p = os.path.join(OUT_DIR, fname)
        save_png(out_p, scale_nn(native, 2))
        print("Saved:", out_p)

    render_pack_open_animation(sprites, portraits)


if __name__ == "__main__":
    main()
