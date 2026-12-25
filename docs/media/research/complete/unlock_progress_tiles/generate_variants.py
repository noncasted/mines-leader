#!/usr/bin/env python3
"""Generate 4 radically different 512x288 Apollo-palette pixel-art UI mockups
for the Unlocks progress tiles tab (MenuUnlocks / MenuUnlockEntry / Menu_Unlocks_Row).

Outputs in docs/media/research/complete/unlock_progress_tiles/:
  A_relic_chain.png      - Connected obsidian & gold relic chains (Gilded Altar sibling)
  B_sapper_board.png     - Left series rail + 5 Minesweeper battlefield cell tiles
  C_parchment_ledger.png - Warm mahogany & light-parchment contract strips with wax seals
  D_mastery_cards.png    - 2-column Mastery Cards with 5-tier pip track & active/claim focus
"""

import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

REPO = Path("/projects/mines-leader")
R1 = REPO / "docs/media/research/complete/unlock_reward_ui"
sys.path.insert(0, str(R1))
import generate_variants as base  # noqa: E402

C = base.C
W, H = base.W, base.H
BAYER4 = base.BAYER4
F_ITHACA_16 = base.F_ITHACA_16
F_M5X7_16 = base.F_M5X7_16
F_TINY5_8 = base.F_TINY5_8
OUT_DIR = REPO / "docs/media/research/complete/unlock_progress_tiles"

# Real achievement series data (matching shared/Configs/InGameAchievementOptions.cs)
# Status codes: 0=Taken, 1=Available, 2=InProgress, 3=Locked
SERIES = [
    {
        "name": "CHAMPION",
        "accent": C["gold_4"],
        "accent_hi": C["gold_5"],
        "accent_deep": C["gold_0"],
        "glyph": "crown",
        "tiers": [
            {"tier": "I", "desc": "Win 1 match", "short": "1 win", "prog": 1, "targ": 1, "st": 0, "card": "Excavator", "card_lbl": "EXCAVATOR", "grp": C["gold_3"]},
            {"tier": "II", "desc": "Win 10 matches", "short": "10 wins", "prog": 10, "targ": 10, "st": 1, "card": None, "card_lbl": "", "grp": C["gold_4"]},
            {"tier": "III", "desc": "Win 100 matches", "short": "100 wins", "prog": 34, "targ": 100, "st": 2, "card": None, "card_lbl": "", "grp": C["ink_4"]},
            {"tier": "IV", "desc": "Win 1K matches", "short": "1K wins", "prog": 0, "targ": 1000, "st": 3, "card": None, "card_lbl": "", "grp": C["ink_3"]},
            {"tier": "V", "desc": "Win 10K matches", "short": "10K wins", "prog": 0, "targ": 10000, "st": 3, "card": None, "card_lbl": "", "grp": C["ink_3"]},
        ],
    },
    {
        "name": "FLAG BEARER",
        "accent": C["red_4"],
        "accent_hi": C["red_5"],
        "accent_deep": C["red_1"],
        "glyph": "flag",
        "tiers": [
            {"tier": "I", "desc": "Set 10 flags", "short": "10 flags", "prog": 10, "targ": 10, "st": 0, "card": "Shield", "card_lbl": "SHIELD", "grp": C["blue_2"]},
            {"tier": "II", "desc": "Set 100 flags", "short": "100 flags", "prog": 100, "targ": 100, "st": 0, "card": "ChainReaction", "card_lbl": "CHAIN R.", "grp": C["red_3"]},
            {"tier": "III", "desc": "Set 1K flags", "short": "1K flags", "prog": 640, "targ": 1000, "st": 2, "card": None, "card_lbl": "", "grp": C["ink_4"]},
            {"tier": "IV", "desc": "Set 10K flags", "short": "10K flags", "prog": 0, "targ": 10000, "st": 3, "card": None, "card_lbl": "", "grp": C["ink_3"]},
            {"tier": "V", "desc": "Set 100K flags", "short": "100K flags", "prog": 0, "targ": 100000, "st": 3, "card": None, "card_lbl": "", "grp": C["ink_3"]},
        ],
    },
    {
        "name": "BOMB SQUAD",
        "accent": C["red_3"],
        "accent_hi": C["gold_5"],
        "accent_deep": C["red_0"],
        "glyph": "mine",
        "tiers": [
            {"tier": "I", "desc": "Detonate 5 mines", "short": "5 mines", "prog": 5, "targ": 5, "st": 0, "card": "Adrenaline", "card_lbl": "ADRENAL.", "grp": C["green_3"]},
            {"tier": "II", "desc": "Detonate 50 mines", "short": "50 mines", "prog": 50, "targ": 50, "st": 1, "card": None, "card_lbl": "", "grp": C["gold_4"]},
            {"tier": "III", "desc": "Detonate 500 mines", "short": "500 mines", "prog": 112, "targ": 500, "st": 2, "card": None, "card_lbl": "", "grp": C["ink_4"]},
            {"tier": "IV", "desc": "Detonate 5K mines", "short": "5K mines", "prog": 0, "targ": 5000, "st": 3, "card": None, "card_lbl": "", "grp": C["ink_3"]},
            {"tier": "V", "desc": "Detonate 50K mines", "short": "50K mines", "prog": 0, "targ": 50000, "st": 3, "card": None, "card_lbl": "", "grp": C["ink_3"]},
        ],
    },
    {
        "name": "EXCAVATOR",
        "accent": C["green_3"],
        "accent_hi": C["green_5"],
        "accent_deep": C["green_0"],
        "glyph": "shovel",
        "tiers": [
            {"tier": "I", "desc": "Open 50 cells", "short": "50 cells", "prog": 50, "targ": 50, "st": 0, "card": "Bloodhound", "card_lbl": "BLOODH.", "grp": C["gold_3"]},
            {"tier": "II", "desc": "Open 500 cells", "short": "500 cells", "prog": 500, "targ": 500, "st": 0, "card": "Sonar", "card_lbl": "SONAR", "grp": C["gold_3"]},
            {"tier": "III", "desc": "Open 5K cells", "short": "5K cells", "prog": 5000, "targ": 5000, "st": 0, "card": "Lockdown", "card_lbl": "LOCKDOWN", "grp": C["purp_3"]},
            {"tier": "IV", "desc": "Open 50K cells", "short": "50K cells", "prog": 18400, "targ": 50000, "st": 2, "card": None, "card_lbl": "", "grp": C["ink_4"]},
            {"tier": "V", "desc": "Open 500K cells", "short": "500K cells", "prog": 0, "targ": 500000, "st": 3, "card": None, "card_lbl": "", "grp": C["ink_3"]},
        ],
    },
    {
        "name": "CARD SLINGER",
        "accent": C["blue_3"],
        "accent_hi": C["blue_5"],
        "accent_deep": C["blue_0"],
        "glyph": "card",
        "tiers": [
            {"tier": "I", "desc": "Play 25 cards", "prog": 25, "targ": 25, "st": 0, "card": "Shield", "grp": C["blue_2"]},
            {"tier": "II", "desc": "Play 250 cards", "prog": 190, "targ": 250, "st": 2, "card": None, "grp": C["ink_4"]},
            {"tier": "III", "desc": "Play 2.5K cards", "prog": 0, "targ": 2500, "st": 3, "card": None, "grp": C["ink_3"]},
            {"tier": "IV", "desc": "Play 25K cards", "prog": 0, "targ": 25000, "st": 3, "card": None, "grp": C["ink_3"]},
            {"tier": "V", "desc": "Play 250K cards", "prog": 0, "targ": 250000, "st": 3, "card": None, "grp": C["ink_3"]},
        ],
    },
    {
        "name": "WARMONGER",
        "accent": C["purp_4"],
        "accent_hi": C["purp_5"],
        "accent_deep": C["purp_0"],
        "glyph": "mine",
        "tiers": [
            {"tier": "I", "desc": "Play 10 Attack", "prog": 10, "targ": 10, "st": 1, "card": None, "grp": C["red_3"]},
            {"tier": "II", "desc": "Play 50 Attack", "prog": 10, "targ": 50, "st": 2, "card": None, "grp": C["ink_4"]},
            {"tier": "III", "desc": "Play 250 Attack", "prog": 0, "targ": 250, "st": 3, "card": None, "grp": C["ink_3"]},
            {"tier": "IV", "desc": "Play 1K Attack", "prog": 0, "targ": 1000, "st": 3, "card": None, "grp": C["ink_3"]},
            {"tier": "V", "desc": "Play 5K Attack", "prog": 0, "targ": 5000, "st": 3, "card": None, "grp": C["ink_3"]},
        ],
    },
]


def mk_draw(img):
    return base.mk_draw(img)


def rect(d, x0, y0, x1, y1, fill=None, outline=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def bevel_box(d, x0, y0, x1, y1, fill, hi, lo, outer=None):
    base.bevel_box(d, x0, y0, x1, y1, fill, hi, lo, outer=outer)


def draw_text(d, x, y, txt, font, fill, shadow=None, align="left", w=0):
    base.draw_text(d, x, y, txt, font, fill, shadow=shadow, align=align, w=w)


def fmt_num(n: int) -> str:
    if n >= 100000:
        return f"{n // 1000}K"
    if n >= 10000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    if n >= 1000:
        return f"{n / 1000:.1f}K".replace(".0K", "K")
    return str(n)


def draw_mini_icon(img: Image.Image, d: ImageDraw.ImageDraw, icons: dict, name: str, x: int, y: int, w: int, h: int, border_c):
    rect(d, x - 1, y - 1, x + w, y + h, fill=C["ink_0"], outline=border_c)
    ic = icons[name].resize((w, h), Image.NEAREST)
    img.paste(ic, (x, y), ic)


def draw_glyph(d: ImageDraw.ImageDraw, kind: str, cx: int, cy: int, col, hi):
    if kind == "crown":
        d.line([(cx - 4, cy + 3), (cx + 4, cy + 3)], fill=col)
        d.line([(cx - 4, cy + 2), (cx + 4, cy + 2)], fill=hi)
        d.polygon([(cx - 4, cy + 2), (cx - 4, cy - 2), (cx - 1, cy + 1), (cx, cy - 3), (cx + 1, cy + 1), (cx + 4, cy - 2), (cx + 4, cy + 2)], fill=col)
        d.point((cx, cy - 3), fill=hi)
        d.point((cx - 4, cy - 2), fill=hi)
        d.point((cx + 4, cy - 2), fill=hi)
    elif kind == "flag":
        d.line([(cx - 2, cy - 4), (cx - 2, cy + 4)], fill=C["gray_2"])
        d.polygon([(cx - 1, cy - 4), (cx + 4, cy - 2), (cx - 1, cy)], fill=col)
        d.point((cx, cy - 3), fill=hi)
        d.line([(cx - 4, cy + 4), (cx, cy + 4)], fill=C["gray_0"])
    elif kind == "mine":
        base.draw_mine_emblem(d, cx, cy, col, hi, C["white"])
    elif kind == "shovel":
        d.line([(cx - 3, cy + 3), (cx + 3, cy - 3)], fill=C["wood_2"])
        rect(d, cx - 4, cy + 1, cx - 1, cy + 4, fill=C["gray_1"], outline=C["ink_0"])
        rect(d, cx + 2, cy - 4, cx + 4, cy - 2, fill=hi)
    elif kind == "card":
        rect(d, cx - 3, cy - 4, cx + 3, cy + 4, fill=col, outline=hi)
        rect(d, cx - 1, cy - 2, cx + 1, cy + 1, fill=C["ink_0"])
        d.point((cx, cy - 1), fill=C["gold_5"])


def draw_check(d: ImageDraw.ImageDraw, x: int, y: int, col):
    d.line([(x, y + 2), (x + 2, y + 4)], fill=col)
    d.line([(x + 2, y + 4), (x + 6, y)], fill=col)


def draw_sealed_mini_card(d: ImageDraw.ImageDraw, x: int, y: int, w: int = 13, h: int = 17):
    """Tiny glowing sealed relic card icon matching Gilded Altar Round 2 A!"""
    rect(d, x - 1, y - 1, x + w + 1, y + h + 1, outline=C["gold_5"])
    bevel_box(d, x, y, x + w, y + h, C["ink_1"], C["gold_4"], C["gold_2"])
    cx, cy = x + w // 2, y + h // 2
    rect(d, cx - 3, cy - 3, cx + 3, cy + 3, fill=C["gold_3"], outline=C["gold_5"])
    rect(d, cx - 1, cy - 1, cx + 1, cy + 1, fill=C["white"])


def draw_progress_bar(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, frac: float, fill_c, hi_c, bg_c=None):
    bg = bg_c or C["ink_0"]
    rect(d, x0, y0, x1, y1, fill=bg, outline=C["ink_0"])
    w = max(0, int((x1 - x0 - 2) * max(0.0, min(1.0, frac))))
    if w > 0:
        rect(d, x0 + 1, y0 + 1, x0 + 1 + w, y1 - 1, fill=fill_c)
        d.line([(x0 + 1, y0 + 1), (x0 + 1 + w, y0 + 1)], fill=hi_c)


def draw_scrollbar(d: ImageDraw.ImageDraw, y0: int, y1: int, thumb_y0: int, thumb_y1: int):
    x0, x1 = W - 9, W - 4
    rect(d, x0, y0, x1, y1, fill=C["ink_0"], outline=C["ink_2"])
    bevel_box(d, x0 + 1, thumb_y0, x1 - 1, thumb_y1, C["ink_4"], C["ink_5"], C["ink_2"])


# ---------------------------------------------------------------------------
# VARIANT A — Relic Chain (Obsidian & Gold connected progression chains)
# ---------------------------------------------------------------------------

def build_variant_a(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 18, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Top Summary Ribbon (y=22..40)
    bevel_box(d, 10, 21, W - 15, 39, C["ink_1"], C["ink_3"], C["ink_0"], outer=C["ink_0"])
    d.line([(10, 39), (W - 15, 39)], fill=C["gold_3"])
    draw_text(d, 18, 25, "RELIC UNLOCKS", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    # Overall counters
    rect(d, 146, 25, 248, 35, fill=C["gold_0"], outline=C["gold_4"])
    draw_text(d, 146, 27, "3 REWARDS READY!", F_TINY5_8, C["gold_5"], align="center", w=102)
    draw_text(d, W - 155, 27, "UNLOCKED  14 / 70", F_TINY5_8, C["gray_1"], align="right", w=132)

    # 4 visible rows of connected 5-tier obsidian & gold relic stones
    row_y0 = 45
    row_h = 56
    row_gap = 4
    tile_w = 88
    tile_h = 37
    tile_gap = 8
    start_x = 12

    for r_idx in range(4):
        s = SERIES[r_idx]
        ry = row_y0 + r_idx * (row_h + row_gap)
        if ry + row_h > H:
            break

        # Row subtle dark band + header strip
        done_cnt = sum(1 for t in s["tiers"] if t["st"] == 0)
        avail_cnt = sum(1 for t in s["tiers"] if t["st"] == 1)
        draw_glyph(d, s["glyph"], start_x + 6, ry + 6, s["accent"], s["accent_hi"])
        draw_text(d, start_x + 16, ry + 2, s["name"], F_TINY5_8, C["gold_5"] if avail_cnt else C["gray_2"])
        draw_text(d, start_x + 98, ry + 2, f"{done_cnt}/5 CLAIMED", F_TINY5_8, C["ink_5"])
        if avail_cnt:
            draw_text(d, W - 110, ry + 2, "CLICK GOLDEN SEAL", F_TINY5_8, C["gold_4"], align="right", w=92)

        ty = ry + 14
        # Connecting chain conduit bars between the 5 tiles
        for c_idx in range(4):
            lx0 = start_x + c_idx * (tile_w + tile_gap) + tile_w
            lx1 = lx0 + tile_gap
            mid_y = ty + tile_h // 2
            st_l = s["tiers"][c_idx]["st"]
            st_r = s["tiers"][c_idx + 1]["st"]
            lit = st_l in (0, 1) and st_r in (0, 1, 2)
            rect(d, lx0, mid_y - 2, lx1, mid_y + 2, fill=C["ink_0"])
            d.line([(lx0, mid_y), (lx1, mid_y)], fill=C["gold_4"] if lit else C["ink_3"])
            if lit:
                d.point(((lx0 + lx1) // 2, mid_y - 1), fill=C["gold_5"])

        for c_idx, t in enumerate(s["tiers"]):
            tx = start_x + c_idx * (tile_w + tile_gap)
            st = t["st"]

            if st == 0:  # Taken: dark stone + claimed card thumbnail + gold check!
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
                rect(d, tx + 1, ty + 1, tx + tile_w - 1, ty + 2, fill=C["gold_2"])
                # Claimed card mini art on left!
                draw_mini_icon(img, d, icons, t["card"], tx + 5, ty + 8, 24, 16, t["grp"])
                draw_text(d, tx + 33, ty + 7, t["short"], F_TINY5_8, C["gray_1"])
                draw_text(d, tx + 33, ty + 17, t["card_lbl"], F_TINY5_8, C["gold_4"])
                draw_check(d, tx + tile_w - 11, ty + tile_h - 10, C["green_4"])

            elif st == 1:  # Available: glowing golden relic tile + mini sealed card + CLAIM!
                rect(d, tx - 2, ty - 2, tx + tile_w + 2, ty + tile_h + 2, outline=C["gold_3"])
                rect(d, tx - 1, ty - 1, tx + tile_w + 1, ty + tile_h + 1, outline=C["gold_5"])
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["gold_0"], C["gold_4"], C["red_1"])
                draw_sealed_mini_card(d, tx + 6, ty + 10, 14, 18)
                draw_text(d, tx + 26, ty + 6, t["short"].upper(), F_TINY5_8, C["white"])
                # Crimson CLAIM pill
                bevel_box(d, tx + 26, ty + 18, tx + tile_w - 6, ty + 31, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
                draw_text(d, tx + 26, ty + 21, "CLAIM RELIC", F_TINY5_8, C["white"], align="center", w=tile_w - 32)
                # Tiny corner sparks
                d.point((tx - 3, ty + 4), fill=C["gold_5"])
                d.point((tx + tile_w + 3, ty + tile_h - 5), fill=C["white"])

            elif st == 2:  # InProgress: slate tablet + crisp progress bar + Roman tier badge
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["ink_2"], C["blue_2"], C["ink_0"], outer=C["ink_0"])
                rect(d, tx + 4, ty + 4, tx + 16, ty + 14, fill=C["blue_0"], outline=C["blue_3"])
                draw_text(d, tx + 4, ty + 6, t["tier"], F_TINY5_8, C["blue_5"], align="center", w=12)
                draw_text(d, tx + 20, ty + 6, t["short"], F_TINY5_8, C["gray_2"])
                # Progress bar + numbers
                frac = t["prog"] / max(1, t["targ"])
                draw_progress_bar(d, tx + 5, ty + 25, tx + tile_w - 5, ty + 32, frac, C["gold_3"], C["gold_5"], C["ink_0"])
                draw_text(d, tx + 5, ty + 16, f"{fmt_num(t['prog'])} / {fmt_num(t['targ'])}", F_TINY5_8, C["wood_4"], align="center", w=tile_w - 10)

            else:  # Locked: carved dark obsidian slab + padlock + Roman numeral
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["ink_1"], C["ink_2"], C["ink_0"], outer=C["ink_0"])
                base.draw_padlock(d, tx + tile_w // 2 - 3, ty + 8, C["ink_4"])
                draw_text(d, tx, ty + 22, f"TIER {t['tier']}", F_TINY5_8, C["ink_4"], align="center", w=tile_w)

    draw_scrollbar(d, 44, H - 8, 48, 128)
    base.verify_apollo(img, "A_relic_chain")
    return img


# ---------------------------------------------------------------------------
# VARIANT B — Sapper Board (Left series column + 5 Minesweeper cell tiles)
# ---------------------------------------------------------------------------

def build_variant_b(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_1"])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Subtle dark slate tactical grid background
    for gx in range(0, W, 16):
        d.line([(gx, 18), (gx, H)], fill=C["ink_0"])
    for gy in range(18, H, 16):
        d.line([(0, gy), (W, gy)], fill=C["ink_0"])

    # Compact industrial header strip
    rect(d, 0, 18, W - 1, 35, fill=C["ink_2"])
    d.line([(0, 35), (W - 1, 35)], fill=C["wood_2"])
    draw_text(d, 14, 22, "FIELD MILESTONES", F_ITHACA_16, C["wood_5"], shadow=C["ink_0"])
    draw_text(d, 154, 24, "COMPLETE CELLS TO EARN CARD DROPS", F_TINY5_8, C["gray_0"])
    bevel_box(d, W - 108, 20, W - 14, 33, C["gold_0"], C["gold_4"], C["ink_0"])
    draw_text(d, W - 108, 23, "3 READY TO OPEN", F_TINY5_8, C["gold_5"], align="center", w=94)

    # 4 visible rows: Left Series Plaque (106px) + 5 Minesweeper Battlefield Cells (70x52 each)
    row_y0 = 41
    row_h = 56
    row_gap = 5
    left_w = 104
    cell_w = 70
    cell_h = 50
    cell_gap = 6

    for r_idx in range(4):
        s = SERIES[r_idx]
        ry = row_y0 + r_idx * (row_h + row_gap)
        if ry + row_h > H:
            break

        # Timber & steel rail plate holding the row
        bevel_box(d, 8, ry, W - 14, ry + row_h, C["ink_2"], C["ink_3"], C["ink_0"], outer=C["ink_0"])

        # Left Series Emblem Block
        bevel_box(d, 11, ry + 3, 11 + left_w, ry + row_h - 3, C["ink_1"], C["ink_4"], C["ink_0"])
        rect(d, 12, ry + 4, 15, ry + row_h - 4, fill=s["accent"])
        draw_glyph(d, s["glyph"], 26, ry + 18, s["accent"], s["accent_hi"])
        draw_text(d, 36, ry + 12, s["name"], F_TINY5_8, C["white"])
        # 5 tiny completion squares under series name
        for pi, t in enumerate(s["tiers"]):
            px = 36 + pi * 12
            py = ry + 26
            pcol = C["green_3"] if t["st"] == 0 else (C["gold_4"] if t["st"] == 1 else (C["blue_3"] if t["st"] == 2 else C["ink_3"]))
            rect(d, px, py, px + 8, py + 6, fill=pcol, outline=C["ink_0"])
        done_cnt = sum(1 for t in s["tiers"] if t["st"] == 0)
        draw_text(d, 36, ry + 38, f"TIER {done_cnt}/5", F_TINY5_8, C["gray_0"])

        # 5 Minesweeper Cells!
        cx0 = 11 + left_w + 8
        cy = ry + 3
        for c_idx, t in enumerate(s["tiers"]):
            tx = cx0 + c_idx * (cell_w + cell_gap)
            st = t["st"]

            if st == 0:  # Opened earth/wood cell -> reveals claimed card icon!
                bevel_box(d, tx, cy, tx + cell_w, cy + cell_h, C["gold_0"], C["ink_0"], C["wood_1"])
                draw_mini_icon(img, d, icons, t["card"], tx + 11, cy + 5, 48, 28, t["grp"])
                draw_text(d, tx + 2, cy + 38, t["card_lbl"], F_TINY5_8, C["wood_4"], align="center", w=cell_w - 4)
                # Green cleared corner badge
                rect(d, tx + cell_w - 11, cy + 2, tx + cell_w - 2, cy + 11, fill=C["green_2"], outline=C["ink_0"])
                draw_check(d, tx + cell_w - 10, cy + 4, C["white"])

            elif st == 1:  # Flagged golden ready cell -> glowing beacon + flag + CLAIM!
                rect(d, tx - 1, cy - 1, tx + cell_w + 1, cy + cell_h + 1, outline=C["gold_5"])
                bevel_box(d, tx, cy, tx + cell_w, cy + cell_h, C["gold_3"], C["gold_5"], C["gold_1"])
                # Small red flag emblem top-center
                draw_glyph(d, "flag", tx + cell_w // 2, cy + 12, C["red_3"], C["red_5"])
                draw_text(d, tx + 2, cy + 21, t["short"].upper(), F_TINY5_8, C["ink_0"], align="center", w=cell_w - 4)
                rect(d, tx + 8, cy + 32, tx + cell_w - 8, cy + 45, fill=C["red_3"], outline=C["ink_0"])
                draw_text(d, tx + 8, cy + 35, "CLAIM!", F_TINY5_8, C["white"], align="center", w=cell_w - 16)

            elif st == 2:  # Active digging cell -> steel bevel + green-gold progress fill!
                bevel_box(d, tx, cy, tx + cell_w, cy + cell_h, C["ink_3"], C["ink_5"], C["ink_1"])
                draw_text(d, tx + 3, cy + 5, f"TIER {t['tier']}", F_TINY5_8, C["blue_4"], align="center", w=cell_w - 6)
                draw_text(d, tx + 3, cy + 16, t["short"], F_TINY5_8, C["white"], align="center", w=cell_w - 6)
                draw_text(d, tx + 3, cy + 27, f"{fmt_num(t['prog'])}/{fmt_num(t['targ'])}", F_TINY5_8, C["gold_5"], align="center", w=cell_w - 6)
                frac = t["prog"] / max(1, t["targ"])
                draw_progress_bar(d, tx + 6, cy + 38, tx + cell_w - 6, cy + 45, frac, C["green_3"], C["green_5"], C["ink_0"])

            else:  # Armored closed minesweeper cell (3D raised bevel + corner rivets + padlock)
                bevel_box(d, tx, cy, tx + cell_w, cy + cell_h, C["ink_3"], C["ink_4"], C["ink_1"])
                bevel_box(d, tx + 4, cy + 4, tx + cell_w - 4, cy + cell_h - 4, C["ink_2"], C["ink_3"], C["ink_1"])
                for rx, ry2 in [(tx + 6, cy + 6), (tx + cell_w - 7, cy + 6), (tx + 6, cy + cell_h - 7), (tx + cell_w - 7, cy + cell_h - 7)]:
                    d.point((rx, ry2), fill=C["ink_4"])
                base.draw_padlock(d, tx + cell_w // 2 - 3, cy + 14, C["ink_4"])
                draw_text(d, tx, cy + 30, t["tier"], F_TINY5_8, C["ink_4"], align="center", w=cell_w)

    draw_scrollbar(d, 41, H - 8, 45, 118)
    base.verify_apollo(img, "B_sapper_board")
    return img


# ---------------------------------------------------------------------------
# VARIANT C — Parchment Ledger (Mahogany & warm light-parchment contract rows)
# ---------------------------------------------------------------------------

def build_variant_c(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["gold_0"])
    base.dither_vgrad(img, (0, 18, W, H), [C["ink_1"], C["gold_0"], C["ink_1"]])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Top Wood & Brass Ledger Title Bar
    bevel_box(d, 10, 21, W - 15, 39, C["wood_0"], C["wood_2"], C["ink_0"], outer=C["ink_0"])
    draw_text(d, 18, 25, "CONTRACT LEDGER", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    rect(d, 168, 24, 272, 36, fill=C["red_3"], outline=C["gold_5"])
    draw_text(d, 168, 27, "3 BOUNTIES READY", F_TINY5_8, C["white"], align="center", w=104)
    draw_text(d, W - 155, 27, "COMPLETED  14 / 70", F_TINY5_8, C["wood_4"], align="right", w=132)

    # 4 visible mahogany-framed contract bands with light-parchment tiles!
    row_y0 = 44
    row_h = 56
    row_gap = 5
    tile_w = 88
    tile_h = 38
    tile_gap = 7
    start_x = 16

    for r_idx in range(4):
        s = SERIES[r_idx]
        ry = row_y0 + r_idx * (row_h + row_gap)
        if ry + row_h > H:
            break

        # Mahogany shelf panel
        bevel_box(d, 10, ry, W - 15, ry + row_h, C["wood_0"], C["wood_1"], C["ink_0"], outer=C["ink_0"])
        draw_text(d, 18, ry + 3, s["name"], F_TINY5_8, C["gold_5"], shadow=C["ink_0"])
        done_cnt = sum(1 for t in s["tiers"] if t["st"] == 0)
        # Compact overall bar right of title
        draw_progress_bar(d, 104, ry + 5, 168, ry + 10, done_cnt / 5.0, C["gold_4"], C["gold_5"], C["ink_0"])
        draw_text(d, 174, ry + 3, f"{done_cnt} OF 5", F_TINY5_8, C["wood_4"])

        ty = ry + 14
        for c_idx, t in enumerate(s["tiers"]):
            tx = start_x + c_idx * (tile_w + tile_gap)
            st = t["st"]

            if st == 0:  # Taken: aged tan parchment receipt + card art + wax seal!
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["wood_4"], C["wood_5"], C["wood_2"], outer=C["ink_0"])
                draw_mini_icon(img, d, icons, t["card"], tx + 5, ty + 7, 24, 16, C["gold_0"])
                draw_text(d, tx + 33, ty + 6, t["short"], F_TINY5_8, C["gold_0"])
                draw_text(d, tx + 33, ty + 16, t["card_lbl"], F_TINY5_8, C["wood_1"])
                # Wax completion seal bottom-right
                rect(d, tx + tile_w - 13, ty + tile_h - 13, tx + tile_w - 4, ty + tile_h - 4, fill=C["green_2"], outline=C["green_0"])
                draw_check(d, tx + tile_w - 12, ty + tile_h - 11, C["white"])

            elif st == 1:  # Available: bright cream-gold bounty voucher + crimson wax button!
                rect(d, tx - 1, ty - 1, tx + tile_w + 1, ty + tile_h + 1, outline=C["gold_5"])
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["wood_5"], C["white"], C["gold_3"])
                rect(d, tx + 2, ty + 2, tx + tile_w - 2, ty + 3, fill=C["gold_4"])
                draw_text(d, tx + 4, ty + 6, t["short"].upper(), F_TINY5_8, C["gold_0"], align="center", w=tile_w - 8)
                # Crimson CLAIM ribbon
                bevel_box(d, tx + 8, ty + 18, tx + tile_w - 8, ty + 32, C["red_3"], C["red_5"], C["red_1"], outer=C["gold_0"])
                draw_text(d, tx + 8, ty + 22, "CLAIM CARD", F_TINY5_8, C["white"], align="center", w=tile_w - 16)

            elif st == 2:  # InProgress: crisp warm parchment order with high-contrast dark ink + bar
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["wood_5"], C["white"], C["wood_3"], outer=C["ink_0"])
                draw_text(d, tx + 4, ty + 5, t["desc"][:15], F_TINY5_8, C["ink_0"], align="center", w=tile_w - 8)
                draw_text(d, tx + 4, ty + 15, f"{fmt_num(t['prog'])} / {fmt_num(t['targ'])}", F_TINY5_8, C["red_2"], align="center", w=tile_w - 8)
                frac = t["prog"] / max(1, t["targ"])
                draw_progress_bar(d, tx + 6, ty + 26, tx + tile_w - 6, ty + 33, frac, C["gold_3"], C["gold_5"], C["wood_2"])

            else:  # Locked: recessed dark-wood slot (huge contrast vs light active cards!)
                bevel_box(d, tx, ty, tx + tile_w, ty + tile_h, C["gold_0"], C["ink_0"], C["wood_1"])
                base.draw_padlock(d, tx + tile_w // 2 - 3, ty + 9, C["wood_1"])
                draw_text(d, tx, ty + 24, f"TIER {t['tier']}", F_TINY5_8, C["wood_1"], align="center", w=tile_w)

    draw_scrollbar(d, 44, H - 8, 48, 128)
    base.verify_apollo(img, "C_parchment_ledger")
    return img


# ---------------------------------------------------------------------------
# VARIANT D — 2-Column Mastery Cards (Zero locked '?' dead space!)
# ---------------------------------------------------------------------------

def build_variant_d(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 18, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Top Mastery Overview Header
    bevel_box(d, 10, 21, W - 15, 42, C["ink_1"], C["ink_3"], C["ink_0"], outer=C["ink_0"])
    d.line([(10, 42), (W - 15, 42)], fill=C["gold_3"])
    draw_text(d, 18, 26, "MASTERY TRACKS", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    # Overall progress bar
    draw_progress_bar(d, 152, 28, 286, 36, 14 / 70.0, C["gold_3"], C["gold_5"], C["ink_0"])
    draw_text(d, 294, 28, "14 / 70 CARDS", F_TINY5_8, C["gray_2"])
    bevel_box(d, W - 114, 24, W - 20, 39, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
    draw_text(d, W - 114, 28, "3 READY TO CLAIM", F_TINY5_8, C["white"], align="center", w=94)

    # 2-column grid of 6 rich Mastery Cards (238 x 72 each!)
    card_w, card_h = 238, 72
    gap_x, gap_y = 10, 8
    sx0, sy0 = 10, 48

    for idx in range(6):
        s = SERIES[idx]
        col_i = idx % 2
        row_i = idx // 2
        cx = sx0 + col_i * (card_w + gap_x)
        cy = sy0 + row_i * (card_h + gap_y)

        # Find actionable tier: Available first, else InProgress, else last Taken
        avail = next((t for t in s["tiers"] if t["st"] == 1), None)
        active = avail or next((t for t in s["tiers"] if t["st"] == 2), s["tiers"][-1])
        is_ready = avail is not None
        taken_cards = [t for t in s["tiers"] if t["st"] == 0]

        # Card body: glowing gold border if a reward is READY to claim!
        if is_ready:
            rect(d, cx - 1, cy - 1, cx + card_w + 1, cy + card_h + 1, outline=C["gold_5"])
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["gold_0"], C["gold_4"], C["red_1"])
        else:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])

        # Top stripe inside card (Series Glyph + Name + 5-Tier Mastery Pip Track!)
        rect(d, cx + 2, cy + 2, cx + card_w - 2, cy + 20, fill=C["ink_1"])
        d.line([(cx + 2, cy + 20), (cx + card_w - 2, cy + 20)], fill=C["gold_3"] if is_ready else C["ink_3"])
        draw_glyph(d, s["glyph"], cx + 12, cy + 11, s["accent"], s["accent_hi"])
        draw_text(d, cx + 24, cy + 6, s["name"], F_ITHACA_16, C["gold_5"] if is_ready else C["white"], shadow=C["ink_0"])

        # 5 compact tier pips (I..V) top-right
        for pi, t in enumerate(s["tiers"]):
            px = cx + card_w - 78 + pi * 15
            py = cy + 6
            if t["st"] == 0:
                rect(d, px, py, px + 11, py + 10, fill=C["green_2"], outline=C["green_4"])
                draw_text(d, px, py + 2, t["tier"], F_TINY5_8, C["white"], align="center", w=12)
            elif t["st"] == 1:
                rect(d, px, py, px + 11, py + 10, fill=C["gold_4"], outline=C["white"])
                draw_text(d, px, py + 2, t["tier"], F_TINY5_8, C["ink_0"], align="center", w=12)
            elif t["st"] == 2:
                rect(d, px, py, px + 11, py + 10, fill=C["blue_0"], outline=C["blue_4"])
                draw_text(d, px, py + 2, t["tier"], F_TINY5_8, C["blue_5"], align="center", w=12)
            else:
                rect(d, px, py, px + 11, py + 10, fill=C["ink_0"], outline=C["ink_3"])
                draw_text(d, px, py + 2, t["tier"], F_TINY5_8, C["ink_4"], align="center", w=12)

        # Body area (y+24..y+68)
        if is_ready:
            # Prominent left info + right glowing Sealed Relic & CLAIM CTA!
            draw_sealed_mini_card(d, cx + 10, cy + 28, 18, 24)
            draw_text(d, cx + 36, cy + 27, f"TIER {active['tier']} COMPLETE!", F_TINY5_8, C["gold_5"])
            draw_text(d, cx + 36, cy + 38, active["desc"], F_M5X7_16, C["white"])
            draw_text(d, cx + 36, cy + 54, f"{fmt_num(active['prog'])} / {fmt_num(active['targ'])}", F_TINY5_8, C["green_4"])

            # Big tactile CLAIM RELIC button on right
            bx0, by0, bx1, by1 = cx + card_w - 80, cy + 31, cx + card_w - 8, cy + 59
            bevel_box(d, bx0, by0, bx1, by1, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
            draw_text(d, bx0, by0 + 9, "CLAIM", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=bx1 - bx0)
        else:
            # Active InProgress focus (left 145px) + Earned Card Trophies (right 80px)!
            draw_text(d, cx + 10, cy + 26, f"NEXT · TIER {active['tier']}", F_TINY5_8, C["blue_4"])
            draw_text(d, cx + 10, cy + 36, active["desc"], F_M5X7_16, C["gray_2"])
            frac = active["prog"] / max(1, active["targ"])
            draw_progress_bar(d, cx + 10, cy + 52, cx + 144, cy + 60, frac, C["gold_3"], C["gold_5"], C["ink_0"])
            draw_text(d, cx + 10, cy + 61, f"{fmt_num(active['prog'])} / {fmt_num(active['targ'])}", F_TINY5_8, C["wood_4"])

            # Right sub-box: mini thumbnails of cards already unlocked in this series!
            rx0 = cx + 152
            rect(d, rx0, cy + 25, cx + card_w - 6, cy + 66, fill=C["ink_1"], outline=C["ink_3"])
            draw_text(d, rx0, cy + 27, "EARNED", F_TINY5_8, C["ink_5"], align="center", w=cx + card_w - 6 - rx0)
            for ti, tc in enumerate(taken_cards[:3]):
                ix = rx0 + 5 + ti * 24
                draw_mini_icon(img, d, icons, tc["card"], ix, cy + 39, 20, 14, tc["grp"])
                draw_check(d, ix + 13, cy + 55, C["green_4"])

    draw_scrollbar(d, 48, H - 8, 52, 134)
    base.verify_apollo(img, "D_mastery_cards")
    return img


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    icon_names = ["Excavator", "ChainReaction", "Shield", "Adrenaline", "Bloodhound", "Sonar", "Lockdown"]
    icons = {n: base.get_card_icon_64x42(n) for n in icon_names}

    variants = [
        ("A_relic_chain.png", build_variant_a),
        ("B_sapper_board.png", build_variant_b),
        ("C_parchment_ledger.png", build_variant_c),
        ("D_mastery_cards.png", build_variant_d),
    ]
    for fname, fn in variants:
        im = fn(icons)
        out_path = OUT_DIR / fname
        im.save(out_path)
        print(f"Saved {out_path} ({im.size}, Apollo verified)")


if __name__ == "__main__":
    main()
