#!/usr/bin/env python3
"""Round 2 of unlock_progress_tiles: 4 distinct refinements of Variant D (2-col Mastery Cards).
All 512x288 native pixel art, strictly 46-color Apollo palette (verified).

Outputs in docs/media/research/complete/unlock_progress_tiles/round2/:
  A_clean_filters.png    - Filter tabs (ALL/READY/ACTIVE/MASTERED) + clean 5/5 Mastered state
  B_banner_heroes.png    - Bold left color-coded heraldic banner column + % readout + bigger art
  C_interactive_pips.png - Full-width clickable I..V connected tier tabs to inspect any tier inline
  D_altar_tablets.png    - Carved obsidian-gold altar tablets with glow pools & CLAIM NEXT header
"""

import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

REPO = Path("/projects/mines-leader")
R1_REWARD = REPO / "docs/media/research/complete/unlock_reward_ui"
R1_TILES = REPO / "docs/media/research/complete/unlock_progress_tiles"
sys.path.insert(0, str(R1_REWARD))
import importlib.util


def load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


base = load_mod("r1_reward", R1_REWARD / "generate_variants.py")
tiles = load_mod("r1_tiles", R1_TILES / "generate_variants.py")

C = base.C
W, H = base.W, base.H
BAYER4 = base.BAYER4
F_ITHACA_16 = base.F_ITHACA_16
F_M5X7_16 = base.F_M5X7_16
F_TINY5_8 = base.F_TINY5_8
OUT_DIR = R1_TILES / "round2"

# 6 representative Mastery series showing Ready, InProgress, AND fully Mastered (5/5)!
# Status: 0=Taken, 1=Available, 2=InProgress, 3=Locked
R2_SERIES = [
    {
        "name": "CHAMPION",
        "accent": C["gold_4"],
        "accent_hi": C["gold_5"],
        "accent_deep": C["gold_0"],
        "glyph": "crown",
        "tiers": [
            {"tier": "I", "desc": "Win 1 match", "prog": 1, "targ": 1, "st": 0, "card": "Excavator", "grp": C["gold_3"]},
            {"tier": "II", "desc": "Win 10 matches", "prog": 10, "targ": 10, "st": 1, "card": None, "grp": C["gold_4"]},
            {"tier": "III", "desc": "Win 100 matches", "prog": 34, "targ": 100, "st": 2, "card": None, "grp": C["ink_4"]},
            {"tier": "IV", "desc": "Win 1K matches", "prog": 0, "targ": 1000, "st": 3, "card": None, "grp": C["ink_3"]},
            {"tier": "V", "desc": "Win 10K matches", "prog": 0, "targ": 10000, "st": 3, "card": None, "grp": C["ink_3"]},
        ],
    },
    {
        "name": "BOMB SQUAD",
        "accent": C["red_3"],
        "accent_hi": C["red_5"],
        "accent_deep": C["red_1"],
        "glyph": "mine",
        "tiers": [
            {"tier": "I", "desc": "Detonate 5 mines", "prog": 5, "targ": 5, "st": 0, "card": "Adrenaline", "grp": C["green_3"]},
            {"tier": "II", "desc": "Detonate 50 mines", "prog": 50, "targ": 50, "st": 1, "card": None, "grp": C["gold_4"]},
            {"tier": "III", "desc": "Detonate 500 mines", "prog": 112, "targ": 500, "st": 2, "card": None, "grp": C["ink_4"]},
            {"tier": "IV", "desc": "Detonate 5K mines", "prog": 0, "targ": 5000, "st": 3, "card": None, "grp": C["ink_3"]},
            {"tier": "V", "desc": "Detonate 50K mines", "prog": 0, "targ": 50000, "st": 3, "card": None, "grp": C["ink_3"]},
        ],
    },
    {
        "name": "FLAG BEARER",
        "accent": C["blue_3"],
        "accent_hi": C["blue_5"],
        "accent_deep": C["blue_0"],
        "glyph": "flag",
        "tiers": [
            {"tier": "I", "desc": "Set 10 flags", "prog": 10, "targ": 10, "st": 0, "card": "Shield", "grp": C["blue_2"]},
            {"tier": "II", "desc": "Set 100 flags", "prog": 100, "targ": 100, "st": 0, "card": "ChainReaction", "grp": C["red_3"]},
            {"tier": "III", "desc": "Set 1K flags", "prog": 640, "targ": 1000, "st": 2, "card": None, "grp": C["ink_4"]},
            {"tier": "IV", "desc": "Set 10K flags", "prog": 0, "targ": 10000, "st": 3, "card": None, "grp": C["ink_3"]},
            {"tier": "V", "desc": "Set 100K flags", "prog": 0, "targ": 100000, "st": 3, "card": None, "grp": C["ink_3"]},
        ],
    },
    {
        "name": "EXCAVATOR",
        "accent": C["green_3"],
        "accent_hi": C["green_5"],
        "accent_deep": C["green_0"],
        "glyph": "shovel",
        "tiers": [
            {"tier": "I", "desc": "Open 50 cells", "prog": 50, "targ": 50, "st": 0, "card": "Bloodhound", "grp": C["gold_3"]},
            {"tier": "II", "desc": "Open 500 cells", "prog": 500, "targ": 500, "st": 0, "card": "Sonar", "grp": C["gold_3"]},
            {"tier": "III", "desc": "Open 5K cells", "prog": 5000, "targ": 5000, "st": 0, "card": "Lockdown", "grp": C["purp_3"]},
            {"tier": "IV", "desc": "Open 50K cells", "prog": 18400, "targ": 50000, "st": 2, "card": None, "grp": C["ink_4"]},
            {"tier": "V", "desc": "Open 500K cells", "prog": 0, "targ": 500000, "st": 3, "card": None, "grp": C["ink_3"]},
        ],
    },
    {
        "name": "CARD SLINGER",
        "accent": C["purp_4"],
        "accent_hi": C["purp_5"],
        "accent_deep": C["purp_0"],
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
        "name": "PATHFINDER",
        "accent": C["green_4"],
        "accent_hi": C["green_5"],
        "accent_deep": C["green_0"],
        "glyph": "crown",
        "tiers": [
            {"tier": "I", "desc": "Play 10 Scout", "prog": 10, "targ": 10, "st": 0, "card": "Excavator", "grp": C["gold_3"]},
            {"tier": "II", "desc": "Play 50 Scout", "prog": 50, "targ": 50, "st": 0, "card": "Bloodhound", "grp": C["gold_3"]},
            {"tier": "III", "desc": "Play 250 Scout", "prog": 250, "targ": 250, "st": 0, "card": "Sonar", "grp": C["gold_3"]},
            {"tier": "IV", "desc": "Play 1K Scout", "prog": 1000, "targ": 1000, "st": 0, "card": "Shield", "grp": C["blue_2"]},
            {"tier": "V", "desc": "Play 5K Scout", "prog": 5000, "targ": 5000, "st": 0, "card": "ChainReaction", "grp": C["red_3"]},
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
    return tiles.fmt_num(n)


def draw_pips(d, x_right: int, y: int, tiers: list[dict]):
    for pi, t in enumerate(tiers):
        px = x_right - 76 + pi * 15
        if t["st"] == 0:
            rect(d, px, y, px + 11, y + 10, fill=C["green_2"], outline=C["green_4"])
            draw_text(d, px, y + 2, t["tier"], F_TINY5_8, C["white"], align="center", w=12)
        elif t["st"] == 1:
            rect(d, px, y, px + 11, y + 10, fill=C["gold_4"], outline=C["white"])
            draw_text(d, px, y + 2, t["tier"], F_TINY5_8, C["ink_0"], align="center", w=12)
        elif t["st"] == 2:
            rect(d, px, y, px + 11, y + 10, fill=C["blue_0"], outline=C["blue_4"])
            draw_text(d, px, y + 2, t["tier"], F_TINY5_8, C["blue_5"], align="center", w=12)
        else:
            rect(d, px, y, px + 11, y + 10, fill=C["ink_0"], outline=C["ink_3"])
            draw_text(d, px, y + 2, t["tier"], F_TINY5_8, C["ink_4"], align="center", w=12)


# ---------------------------------------------------------------------------
# R2-A: Clean Filters + Ready-first sorting + Mastered 5/5 state
# ---------------------------------------------------------------------------

def build_r2_a(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 18, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Top bar with crisp filter tabs + overall counter
    bevel_box(d, 10, 21, W - 15, 42, C["ink_1"], C["ink_3"], C["ink_0"], outer=C["ink_0"])
    d.line([(10, 42), (W - 15, 42)], fill=C["gold_3"])

    # Filter pills on left
    filters = [
        ("ALL 14", True, C["blue_1"], C["blue_4"], C["white"]),
        ("READY 2", False, C["red_2"], C["gold_4"], C["gold_5"]),
        ("ACTIVE 11", False, C["ink_2"], C["ink_4"], C["gray_1"]),
        ("DONE 1", False, C["green_0"], C["green_3"], C["green_4"]),
    ]
    fx = 16
    for label, active, bg_c, out_c, fg_c in filters:
        fw = len(label) * 6 + 14
        bevel_box(d, fx, 24, fx + fw, 39, bg_c, out_c, C["ink_0"], outer=C["white"] if active else C["ink_0"])
        draw_text(d, fx, 28, label, F_TINY5_8, fg_c, align="center", w=fw)
        fx += fw + 6

    # Right summary progress bar
    draw_progress_bar_x0 = W - 168
    tiles.draw_progress_bar(d, draw_progress_bar_x0, 28, W - 82, 35, 19 / 70.0, C["gold_3"], C["gold_5"], C["ink_0"])
    draw_text(d, W - 78, 28, "19 / 70 CARDS", F_TINY5_8, C["gray_2"])

    # 2-column grid (6 cards: 2 Ready at top, 3 Active, 1 Mastered 5/5!)
    card_w, card_h = 238, 72
    gap_x, gap_y = 10, 8
    sx0, sy0 = 10, 48

    for idx, s in enumerate(R2_SERIES):
        cx = sx0 + (idx % 2) * (card_w + gap_x)
        cy = sy0 + (idx // 2) * (card_h + gap_y)

        avail = next((t for t in s["tiers"] if t["st"] == 1), None)
        active = avail or next((t for t in s["tiers"] if t["st"] == 2), None)
        is_ready = avail is not None
        is_mastered = active is None
        taken_cards = [t for t in s["tiers"] if t["st"] == 0]

        if is_ready:
            rect(d, cx - 1, cy - 1, cx + card_w + 1, cy + card_h + 1, outline=C["gold_5"])
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["gold_0"], C["gold_4"], C["red_1"])
        elif is_mastered:
            rect(d, cx - 1, cy - 1, cx + card_w + 1, cy + card_h + 1, outline=C["green_3"])
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["green_0"], C["green_3"], C["ink_0"])
        else:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])

        # Card header strip
        rect(d, cx + 2, cy + 2, cx + card_w - 2, cy + 20, fill=C["ink_1"])
        d.line([(cx + 2, cy + 20), (cx + card_w - 2, cy + 20)], fill=C["gold_3"] if is_ready else (C["green_3"] if is_mastered else C["ink_3"]))
        tiles.draw_glyph(d, s["glyph"], cx + 12, cy + 11, s["accent"], s["accent_hi"])
        draw_text(d, cx + 24, cy + 6, s["name"], F_ITHACA_16, C["gold_5"] if is_ready else (C["green_5"] if is_mastered else C["white"]), shadow=C["ink_0"])
        draw_pips(d, cx + card_w, cy + 6, s["tiers"])

        if is_ready:
            tiles.draw_sealed_mini_card(d, cx + 10, cy + 28, 18, 24)
            draw_text(d, cx + 36, cy + 27, f"TIER {active['tier']} COMPLETE!", F_TINY5_8, C["gold_5"])
            draw_text(d, cx + 36, cy + 38, active["desc"], F_M5X7_16, C["white"])
            draw_text(d, cx + 36, cy + 54, f"{fmt_num(active['prog'])} / {fmt_num(active['targ'])}", F_TINY5_8, C["green_4"])
            bevel_box(d, cx + card_w - 80, cy + 31, cx + card_w - 8, cy + 59, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
            draw_text(d, cx + card_w - 80, cy + 40, "CLAIM", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=72)
        elif is_mastered:
            # Crowned MASTERED 5/5 trophy showcase showing all 5 earned card icons!
            draw_text(d, cx + 10, cy + 25, "MASTERED · ALL 5 RELICS CLAIMED", F_TINY5_8, C["green_5"])
            for ti, tc in enumerate(taken_cards[:5]):
                ix = cx + 10 + ti * 34
                tiles.draw_mini_icon(img, d, icons, tc["card"], ix, cy + 38, 28, 19, tc["grp"])
                tiles.draw_check(d, ix + 20, cy + 58, C["green_4"])
            # Gold trophy badge on right
            bevel_box(d, cx + card_w - 50, cy + 36, cx + card_w - 8, cy + 60, C["gold_0"], C["gold_5"], C["gold_2"], outer=C["ink_0"])
            draw_text(d, cx + card_w - 50, cy + 44, "5 / 5", F_ITHACA_16, C["gold_5"], align="center", w=42)
        else:
            draw_text(d, cx + 10, cy + 26, f"NEXT · TIER {active['tier']}", F_TINY5_8, C["blue_4"])
            draw_text(d, cx + 10, cy + 36, active["desc"], F_M5X7_16, C["gray_2"])
            frac = active["prog"] / max(1, active["targ"])
            tiles.draw_progress_bar(d, cx + 10, cy + 52, cx + 144, cy + 60, frac, C["gold_3"], C["gold_5"], C["ink_0"])
            draw_text(d, cx + 10, cy + 62, f"{fmt_num(active['prog'])} / {fmt_num(active['targ'])}", F_TINY5_8, C["wood_4"])

            rx0 = cx + 152
            rect(d, rx0, cy + 25, cx + card_w - 6, cy + 66, fill=C["ink_1"], outline=C["ink_3"])
            draw_text(d, rx0, cy + 27, "EARNED", F_TINY5_8, C["ink_5"], align="center", w=cx + card_w - 6 - rx0)
            for ti, tc in enumerate(taken_cards[:3]):
                ix = rx0 + 5 + ti * 24
                tiles.draw_mini_icon(img, d, icons, tc["card"], ix, cy + 39, 20, 14, tc["grp"])
                tiles.draw_check(d, ix + 13, cy + 55, C["green_4"])

    tiles.draw_scrollbar(d, 48, H - 8, 52, 134)
    base.verify_apollo(img, "R2_A_clean_filters")
    return img


# ---------------------------------------------------------------------------
# R2-B: Banner Heroes (Bold left vertical heraldic column + % + bigger art)
# ---------------------------------------------------------------------------

def build_r2_b(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 18, W, H), [C["ink_0"], C["ink_1"], C["ink_2"], C["ink_1"], C["ink_0"]])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Compact sleek header
    bevel_box(d, 10, 21, W - 15, 40, C["ink_1"], C["ink_3"], C["ink_0"], outer=C["ink_0"])
    d.line([(10, 40), (W - 15, 40)], fill=C["gold_4"])
    draw_text(d, 18, 25, "RELIC MASTERY", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    draw_text(d, 132, 27, "19 / 70 UNLOCKED", F_TINY5_8, C["gray_1"])
    bevel_box(d, W - 114, 23, W - 20, 37, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
    draw_text(d, W - 114, 27, "2 REWARDS READY", F_TINY5_8, C["white"], align="center", w=94)

    card_w, card_h = 238, 73
    gap_x, gap_y = 10, 7
    sx0, sy0 = 10, 46

    for idx, s in enumerate(R2_SERIES):
        cx = sx0 + (idx % 2) * (card_w + gap_x)
        cy = sy0 + (idx // 2) * (card_h + gap_y)

        avail = next((t for t in s["tiers"] if t["st"] == 1), None)
        active = avail or next((t for t in s["tiers"] if t["st"] == 2), None)
        is_ready = avail is not None
        is_mastered = active is None
        taken_cards = [t for t in s["tiers"] if t["st"] == 0]

        if is_ready:
            rect(d, cx - 1, cy - 1, cx + card_w + 1, cy + card_h + 1, outline=C["gold_5"])
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["gold_0"], C["gold_4"], C["red_1"])
        elif is_mastered:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["green_0"], C["green_3"], C["ink_0"], outer=C["ink_0"])
        else:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])

        # Bold LEFT vertical heraldic banner column (34px wide!)
        bw = 34
        rect(d, cx + 2, cy + 2, cx + bw, cy + card_h - 2, fill=s["accent_deep"], outline=s["accent"])
        rect(d, cx + 2, cy + 2, cx + 5, cy + card_h - 2, fill=s["accent"])
        tiles.draw_glyph(d, s["glyph"], cx + 19, cy + 19, s["accent"], s["accent_hi"])
        tier_str = "MAX" if is_mastered else active["tier"]
        rect(d, cx + 7, cy + 36, cx + bw - 3, cy + 52, fill=C["ink_0"], outline=s["accent_hi"] if is_ready else s["accent"])
        draw_text(d, cx + 7, cy + 40, tier_str, F_TINY5_8, C["gold_5"] if is_ready else s["accent_hi"], align="center", w=bw - 10)
        # 5 tiny vertical-bottom progress dots inside banner
        for pi, t in enumerate(s["tiers"]):
            dot_c = C["green_4"] if t["st"] == 0 else (C["gold_5"] if t["st"] == 1 else (C["blue_4"] if t["st"] == 2 else C["ink_3"]))
            rect(d, cx + 7 + pi * 5, cy + 59, cx + 10 + pi * 5, cy + 63, fill=dot_c)

        # Right main body (cx+40 .. cx+card_w-6)
        bx = cx + bw + 7
        bw_inner = card_w - bw - 13
        draw_text(d, bx, cy + 6, s["name"], F_ITHACA_16, C["gold_5"] if is_ready else (C["green_5"] if is_mastered else C["white"]), shadow=C["ink_0"])

        if is_ready:
            draw_text(d, bx, cy + 24, active["desc"], F_M5X7_16, C["white"])
            draw_text(d, bx, cy + 40, "100% COMPLETE", F_TINY5_8, C["green_4"])
            # Compact progress bar full gold
            tiles.draw_progress_bar(d, bx, cy + 52, bx + 108, cy + 60, 1.0, C["gold_4"], C["gold_5"], C["ink_0"])
            # Vertical crimson relic stamp on right
            rx0, ry0, rx1, ry1 = cx + card_w - 68, cy + 8, cx + card_w - 6, cy + card_h - 8
            bevel_box(d, rx0, ry0, rx1, ry1, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
            tiles.draw_sealed_mini_card(d, rx0 + 23, ry0 + 8, 15, 20)
            draw_text(d, rx0, ry0 + 38, "CLAIM", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=rx1 - rx0)
        elif is_mastered:
            draw_text(d, cx + card_w - 64, cy + 8, "MASTERED", F_TINY5_8, C["gold_5"], align="right", w=56)
            for ti, tc in enumerate(taken_cards[:5]):
                ix = bx + ti * 38
                tiles.draw_mini_icon(img, d, icons, tc["card"], ix, cy + 28, 32, 22, tc["grp"])
                tiles.draw_check(d, ix + 24, cy + 54, C["green_4"])
        else:
            frac = active["prog"] / max(1, active["targ"])
            pct = int(round(frac * 100))
            draw_text(d, cx + card_w - 50, cy + 8, f"{pct}%", F_ITHACA_16, C["gold_4"], align="right", w=42)
            draw_text(d, bx, cy + 23, active["desc"], F_M5X7_16, C["gray_2"])
            tiles.draw_progress_bar(d, bx, cy + 38, bx + bw_inner, cy + 45, frac, C["gold_3"], C["gold_5"], C["ink_0"])
            # Bottom row: counter on left + earned card thumbnails on right!
            draw_text(d, bx, cy + 53, f"{fmt_num(active['prog'])} / {fmt_num(active['targ'])}", F_TINY5_8, C["wood_4"])
            for ti, tc in enumerate(taken_cards[:3]):
                ix = cx + card_w - 8 - (len(taken_cards[:3]) - ti) * 26
                tiles.draw_mini_icon(img, d, icons, tc["card"], ix, cy + 49, 22, 16, tc["grp"])

    tiles.draw_scrollbar(d, 46, H - 8, 50, 130)
    base.verify_apollo(img, "R2_B_banner_heroes")
    return img


# ---------------------------------------------------------------------------
# R2-C: Interactive Connected Tier Tabs (inspect any tier I..V inline!)
# ---------------------------------------------------------------------------

def build_r2_c(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 18, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Top header
    bevel_box(d, 10, 21, W - 15, 40, C["ink_1"], C["ink_3"], C["ink_0"], outer=C["ink_0"])
    d.line([(10, 40), (W - 15, 40)], fill=C["gold_3"])
    draw_text(d, 18, 25, "RELIC ARCHIVE", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    draw_text(d, 128, 27, "CLICK ANY TIER TAB (I-V) TO INSPECT", F_TINY5_8, C["blue_4"])
    draw_text(d, W - 122, 27, "19 / 70 UNLOCKED", F_TINY5_8, C["gray_2"], align="right", w=100)

    # Demonstrate interactive inspection:
    # 0=CHAMPION (pip II Ready), 1=BOMB SQUAD (pip II Ready),
    # 2=FLAG BEARER (user clicked PAST pip II -> inspecting claimed ChainReaction!),
    # 3=EXCAVATOR (pip IV Active), 4=CARD SLINGER (user clicked LOCKED pip V -> previewing future goal!),
    # 5=PATHFINDER (Mastered 5/5, inspecting pip V!)
    inspected_indices = [1, 1, 1, 3, 4, 4]

    card_w, card_h = 238, 74
    gap_x, gap_y = 10, 7
    sx0, sy0 = 10, 45

    for idx, s in enumerate(R2_SERIES):
        cx = sx0 + (idx % 2) * (card_w + gap_x)
        cy = sy0 + (idx // 2) * (card_h + gap_y)

        sel_i = inspected_indices[idx]
        inspected = s["tiers"][sel_i]
        has_ready = any(t["st"] == 1 for t in s["tiers"])
        is_mastered = all(t["st"] == 0 for t in s["tiers"])

        if inspected["st"] == 1:
            rect(d, cx - 1, cy - 1, cx + card_w + 1, cy + card_h + 1, outline=C["gold_5"])
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["gold_0"], C["gold_4"], C["red_1"])
        elif is_mastered:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["green_0"], C["green_3"], C["ink_0"], outer=C["ink_0"])
        else:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["ink_2"], C["ink_4"], C["ink_0"], outer=C["ink_0"])

        # Top line: Series glyph + name + summary count
        tiles.draw_glyph(d, s["glyph"], cx + 11, cy + 9, s["accent"], s["accent_hi"])
        draw_text(d, cx + 22, cy + 4, s["name"], F_ITHACA_16, C["gold_5"] if has_ready else (C["green_5"] if is_mastered else C["white"]), shadow=C["ink_0"])
        done_cnt = sum(1 for t in s["tiers"] if t["st"] == 0)
        draw_text(d, cx + card_w - 58, cy + 7, "MASTERED" if is_mastered else f"{done_cnt}/5 DONE", F_TINY5_8, C["green_4"] if is_mastered else C["ink_5"], align="right", w=50)

        # FULL-WIDTH INTERACTIVE CONNECTED TIER BAR (y+19..y+31)!
        tab_y = cy + 19
        tab_w = 38
        tab_gap = 8
        tx0 = cx + 8
        # Horizontal connecting wire behind tabs
        d.line([(tx0 + 4, tab_y + 5), (tx0 + 4 * (tab_w + tab_gap) + 10, tab_y + 5)], fill=C["ink_4"])
        for ti, t in enumerate(s["tiers"]):
            tx = tx0 + ti * (tab_w + tab_gap)
            is_sel = ti == sel_i
            if t["st"] == 0:
                bg, fg, out = C["green_1"], C["green_5"], C["white"] if is_sel else C["green_3"]
                lbl = f"{t['tier']} OK"
            elif t["st"] == 1:
                bg, fg, out = C["gold_4"], C["ink_0"], C["white"] if is_sel else C["gold_5"]
                lbl = f"{t['tier']} !"
            elif t["st"] == 2:
                bg, fg, out = C["blue_1"], C["blue_5"], C["white"] if is_sel else C["blue_3"]
                lbl = f"{t['tier']} ·"
            else:
                bg, fg, out = C["ink_0"], C["ink_5"], C["gray_1"] if is_sel else C["ink_3"]
                lbl = f"{t['tier']}"
            rect(d, tx, tab_y, tx + tab_w, tab_y + 11, fill=bg, outline=out)
            draw_text(d, tx, tab_y + 2, lbl, F_TINY5_8, fg, align="center", w=tab_w)
            if is_sel:
                # Downward pointer notch connecting active tab into detail pane below!
                mx = tx + tab_w // 2
                d.polygon([(mx - 3, tab_y + 12), (mx + 3, tab_y + 12), (mx, tab_y + 15)], fill=out)

        # Detail Inspector Pane for the selected tier (y+35..y+69)
        py0 = cy + 35
        rect(d, cx + 6, py0, cx + card_w - 6, cy + card_h - 5, fill=C["ink_1"], outline=C["gold_3"] if inspected["st"] == 1 else C["ink_3"])

        if inspected["st"] == 1:
            tiles.draw_sealed_mini_card(d, cx + 12, py0 + 6, 15, 20)
            draw_text(d, cx + 34, py0 + 5, inspected["desc"], F_M5X7_16, C["white"])
            draw_text(d, cx + 34, py0 + 19, "TIER COMPLETE · READY", F_TINY5_8, C["gold_5"])
            bevel_box(d, cx + card_w - 76, py0 + 6, cx + card_w - 11, py0 + 27, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
            draw_text(d, cx + card_w - 76, py0 + 12, "CLAIM", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=65)
        elif inspected["st"] == 0:
            # Inspecting a CLAIMED past tier -> shows the actual won card!
            tiles.draw_mini_icon(img, d, icons, inspected["card"], cx + 11, py0 + 6, 32, 21, inspected["grp"])
            draw_text(d, cx + 49, py0 + 5, f"CLAIMED: {inspected['card'].upper()}", F_TINY5_8, C["gold_5"])
            draw_text(d, cx + 49, py0 + 17, f"{inspected['desc']}  (DONE)", F_TINY5_8, C["green_4"])
        elif inspected["st"] == 2:
            draw_text(d, cx + 12, py0 + 4, inspected["desc"], F_M5X7_16, C["gray_2"])
            draw_text(d, cx + card_w - 78, py0 + 6, f"{fmt_num(inspected['prog'])} / {fmt_num(inspected['targ'])}", F_TINY5_8, C["gold_5"], align="right", w=66)
            frac = inspected["prog"] / max(1, inspected["targ"])
            tiles.draw_progress_bar(d, cx + 12, py0 + 20, cx + card_w - 12, py0 + 27, frac, C["gold_3"], C["gold_5"], C["ink_0"])
        else:
            # Inspecting a LOCKED future tier -> shows milestone preview cleanly!
            base.draw_padlock(d, cx + 14, py0 + 11, C["ink_5"])
            draw_text(d, cx + 28, py0 + 5, f"LOCKED · TIER {inspected['tier']}: {inspected['desc']}", F_TINY5_8, C["gray_0"])
            draw_text(d, cx + 28, py0 + 18, "COMPLETE PREVIOUS TIERS TO UNLOCK", F_TINY5_8, C["ink_5"])

    tiles.draw_scrollbar(d, 45, H - 8, 49, 130)
    base.verify_apollo(img, "R2_C_interactive_pips")
    return img


# ---------------------------------------------------------------------------
# R2-D: Altar Tablets (Carved obsidian-gold tablets + glow pools + CLAIM NEXT)
# ---------------------------------------------------------------------------

def build_r2_d(icons: dict[str, Image.Image]) -> Image.Image:
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 18, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    d = mk_draw(img)
    base.draw_top_nav(d, dimmed=False)

    # Matching Gilded Altar Trophy Header with Mine-Star Medallion + CLAIM NEXT button!
    bevel_box(d, 10, 21, W - 15, 45, C["ink_1"], C["gold_3"], C["ink_0"], outer=C["ink_0"])
    # Mini Mine-Star Medallion on left
    mcx, mcy = 24, 33
    for dy in range(-9, 10):
        for dx in range(-9, 10):
            r2 = dx * dx + dy * dy
            if r2 <= 81:
                col = C["gold_5"] if (r2 >= 56 and dy < 0) else (C["gold_3"] if r2 >= 56 else C["ink_0"])
                d.point((mcx + dx, mcy + dy), fill=col)
    base.draw_mine_emblem(d, mcx, mcy, C["gold_3"], C["gold_5"], C["white"])

    draw_text(d, 38, 24, "ALTAR OF UNLOCKS", F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
    draw_text(d, 38, 37, "19 / 70 RELICS CLAIMED", F_TINY5_8, C["gray_1"])

    # Quick-action CLAIM NEXT button in header (jumps straight into Gilded Altar!)
    bevel_box(d, W - 128, 25, W - 21, 41, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
    draw_text(d, W - 128, 29, "CLAIM NEXT (2)", F_TINY5_8, C["white"], shadow=C["ink_0"], align="center", w=107)

    # 2-column Carved Stone & Gold Altar Tablets
    card_w, card_h = 238, 72
    gap_x, gap_y = 10, 8
    sx0, sy0 = 10, 51

    for idx, s in enumerate(R2_SERIES):
        cx = sx0 + (idx % 2) * (card_w + gap_x)
        cy = sy0 + (idx // 2) * (card_h + gap_y)

        avail = next((t for t in s["tiers"] if t["st"] == 1), None)
        active = avail or next((t for t in s["tiers"] if t["st"] == 2), None)
        is_ready = avail is not None
        is_mastered = active is None
        taken_cards = [t for t in s["tiers"] if t["st"] == 0]

        # Recessed stone tablet with subtle Bayer glow pool inside!
        if is_ready:
            rect(d, cx - 1, cy - 1, cx + card_w + 1, cy + card_h + 1, outline=C["gold_5"])
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["ink_1"], C["gold_4"], C["ink_0"])
            base.dither_radial(img, (cx + 2, cy + 2, cx + card_w - 2, cy + card_h - 2), cx + card_w - 44, cy + 40, 120, 48, [C["red_2"], C["red_1"], C["gold_0"], C["ink_1"]])
            d = mk_draw(img)
        elif is_mastered:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["ink_1"], C["gold_3"], C["ink_0"], outer=C["ink_0"])
            base.dither_radial(img, (cx + 2, cy + 2, cx + card_w - 2, cy + card_h - 2), cx + 118, cy + 36, 130, 50, [C["green_1"], C["green_0"], C["ink_1"]])
            d = mk_draw(img)
        else:
            bevel_box(d, cx, cy, cx + card_w, cy + card_h, C["ink_1"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
            base.dither_radial(img, (cx + 2, cy + 2, cx + card_w - 2, cy + card_h - 2), cx + 32, cy + 20, 88, 42, [s["accent_deep"], C["ink_1"]])
            d = mk_draw(img)

        # Gold corner filigree brackets on EVERY tablet (direct Gilded Altar visual motif!)
        fc = C["gold_5"] if is_ready else (C["gold_4"] if is_mastered else C["gold_2"])
        for fx, fy, dx, dy in [(cx + 2, cy + 2, 1, 1), (cx + card_w - 2, cy + 2, -1, 1), (cx + 2, cy + card_h - 2, 1, -1), (cx + card_w - 2, cy + card_h - 2, -1, -1)]:
            d.line([(fx, fy), (fx + dx * 6, fy)], fill=fc)
            d.line([(fx, fy), (fx, fy + dy * 5)], fill=fc)

        # Header line with glyph + title + 5 diamond rune pips
        tiles.draw_glyph(d, s["glyph"], cx + 14, cy + 12, s["accent"], s["accent_hi"])
        draw_text(d, cx + 26, cy + 7, s["name"], F_ITHACA_16, C["gold_5"] if is_ready else (C["green_5"] if is_mastered else C["white"]), shadow=C["ink_0"])

        # 5 diamond/gem rune stones top-right
        for pi, t in enumerate(s["tiers"]):
            rx = cx + card_w - 72 + pi * 13
            ry = cy + 12
            gcol = C["green_4"] if t["st"] == 0 else (C["gold_5"] if t["st"] == 1 else (C["blue_4"] if t["st"] == 2 else C["ink_3"]))
            gout = C["white"] if t["st"] == 1 else C["ink_0"]
            d.polygon([(rx, ry - 4), (rx + 4, ry), (rx, ry + 4), (rx - 4, ry)], fill=gcol, outline=gout)
            if t["st"] == 1:
                d.point((rx, ry), fill=C["white"])

        # Subtle horizontal divider rule
        d.line([(cx + 10, cy + 22), (cx + card_w - 10, cy + 22)], fill=C["gold_3"] if is_ready else C["ink_3"])

        if is_ready:
            tiles.draw_sealed_mini_card(d, cx + 12, cy + 29, 18, 24)
            draw_text(d, cx + 38, cy + 28, f"TIER {active['tier']} UNLOCKED", F_TINY5_8, C["gold_5"])
            draw_text(d, cx + 38, cy + 39, active["desc"], F_M5X7_16, C["white"], shadow=C["ink_0"])
            draw_text(d, cx + 38, cy + 54, "ENTER ALTAR TO UNVEIL", F_TINY5_8, C["wood_4"])
            bevel_box(d, cx + card_w - 76, cy + 31, cx + card_w - 10, cy + 59, C["red_3"], C["gold_5"], C["red_1"], outer=C["ink_0"])
            draw_text(d, cx + card_w - 76, cy + 40, "UNVEIL", F_ITHACA_16, C["white"], shadow=C["ink_0"], align="center", w=66)
        elif is_mastered:
            draw_text(d, cx + 12, cy + 27, "SANCTUARY MASTERED · 5 / 5", F_TINY5_8, C["gold_5"])
            for ti, tc in enumerate(taken_cards[:5]):
                ix = cx + 12 + ti * 43
                tiles.draw_mini_icon(img, d, icons, tc["card"], ix, cy + 39, 34, 22, tc["grp"])
                tiles.draw_check(d, ix + 26, cy + 55, C["green_4"])
        else:
            draw_text(d, cx + 12, cy + 27, f"TIER {active['tier']} · {active['desc']}", F_M5X7_16, C["gray_2"])
            frac = active["prog"] / max(1, active["targ"])
            tiles.draw_progress_bar(d, cx + 12, cy + 44, cx + 144, cy + 52, frac, C["gold_3"], C["gold_5"], C["ink_0"])
            draw_text(d, cx + 12, cy + 56, f"{fmt_num(active['prog'])} / {fmt_num(active['targ'])}", F_TINY5_8, C["gold_4"])

            # Earned card mini-shelf right side
            for ti, tc in enumerate(taken_cards[:3]):
                ix = cx + 154 + ti * 25
                tiles.draw_mini_icon(img, d, icons, tc["card"], ix, cy + 39, 21, 15, tc["grp"])
                tiles.draw_check(d, ix + 14, cy + 56, C["green_4"])

    tiles.draw_scrollbar(d, 51, H - 8, 55, 134)
    base.verify_apollo(img, "R2_D_altar_tablets")
    return img


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    icon_names = ["Excavator", "ChainReaction", "Shield", "Adrenaline", "Bloodhound", "Sonar", "Lockdown"]
    icons = {n: base.get_card_icon_64x42(n) for n in icon_names}

    variants = [
        ("A_clean_filters.png", build_r2_a),
        ("B_banner_heroes.png", build_r2_b),
        ("C_interactive_pips.png", build_r2_c),
        ("D_altar_tablets.png", build_r2_d),
    ]
    for fname, fn in variants:
        im = fn(icons)
        out_path = OUT_DIR / fname
        im.save(out_path)
        print(f"Saved {out_path} ({im.size}, Apollo verified)")


if __name__ == "__main__":
    main()
