#!/usr/bin/env python3
"""Round 2 of unlock_reward_ui: 4 distinct refinements of Variant C (Gilded Altar).
All 512x288 native pixel art, strictly 46-color Apollo palette (verified).

Outputs in docs/media/research/complete/unlock_reward_ui/round2/:
  A_ritual_flip.png     - Ceremonial card-back reveal ritual (1 unflipped glowing relic)
  B_cathedral_arch.png  - Gothic stone alcoves, brass sconces, wood-brass Frame D cards
  C_radiant_burst.png   - Sunburst rays from trophy crest, unified grand dais, hero CTA
  D_tactical_shrine.png - Minesweeper cell-plinths, floor conduits, high-contrast parchment text
"""

import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

# Reuse exact palette, fonts, icon loader & primitives from Round 1
ROOT = Path("/projects/mines-leader/docs/media/research/complete/unlock_reward_ui")
sys.path.insert(0, str(ROOT))
import generate_variants as base  # noqa: E402

C = base.C
W, H = base.W, base.H
BAYER4 = base.BAYER4
CARDS = base.CARDS
F_ITHACA_16 = base.F_ITHACA_16
F_ITHACA_24 = base.F_ITHACA_24
F_M5X7_16 = base.F_M5X7_16
F_TINY5_8 = base.F_TINY5_8
OUT_DIR = ROOT / "round2"


def mk_draw(img):
    return base.mk_draw(img)


def rect(d, x0, y0, x1, y1, fill=None, outline=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def bevel_box(d, x0, y0, x1, y1, fill, hi, lo, outer=None):
    base.bevel_box(d, x0, y0, x1, y1, fill, hi, lo, outer=outer)


def draw_text(d, x, y, txt, font, fill, shadow=None, align="left", w=0):
    base.draw_text(d, x, y, txt, font, fill, shadow=shadow, align=align, w=w)


def draw_wrapped(d, x, y, w, txt, font, fill, line_h=10, shadow=None, align="center"):
    return base.draw_wrapped(d, x, y, w, txt, font, fill, line_h=line_h, shadow=shadow, align=align)


def draw_rivet(d, x, y, hi=None, lo=None):
    base.draw_rivet(d, x, y, hi=hi, lo=lo)


def draw_mine_emblem(d, cx, cy, body_c, hi_c, glow_c):
    base.draw_mine_emblem(d, cx, cy, body_c, hi_c, glow_c)


def draw_spark(d, x, y, core, arm=None):
    d.point((x, y), fill=core)
    if arm is not None:
        d.point((x - 1, y), fill=arm)
        d.point((x + 1, y), fill=arm)
        d.point((x, y - 1), fill=arm)
        d.point((x, y + 1), fill=arm)


def draw_corner_filigree(d, col_main=None, col_sub=None):
    cm = col_main or C["gold_3"]
    cs = col_sub or C["gold_2"]
    for fx, fy, dx, dy in [(6, 6, 1, 1), (W - 7, 6, -1, 1), (6, H - 7, 1, -1), (W - 7, H - 7, -1, -1)]:
        d.line([(fx, fy), (fx + dx * 24, fy)], fill=cm)
        d.line([(fx, fy), (fx, fy + dy * 18)], fill=cm)
        d.line([(fx + dx * 3, fy + dy * 3), (fx + dx * 14, fy + dy * 3)], fill=cs)
        d.line([(fx + dx * 3, fy + dy * 3), (fx + dx * 3, fy + dy * 10)], fill=cs)
        d.point((fx, fy), fill=C["gold_5"])


def draw_trophy_medallion(d, mcx, mcy, r=12):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            r2 = dx * dx + dy * dy
            if r2 <= r * r:
                if r2 >= (r - 2) * (r - 2):
                    col = C["gold_5"] if dy < 0 else C["gold_3"]
                elif r2 >= (r - 4) * (r - 4):
                    col = C["gold_1"]
                else:
                    col = C["ink_1"]
                d.point((mcx + dx, mcy + dy), fill=col)
    draw_mine_emblem(d, mcx, mcy, C["gold_3"], C["gold_5"], C["white"])


def draw_light_shafts(img: Image.Image, shrines: list[tuple[int, int, bool]], y_top=0, y_bot=268):
    """Draw 3 chromatic vertical Bayer-dithered light shafts."""
    arr = np.array(img)
    for cx, idx, sel in shrines:
        base_w = 48 if sel else 38
        for y in range(y_top, y_bot):
            spread = base_w + int((y - y_top) * 0.14)
            rx0 = max(0, cx - spread)
            rx1 = min(W - 1, cx + spread)
            xs = np.arange(rx0, rx1 + 1)
            nx = np.abs(xs - cx) / max(1, spread)
            vy = (0.45 + 0.55 * min(1.0, (y - y_top) / 100.0)) * (1.0 - max(0.0, (y - (y_bot - 32)) / 32.0))
            strength = np.clip((1.0 - nx ** 1.7) * vy, 0.0, 1.0)
            thresh = BAYER4[y % 4, xs % 4]
            if sel:
                m3 = strength > (0.72 + thresh * 0.25)
                m2 = (strength > (0.42 + thresh * 0.30)) & ~m3
                m1 = (strength > (0.14 + thresh * 0.30)) & ~m2 & ~m3
                arr[y, xs[m3]] = C["red_3"]
                arr[y, xs[m2]] = C["red_2"]
                arr[y, xs[m1]] = C["red_1"]
            else:
                hi_col = C["gold_2"] if idx == 0 else C["blue_2"]
                mid_col = C["gold_1"] if idx == 0 else C["blue_1"]
                lo_col = C["gold_0"] if idx == 0 else C["blue_0"]
                m3 = strength > (0.78 + thresh * 0.22)
                m2 = (strength > (0.48 + thresh * 0.30)) & ~m3
                m1 = (strength > (0.18 + thresh * 0.30)) & ~m2 & ~m3
                arr[y, xs[m3]] = hi_col
                arr[y, xs[m2]] = mid_col
                arr[y, xs[m1]] = lo_col
    return Image.fromarray(arr, "RGB")


def draw_card_frame_d_parchment(img, d, x, y, w, h, card, icon_64x42, selected=False, light_desc=False):
    """Approved Wood & Brass Frame D card tailored for Gilded Altar."""
    if selected:
        rect(d, x - 2, y - 2, x + w + 2, y + h + 2, outline=card["hi"])
        rect(d, x - 1, y - 1, x + w + 1, y + h + 1, outline=C["gold_5"])
    else:
        rect(d, x - 1, y - 1, x + w + 1, y + h + 1, outline=C["ink_0"])

    bevel_box(d, x, y, x + w, y + h, C["wood_0"], C["wood_2"], C["gold_0"])
    rect(d, x + 2, y + 2, x + w - 2, y + h - 2, outline=card["color"])

    # Ornate brass L-corners
    for cx0, cy0, dx, dy in [(x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)]:
        for s in range(7):
            d.point((cx0 + dx * s, cy0), fill=C["gold_4"])
            d.point((cx0, cy0 + dy * s), fill=C["gold_4"])
        d.point((cx0 + dx, cy0 + dy), fill=C["gold_5"])
        d.point((cx0 + dx * 2, cy0 + dy * 2), fill=C["gold_2"])

    # Art window
    ax = x + (w - 64) // 2
    ay = y + 9
    rect(d, ax - 3, ay - 3, ax + 66, ay + 44, fill=C["ink_0"], outline=C["gold_3"] if selected else C["gold_2"])
    rect(d, ax - 1, ay - 1, ax + 64, ay + 42, outline=card["dark"])
    img.paste(icon_64x42, (ax, ay), icon_64x42)

    # Mana badge top-right
    mx, my = x + w - 18, y + 4
    bevel_box(d, mx, my, mx + 14, my + 15, C["blue_0"], C["gold_5"], C["gold_2"], outer=C["ink_0"])
    draw_text(d, mx, my + 2, card["mana"], F_ITHACA_16, C["blue_4"], shadow=C["ink_0"], align="center", w=15)

    # Brass name ribbon
    ny = ay + 48
    rect(d, x + 3, ny, x + w - 3, ny + 17, fill=C["gold_3"])
    d.line([(x + 3, ny), (x + w - 3, ny)], fill=C["gold_5"])
    d.line([(x + 3, ny + 1), (x + w - 3, ny + 1)], fill=C["gold_4"])
    d.line([(x + 3, ny + 16), (x + w - 3, ny + 16)], fill=C["gold_2"])
    d.line([(x + 3, ny + 17), (x + w - 3, ny + 17)], fill=C["ink_0"])
    draw_text(d, x + 4, ny + 3, card["name"], F_ITHACA_16, C["ink_0"], align="center", w=w - 8)

    # Description panel
    dy0 = ny + 20
    dy1 = y + h - 5
    if light_desc:
        rect(d, x + 5, dy0, x + w - 5, dy1, fill=C["wood_5"], outline=C["gold_2"])
        rect(d, x + 6, dy0 + 1, x + w - 6, dy1 - 1, outline=C["wood_3"])
        draw_wrapped(d, x + 8, dy0 + 5, w - 16, card["desc"], F_M5X7_16, C["gold_0"], line_h=10)
    else:
        rect(d, x + 5, dy0, x + w - 5, dy1, fill=C["gold_0"], outline=C["wood_1"])
        rect(d, x + 6, dy0 + 1, x + w - 6, dy1 - 1, outline=C["ink_0"])
        draw_wrapped(d, x + 8, dy0 + 6, w - 16, card["desc"], F_M5X7_16, C["wood_5"], line_h=10, shadow=C["ink_0"])


def draw_sealed_card_back(d: ImageDraw.ImageDraw, x, y, w, h, card):
    """Ornate face-down sealed relic card back (echoing Game_Cards Own_Back)."""
    # Outer shimmer aura
    rect(d, x - 2, y - 2, x + w + 2, y + h + 2, outline=card["dark"])
    rect(d, x - 1, y - 1, x + w + 1, y + h + 1, outline=card["color"])
    bevel_box(d, x, y, x + w, y + h, card["deep"], card["hi"], C["ink_0"])
    rect(d, x + 3, y + 3, x + w - 3, y + h - 3, outline=C["gold_3"])
    rect(d, x + 5, y + 5, x + w - 5, y + h - 5, fill=C["ink_1"], outline=card["color"])

    # Quilted diamond pattern inside card back
    for py in range(y + 9, y + h - 8, 8):
        for px in range(x + 9, x + w - 8, 8):
            d.point((px, py - 2), fill=card["dark"])
            d.point((px - 2, py), fill=card["dark"])
            d.point((px + 2, py), fill=card["dark"])
            d.point((px, py + 2), fill=card["dark"])

    # Corner gold studs
    for rx, ry in [(x + 7, y + 7), (x + w - 8, y + 7), (x + 7, y + h - 8), (x + w - 8, y + h - 8)]:
        draw_rivet(d, rx, ry)

    # Central glowing ring + mine crest + '?' shimmer
    cx, cy = x + w // 2, y + h // 2 - 4
    for dy in range(-22, 23):
        for dx in range(-22, 23):
            r2 = dx * dx + dy * dy
            if 360 <= r2 <= 484:
                col = C["gold_5"] if dy < 0 else C["gold_3"]
                d.point((cx + dx, cy + dy), fill=col)
            elif r2 < 360:
                col = card["deep"] if r2 > 220 else C["ink_0"]
                d.point((cx + dx, cy + dy), fill=col)
    # Scaled 2x ornate naval mine emblem inside the 44px ring
    for dx, dy in [(-12, 0), (12, 0), (0, -12), (0, 12), (-9, -9), (9, -9), (-9, 9), (9, 9)]:
        rect(d, cx + dx - 1, cy + dy - 1, cx + dx + 1, cy + dy + 1, fill=C["gold_5"])
    for dx, dy in [(-9, 0), (9, 0), (0, -9), (0, 9), (-7, -7), (7, -7), (-7, 7), (7, 7)]:
        rect(d, cx + dx - 1, cy + dy - 1, cx + dx + 1, cy + dy + 1, fill=card["color"])
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            r2 = dx * dx + dy * dy
            if r2 <= 64:
                col = card["hi"] if dx + dy < -3 else (card["color"] if r2 <= 49 else card["dark"])
                d.point((cx + dx, cy + dy), fill=col)
    # Glowing core & subtle '?' silhouette inside mine
    rect(d, cx - 3, cy - 3, cx + 3, cy + 3, fill=C["ink_0"])
    rect(d, cx - 2, cy - 2, cx + 2, cy + 2, fill=C["gold_4"])
    rect(d, cx - 1, cy - 1, cx + 1, cy + 1, fill=C["white"])

    # Bottom sealed banner on card back
    by = y + h - 22
    rect(d, x + 12, by, x + w - 12, by + 12, fill=card["dark"], outline=C["gold_4"])
    draw_text(d, x + 12, by + 3, "CLICK TO REVEAL", F_TINY5_8, C["gold_5"], align="center", w=w - 24)


# ---------------------------------------------------------------------------
# ROUND 2 - A: Ritual Flip (Card-back mystery + staggered reveal)
# ---------------------------------------------------------------------------

def build_r2_a(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 0, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])

    shrines = [(96, 0, False), (256, 1, True), (416, 2, False)]
    img = draw_light_shafts(img, shrines)
    d = mk_draw(img)

    draw_corner_filigree(d)

    # Top ceremonial header + subtle 3-seal reveal tracker
    d.line([(106, 20), (222, 20)], fill=C["gold_3"])
    d.line([(290, 20), (406, 20)], fill=C["gold_3"])
    draw_trophy_medallion(d, 256, 20, r=11)

    draw_text(d, 0, 35, "UNVEIL YOUR REWARD", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"], align="center", w=W)
    draw_text(d, 0, 49, "CHAMPION II · WIN 10 MATCHES  |  2 OF 3 REVEALED", F_TINY5_8, C["gray_1"], align="center", w=W)

    cw, ch = 104, 130
    for cx, idx, sel in shrines:
        card = CARDS[idx]
        card_x = cx - cw // 2
        card_y = 66 if sel else 82

        # Pedestal
        py = 228
        pw = 112 if sel else 102
        px0, px1 = cx - pw // 2, cx + pw // 2
        rect(d, px0 + 6, py - 2, px1 - 6, py + 2, fill=card["color"])
        rect(d, px0 + 18, py - 1, px1 - 18, py + 1, fill=card["hi"])
        bevel_box(d, px0, py + 2, px1, py + 8, C["ink_3"], C["gold_4"] if sel else C["ink_5"], C["ink_1"], outer=C["ink_0"])
        bevel_box(d, px0 + 6, py + 9, px1 - 6, py + 24, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
        bevel_box(d, px0 - 4, py + 25, px1 + 4, py + 31, C["ink_3"], C["gold_3"] if sel else C["ink_4"], C["ink_0"], outer=C["ink_0"])

        # Pedestal front plate: sealed card shows "???" until flipped!
        plate_txt = "DEFENSE · ???" if idx == 2 else card["group"]
        rect(d, cx - 34, py + 12, cx + 34, py + 22, fill=card["deep"], outline=C["gold_4"] if sel else card["color"])
        draw_text(d, cx - 34, py + 14, plate_txt, F_TINY5_8, card["hi"], align="center", w=68)

        if idx == 2:
            # Right card: STILL FACE-DOWN SEALED RELIC!
            draw_sealed_card_back(d, card_x, card_y, cw, ch, card)
            # Mystical blue-gold sparks orbiting the sealed relic
            for sx, sy, col in [(card_x - 6, card_y + 18, C["blue_5"]), (card_x + cw + 5, card_y + 34, C["gold_5"]),
                                (card_x - 4, card_y + 92, C["blue_4"]), (card_x + cw + 6, card_y + 104, C["blue_5"])]:
                draw_spark(d, sx, sy, col, C["blue_2"])
        else:
            if sel:
                d.polygon([(cx - 6, card_y - 10), (cx + 6, card_y - 10), (cx, card_y - 4)], fill=C["gold_5"])
                d.line([(cx - 5, card_y - 11), (cx + 5, card_y - 11)], fill=C["white"])
            base.draw_hero_card(img, d, card_x, card_y, cw, ch, card, icons[card["id"]], style="obsidian_relic", selected=sel)

            if idx == 0:
                # Left card: freshly flipped burst sparks around edges!
                for sx, sy in [(card_x - 5, card_y + 8), (card_x + cw + 5, card_y + 16),
                               (card_x - 4, card_y + ch - 12), (card_x + cw + 4, card_y + ch - 20)]:
                    draw_spark(d, sx, sy, C["gold_5"], C["gold_3"])
            if sel:
                by0 = card_y + ch + 8
                bevel_box(d, cx - 38, by0, cx + 38, by0 + 14, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
                draw_text(d, cx - 38, by0 + 4, "CLICK TO CLAIM", F_TINY5_8, C["white"], shadow=C["ink_0"], align="center", w=76)

    # Bottom ceremonial bar: REVEAL ALL shortcut pill + hint
    bevel_box(d, 388, 265, 488, 280, C["blue_0"], C["blue_3"], C["ink_0"], outer=C["ink_0"])
    draw_text(d, 388, 269, "REVEAL ALL  [SPACE]", F_TINY5_8, C["blue_5"], align="center", w=100)
    draw_text(d, 0, 270, "FLIP SEALED CARDS OR CLAIM ANY REVEALED RELIC", F_TINY5_8, C["gold_4"], align="center", w=380)

    base.verify_apollo(img, "R2_A_ritual_flip")
    return img


# ---------------------------------------------------------------------------
# ROUND 2 - B: Cathedral Arch (Gothic stone alcoves, sconces, Frame D cards)
# ---------------------------------------------------------------------------

def draw_sconce(d: ImageDraw.ImageDraw, cx: int, cy: int):
    """Pixel-art wall torch / brass brazier sconce."""
    # Wall iron bracket
    rect(d, cx - 2, cy + 4, cx + 2, cy + 12, fill=C["ink_4"], outline=C["ink_0"])
    # Brass cup
    rect(d, cx - 5, cy, cx + 5, cy + 4, fill=C["gold_3"], outline=C["ink_0"])
    d.line([(cx - 4, cy), (cx + 4, cy)], fill=C["gold_5"])
    # Flame (red -> orange -> gold -> white core)
    d.polygon([(cx - 4, cy - 1), (cx + 4, cy - 1), (cx, cy - 11)], fill=C["red_4"])
    d.polygon([(cx - 3, cy - 1), (cx + 3, cy - 1), (cx, cy - 8)], fill=C["gold_4"])
    d.polygon([(cx - 1, cy - 1), (cx + 1, cy - 1), (cx, cy - 5)], fill=C["gold_5"])
    d.point((cx, cy - 2), fill=C["white"])


def build_r2_b(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    d = mk_draw(img)

    # Stone sanctuary background masonry wall
    rect(d, 0, 0, W - 1, H - 1, fill=C["ink_1"])
    for by in range(0, H, 12):
        off = 12 if (by // 12) % 2 else 0
        d.line([(0, by), (W - 1, by)], fill=C["ink_0"])
        for bx in range(off, W, 24):
            d.line([(bx, by), (bx, by + 11)], fill=C["ink_0"])
            # Subtle stone highlight on upper brick edge
            if (bx + by) % 36 == 0:
                d.line([(bx + 2, by + 1), (bx + 10, by + 1)], fill=C["ink_2"])

    # Warm torchlight radial glow pools at left & right outer walls
    for sx in [22, W - 23]:
        base.dither_radial(
            img,
            (max(0, sx - 36), 54, min(W, sx + 36), 174),
            cx=sx,
            cy=104,
            rx=36,
            ry=58,
            stops=[C["gold_1"], C["gold_0"], C["ink_1"]],
        )
    d = mk_draw(img)

    # 3 Gothic Stone Alcove Niches
    alcoves = [(104, 0, False), (256, 1, True), (408, 2, False)]
    nw = 132
    for cx, idx, sel in alcoves:
        card = CARDS[idx]
        x0, x1 = cx - nw // 2, cx + nw // 2
        y_arch_top = 44 if sel else 56
        y_spring = 76 if sel else 92
        y_bot = 258

        # Recessed alcove interior (dark stone + subtle group glow gradient)
        # Fill pointed Gothic arch shape
        arr = np.array(img)
        for y in range(y_arch_top, y_bot):
            if y < y_spring:
                t = (y - y_arch_top) / max(1, y_spring - y_arch_top)
                half = int((nw // 2 - 4) * math.sqrt(t))
            else:
                half = nw // 2 - 4
            lx0, lx1 = cx - half, cx + half
            if lx1 <= lx0:
                continue
            xs = np.arange(lx0, lx1 + 1)
            # Subtle vertical glow inside alcove
            vt = (y - y_arch_top) / max(1, y_bot - y_arch_top)
            thresh = BAYER4[y % 4, xs % 4]
            c_hi = card["dark"] if sel else card["deep"]
            c_lo = C["ink_0"]
            mask = (1.0 - abs(vt - 0.55) * 1.4) > (0.25 + thresh * 0.65)
            arr[y, xs[mask]] = c_hi
            arr[y, xs[~mask]] = c_lo
        img = Image.fromarray(arr, "RGB")
        d = mk_draw(img)

        # Stone & Gold Arch Moulding Outline
        arch_hi = C["gold_5"] if sel else C["gold_3"]
        arch_mid = C["gold_3"] if sel else C["ink_4"]
        prev_l, prev_r = None, None
        for y in range(y_arch_top, y_spring + 1):
            t = (y - y_arch_top) / max(1, y_spring - y_arch_top)
            half = int((nw // 2 - 4) * math.sqrt(t))
            pl = (cx - half, y)
            pr = (cx + half, y)
            if prev_l is not None:
                d.line([prev_l, pl], fill=arch_hi)
                d.line([prev_r, pr], fill=arch_hi)
                d.line([(prev_l[0] - 2, prev_l[1]), (pl[0] - 2, pl[1])], fill=arch_mid)
                d.line([(prev_r[0] + 2, prev_r[1]), (pr[0] + 2, pr[1])], fill=arch_mid)
            prev_l, prev_r = pl, pr

        # Flanking carved stone pilasters (columns)
        for px in [x0 - 4, x1 - 4]:
            bevel_box(d, px, y_spring, px + 8, y_bot, C["ink_3"], C["ink_5"], C["ink_1"], outer=C["ink_0"])
            d.line([(px + 4, y_spring + 4), (px + 4, y_bot - 4)], fill=C["ink_2"])
            # Capital & base
            bevel_box(d, px - 2, y_spring - 4, px + 10, y_spring + 2, C["ink_4"], arch_hi, C["ink_1"], outer=C["ink_0"])
            bevel_box(d, px - 2, y_bot - 4, px + 10, y_bot + 2, C["ink_4"], C["ink_5"], C["ink_0"], outer=C["ink_0"])

        # Keystone gold gem at apex of arch
        rect(d, cx - 4, y_arch_top - 3, cx + 4, y_arch_top + 4, fill=C["gold_4"], outline=C["ink_0"])
        rect(d, cx - 2, y_arch_top - 1, cx + 2, y_arch_top + 2, fill=card["hi"])

        # Carved Stone Shelf / Pedestal inside niche base
        py = 232
        bevel_box(d, x0 + 6, py, x1 - 6, y_bot, C["ink_2"], arch_hi if sel else C["ink_4"], C["ink_0"], outer=C["ink_0"])
        rect(d, cx - 28, py + 7, cx + 28, py + 18, fill=card["deep"], outline=C["gold_4"] if sel else card["color"])
        draw_text(d, cx - 28, py + 9, card["group"], F_TINY5_8, card["hi"], align="center", w=56)

    # Outer wall sconces (warm candlelight!)
    draw_sconce(d, 19, 108)
    draw_sconce(d, W - 20, 108)

    # Top Heraldic Banner Arch Header
    bevel_box(d, 118, 8, W - 119, 39, C["ink_2"], C["gold_4"], C["ink_0"], outer=C["ink_0"])
    rect(d, 120, 10, W - 121, 37, outline=C["gold_2"])
    draw_trophy_medallion(d, 138, 23, r=10)
    draw_trophy_medallion(d, W - 139, 23, r=10)
    draw_text(d, 154, 12, "REWARD UNLOCKED", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"], align="center", w=W - 308)
    draw_text(d, 154, 27, "CHAMPION II  ·  WIN 10 MATCHES", F_TINY5_8, C["wood_4"], align="center", w=W - 308)

    # Draw the 3 cards inside alcoves using APPROVED Wood & Brass Frame D!
    cw, ch = 104, 132
    for cx, idx, sel in alcoves:
        card = CARDS[idx]
        card_x = cx - cw // 2
        card_y = 72 if sel else 88
        draw_card_frame_d_parchment(img, d, card_x, card_y, cw, ch, card, icons[card["id"]], selected=sel, light_desc=False)

        if sel:
            by0 = card_y + ch + 7
            bevel_box(d, cx - 40, by0, cx + 40, by0 + 16, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
            draw_text(d, cx - 40, by0 + 5, "CLAIM RELIC", F_TINY5_8, C["white"], shadow=C["ink_0"], align="center", w=80)

    # Bottom stone floor ledge
    rect(d, 0, 260, W - 1, H - 1, fill=C["ink_2"])
    d.line([(0, 260), (W - 1, 260)], fill=C["gold_3"])
    d.line([(0, 261), (W - 1, 261)], fill=C["ink_0"])
    draw_text(d, 0, 270, "SELECT ONE SANCTUARY RELIC FOR YOUR COLLECTION", F_TINY5_8, C["gold_4"], align="center", w=W)

    base.verify_apollo(img, "R2_B_cathedral_arch")
    return img


# ---------------------------------------------------------------------------
# ROUND 2 - C: Radiant Burst (Sunburst glory rays + unified grand dais + CTA)
# ---------------------------------------------------------------------------

def build_r2_c(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])

    # Radial sunburst rays emanating from top-center trophy crest (256, 24)
    arr = np.array(img)
    yy, xx = np.mgrid[0:H, 0:W]
    dx = xx - 256.0
    dy = yy - 24.0
    dist = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    # 16 alternating golden-crimson rays fading softly into deep obsidian
    ray_wave = 0.5 + 0.5 * np.cos(ang * 14.0)
    radial_fade = np.clip(1.0 - dist / 340.0, 0.0, 1.0)
    val = (0.35 + 0.65 * ray_wave) * (radial_fade ** 1.35)
    thresh = BAYER4[yy % 4, xx % 4]

    # Map intensity into obsidian -> deep purple -> warm crimson-gold core
    arr[:, :] = C["ink_0"]
    m1 = val > (0.12 + thresh * 0.22)
    m2 = val > (0.32 + thresh * 0.25)
    m3 = val > (0.56 + thresh * 0.25)
    m4 = val > (0.76 + thresh * 0.20)
    arr[m1] = C["ink_1"]
    arr[m2] = C["purp_0"]
    arr[m3] = C["red_1"]
    arr[m4] = C["gold_1"]

    # Extra radiant crimson-gold halo directly behind elevated center hero card
    c_dist = np.sqrt(((xx - 256.0) / 96.0) ** 2 + ((yy - 126.0) / 88.0) ** 2)
    c_val = np.clip(1.0 - c_dist, 0.0, 1.0)
    cm2 = c_val > (0.48 + thresh * 0.30)
    cm1 = (c_val > (0.18 + thresh * 0.30)) & ~cm2
    arr[cm1] = C["red_2"]
    arr[cm2] = C["red_3"]

    img = Image.fromarray(arr, "RGB")
    d = mk_draw(img)
    draw_corner_filigree(d, C["gold_4"], C["gold_2"])

    # Top Grand Trophy Crest with laurel wings
    draw_trophy_medallion(d, 256, 20, r=12)
    # Laurel wing ticks left & right
    for side in (-1, 1):
        for k in range(5):
            lx = 256 + side * (17 + k * 5)
            ly = 22 - (k % 2) * 2
            d.line([(lx, ly), (lx + side * 3, ly - 3)], fill=C["gold_5"] if k < 3 else C["gold_3"])
            d.point((lx + side * 2, ly + 1), fill=C["gold_2"])
    draw_text(d, 0, 36, "CHAMPION II REWARD", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"], align="center", w=W)
    draw_text(d, 0, 50, "WIN 10 MATCHES  ·  CHOOSE ONE CARD", F_TINY5_8, C["wood_4"], align="center", w=W)

    # Unified Stepped Ceremonial Grand Dais at the bottom (y=212..287)
    # Outer wide steps
    bevel_box(d, 22, 232, W - 23, 280, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
    # Upper wide stone stage
    bevel_box(d, 36, 222, W - 37, 236, C["ink_3"], C["gold_3"], C["ink_1"], outer=C["ink_0"])
    # Raised central crimson-carpeted throne podium!
    bevel_box(d, 166, 214, 346, 280, C["ink_3"], C["gold_5"], C["ink_1"], outer=C["ink_0"])
    rect(d, 174, 216, 338, 278, fill=C["red_1"], outline=C["gold_3"])
    d.line([(176, 216), (176, 278)], fill=C["gold_4"])
    d.line([(336, 216), (336, 278)], fill=C["gold_4"])

    # Side cards (slightly lower, resting cleanly on side wings of the grand dais)
    side_cw, side_ch = 100, 128
    for cx, idx in [(98, 0), (414, 2)]:
        card = CARDS[idx]
        card_x = cx - side_cw // 2
        card_y = 86
        # Cast shadow on dais
        rect(d, card_x + 4, 224, card_x + side_cw - 4, 227, fill=C["ink_0"])
        # Category plate on side wing of dais
        rect(d, cx - 32, 244, cx + 32, 256, fill=card["deep"], outline=card["color"])
        draw_text(d, cx - 32, 247, card["group"], F_TINY5_8, card["hi"], align="center", w=64)
        draw_text(d, cx - 44, 262, "CLICK TO INSPECT", F_TINY5_8, C["ink_5"], align="center", w=88)

        base.draw_hero_card(img, d, card_x, card_y, side_cw, side_ch, card, icons[card["id"]], style="obsidian_relic", selected=False)

    # Hero Center Card (LARGER & elevated with golden crown wings behind top!)
    hcw, hch = 114, 140
    hx, hy = 256 - hcw // 2, 66
    # Golden wings behind top of hero card
    for side in (-1, 1):
        wx0 = 256 + side * (hcw // 2 + 2)
        d.polygon([(wx0, hy + 10), (wx0 + side * 16, hy + 2), (wx0 + side * 12, hy + 14)], fill=C["gold_4"])
        d.polygon([(wx0, hy + 16), (wx0 + side * 12, hy + 14), (wx0 + side * 8, hy + 22)], fill=C["gold_3"])
        d.line([(wx0, hy + 10), (wx0 + side * 16, hy + 2)], fill=C["gold_5"])

    # Sparkles around hero card
    for sx, sy in [(hx - 10, hy + 42), (hx + hcw + 10, hy + 38), (hx - 8, hy + 108), (hx + hcw + 8, hy + 114), (256, hy - 8)]:
        draw_spark(d, sx, sy, C["white"], C["gold_4"])

    # Hero card drawn with high-contrast gold-trimmed obsidian relic frame
    base.draw_hero_card(img, d, hx, hy, hcw, hch, CARDS[1], icons[CARDS[1]["id"]], style="obsidian_relic", selected=True)

    # Prominent Sculpted CLAIM Button anchored right into the central grand dais!
    bx0, by0, bx1, by1 = 184, 228, 328, 256
    rect(d, bx0 + 2, by0 + 2, bx1 + 2, by1 + 2, fill=C["ink_0"])
    bevel_box(d, bx0, by0, bx1, by1, C["red_3"], C["red_5"], C["red_1"], outer=C["gold_5"])
    rect(d, bx0 + 2, by0 + 2, bx1 - 2, by1 - 2, outline=C["gold_4"])
    draw_rivet(d, bx0 + 5, by0 + 13)
    draw_rivet(d, bx1 - 6, by0 + 13)
    draw_text(d, bx0, by0 + 8, "CLAIM CARD", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=bx1 - bx0)
    draw_text(d, 176, 263, "CHAIN REACTION  ·  MANA 3", F_TINY5_8, C["gold_5"], align="center", w=160)

    base.verify_apollo(img, "R2_C_radiant_burst")
    return img


# ---------------------------------------------------------------------------
# ROUND 2 - D: Tactical Shrine (Minesweeper cell-plinths + max legibility)
# ---------------------------------------------------------------------------

def draw_cell_plinth(d: ImageDraw.ImageDraw, cx: int, py: int, pw: int, card: dict, sel: bool):
    """Pedestal sculpted like a heavy bevelled minesweeper board cell with brass rivets & runes."""
    x0, x1 = cx - pw // 2, cx + pw // 2
    # Glowing upper energy rim
    rect(d, x0 + 6, py - 2, x1 - 6, py + 1, fill=card["color"])
    rect(d, x0 + 20, py - 1, x1 - 20, py, fill=card["hi"])
    # Heavy bevelled armored cell top (echoes board closed cell)
    bevel_box(d, x0, py + 2, x1, py + 10, C["ink_3"], C["gold_5"] if sel else C["gray_0"], C["ink_1"], outer=C["ink_0"])
    # Side recessed armored body with corner rivets
    bevel_box(d, x0 + 4, py + 11, x1 - 4, py + 31, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
    for rx, ry in [(x0 + 7, py + 14), (x1 - 8, py + 14), (x0 + 7, py + 27), (x1 - 8, py + 27)]:
        draw_rivet(d, rx, ry, hi=C["gold_5"] if sel else C["gray_1"], lo=C["ink_0"])
    # Two-line tactical engraving: GROUP + ROLE TAG
    rect(d, cx - 38, py + 12, cx + 38, py + 30, fill=card["deep"], outline=C["gold_4"] if sel else card["color"])
    draw_text(d, cx - 38, py + 14, card["group"], F_TINY5_8, card["hi"], align="center", w=76)
    draw_text(d, cx - 38, py + 22, card["tag"], F_TINY5_8, C["gray_2"], align="center", w=76)


def build_r2_d(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 0, W, H), [C["ink_0"], C["ink_1"], C["ink_2"], C["ink_1"], C["ink_0"]])

    shrines = [(94, 0, False), (256, 1, True), (418, 2, False)]
    img = draw_light_shafts(img, shrines, y_top=36, y_bot=266)
    d = mk_draw(img)

    # Subtle minesweeper-grid blueprint floor lines near bottom (y=232..287)
    for gy in [238, 250, 264, 278]:
        d.line([(16, gy), (W - 17, gy)], fill=C["ink_2"])
    # Glowing rune conduits connecting the 3 plinths horizontally
    d.line([(146, 249), (196, 249)], fill=C["gold_2"])
    d.line([(316, 249), (366, 249)], fill=C["blue_2"])
    for gx in [160, 178, 334, 352]:
        d.rectangle([gx, 248, gx + 3, 250], fill=C["gold_4"] if gx < 256 else C["blue_4"])

    # Top Tactical Achievement Header Bar (clean, informative, integrated)
    bevel_box(d, 16, 8, W - 17, 36, C["ink_1"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
    d.line([(16, 36), (W - 17, 36)], fill=C["gold_3"])
    draw_trophy_medallion(d, 34, 22, r=10)
    draw_text(d, 50, 12, "REWARD UNLOCKED", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    draw_text(d, 50, 26, "CHAMPION II · WIN 10 MATCHES (10/10)", F_TINY5_8, C["gray_1"])

    # Right side of top bar: collection progress pill + 1 of 3 badge
    bevel_box(d, W - 186, 13, W - 96, 31, C["ink_2"], C["ink_4"], C["ink_0"])
    draw_text(d, W - 186, 19, "COLLECTION 14/48", F_TINY5_8, C["gray_2"], align="center", w=90)
    bevel_box(d, W - 90, 13, W - 24, 31, C["gold_0"], C["gold_4"], C["ink_0"])
    draw_text(d, W - 90, 19, "PICK 1 OF 3", F_TINY5_8, C["gold_5"], align="center", w=66)

    # 3 Cell-Plinths + High-Contrast Frame D Cards (light parchment descriptions!)
    cw, ch = 108, 132
    for cx, idx, sel in shrines:
        card = CARDS[idx]
        card_x = cx - cw // 2
        card_y = 60 if sel else 76

        # Small crisp "NEW" diamond tag above each unowned card
        nt_y = card_y - 16
        bevel_box(d, cx - 22, nt_y, cx + 22, nt_y + 10, C["gold_0"] if not sel else C["red_2"], C["gold_5"] if sel else C["gold_3"], C["ink_0"], outer=C["ink_0"])
        draw_text(d, cx - 22, nt_y + 2, "NEW CARD", F_TINY5_8, C["gold_5"] if sel else C["wood_4"], align="center", w=44)

        # Minesweeper cell-plinth below
        draw_cell_plinth(d, cx, 224, 114 if sel else 104, card, sel)

        # Card with APPROVED wood & brass frame + bright parchment description for max legibility!
        draw_card_frame_d_parchment(img, d, card_x, card_y, cw, ch, card, icons[card["id"]], selected=sel, light_desc=True)

        if sel:
            # Crisp 1-click claim strip hovering cleanly between card & plinth
            by0 = card_y + ch + 8
            bevel_box(d, cx - 44, by0, cx + 44, by0 + 16, C["green_2"], C["green_4"], C["green_0"], outer=C["ink_0"])
            draw_text(d, cx - 44, by0 + 5, "CLAIM CARD", F_TINY5_8, C["white"], shadow=C["green_0"], align="center", w=88)

    # Bottom minimal status line
    draw_text(d, 0, 270, "CLICK ANY CARD TO ADD IT TO YOUR DECK POOL", F_TINY5_8, C["gray_0"], align="center", w=W)

    base.verify_apollo(img, "R2_D_tactical_shrine")
    return img


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    icons = {c["id"]: base.get_card_icon_64x42(c["id"]) for c in CARDS}

    variants = [
        ("A_ritual_flip.png", build_r2_a),
        ("B_cathedral_arch.png", build_r2_b),
        ("C_radiant_burst.png", build_r2_c),
        ("D_tactical_shrine.png", build_r2_d),
    ]
    for fname, fn in variants:
        im = fn(icons)
        out_path = OUT_DIR / fname
        im.save(out_path)
        print(f"Saved {out_path} ({im.size}, Apollo verified)")


if __name__ == "__main__":
    main()
