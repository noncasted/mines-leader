#!/usr/bin/env python3
"""4 visual hierarchy variants for unlock progress tiles (Altar Tablets style).
Goal: keep the obsidian + gold filigree look, but make WHAT TO DO the first thing the eye sees.
Native pixel art 512x176 (2x2 grid of 238x72 tiles, 1:1 with in-game 512x288 layout),
strictly 46-color Apollo palette (verified).
"""

import importlib.util
import sys
from pathlib import Path
from PIL import Image

REPO = Path("/projects/mines-leader")
R1_REWARD = REPO / "docs/media/research/complete/unlock_reward_ui"
R1_TILES = REPO / "docs/media/research/complete/unlock_progress_tiles"
OUT_DIR = REPO / "docs/media/research/unlock_progress_tiles_v2"
sys.path.insert(0, str(R1_REWARD))


def load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


base = load_mod("r1_reward", R1_REWARD / "generate_variants.py")
tiles = load_mod("r1_tiles", R1_TILES / "generate_variants.py")

C = base.C
W = 512
H = 176
F_ITHACA_16 = base.F_ITHACA_16
F_M5X7_16 = base.F_M5X7_16
F_TINY5_8 = base.F_TINY5_8

CARD_W, CARD_H = 238, 72
GAP_X, GAP_Y = 12, 10
SX0, SY0 = 12, 11

# Exact 4 tiles from the user's screenshot
TILES_DATA = [
    {
        "name": "FLAG BEARER",
        "tier": "II",
        "verb": "SET",
        "num": "100",
        "noun": "FLAGS",
        "desc": "SET 100 FLAGS",
        "desc_mixed": "Set 100 flags",
        "prog": 99,
        "targ": 100,
        "accent": C["blue_3"],
        "accent_hi": C["blue_5"],
        "accent_deep": C["blue_0"],
        "glyph": "flag",
        "pips": [0, 2, 3, 3, 3],  # 0=Taken, 2=Active, 3=Locked
        "earned": [("Lockdown", C["purp_4"])],
    },
    {
        "name": "EXCAVATOR",
        "tier": "I",
        "verb": "OPEN",
        "num": "50",
        "noun": "CELLS",
        "desc": "OPEN 50 CELLS",
        "desc_mixed": "Open 50 cells",
        "prog": 15,
        "targ": 50,
        "accent": C["green_3"],
        "accent_hi": C["green_5"],
        "accent_deep": C["green_0"],
        "glyph": "shovel",
        "pips": [2, 3, 3, 3, 3],
        "earned": [],
    },
    {
        "name": "BOMB SQUAD",
        "tier": "I",
        "verb": "DETONATE",
        "num": "5",
        "noun": "MINES",
        "desc": "DETONATE 5 MINES",
        "desc_mixed": "Detonate 5 mines",
        "prog": 1,
        "targ": 5,
        "accent": C["red_3"],
        "accent_hi": C["red_5"],
        "accent_deep": C["red_1"],
        "glyph": "mine",
        "pips": [2, 3, 3, 3, 3],
        "earned": [],
    },
    {
        "name": "CARD SLINGER",
        "tier": "II",
        "verb": "PLAY",
        "num": "250",
        "noun": "CARDS",
        "desc": "PLAY 250 CARDS",
        "desc_mixed": "Play 250 cards",
        "prog": 32,
        "targ": 250,
        "accent": C["purp_4"],
        "accent_hi": C["purp_5"],
        "accent_deep": C["purp_0"],
        "glyph": "card",
        "pips": [0, 2, 3, 3, 3],
        "earned": [("Shield", C["green_4"])],
    },
]


def rect(d, x0, y0, x1, y1, fill=None, outline=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def bevel_box(d, x0, y0, x1, y1, fill, hi, lo, outer=None):
    base.bevel_box(d, x0, y0, x1, y1, fill, hi, lo, outer=outer)


def draw_text(d, x, y, txt, font, fill, shadow=None, align="left", w=0):
    base.draw_text(d, x, y, txt, font, fill, shadow=shadow, align=align, w=w)


def text_w(d, txt, font) -> int:
    return base.text_size(d, txt, font)[0]


def make_canvas() -> Image.Image:
    """Dark menu background matching the game screenshot."""
    img = Image.new("RGB", (W, H), C["ink_0"])
    base.dither_vgrad(img, (0, 0, W, H), [C["ink_0"], C["ink_1"], C["purp_0"], C["ink_1"], C["ink_0"]])
    d = base.mk_draw(img)
    # Subtle diagonal lattice pattern like the in-game menu backdrop
    for y in range(0, H, 12):
        for x in range(0, W, 12):
            d.point((x, y), fill=C["ink_2"])
    return img


def draw_tablet_shell(img, cx, cy, glow_color, glow_cx, glow_cy, glow_rx=88, glow_ry=42):
    d = base.mk_draw(img)
    bevel_box(d, cx, cy, cx + CARD_W, cy + CARD_H, C["ink_1"], C["ink_4"], C["ink_0"], outer=C["ink_0"])
    base.dither_radial(
        img,
        (cx + 2, cy + 2, cx + CARD_W - 2, cy + CARD_H - 2),
        glow_cx,
        glow_cy,
        glow_rx,
        glow_ry,
        [glow_color, C["ink_1"]],
    )
    d = base.mk_draw(img)
    # Signature gold corner filigree brackets
    fc = C["gold_2"]
    for fx, fy, dx, dy in [
        (cx + 2, cy + 2, 1, 1),
        (cx + CARD_W - 2, cy + 2, -1, 1),
        (cx + 2, cy + CARD_H - 2, 1, -1),
        (cx + CARD_W - 2, cy + CARD_H - 2, -1, -1),
    ]:
        d.line([(fx, fy), (fx + dx * 6, fy)], fill=fc)
        d.line([(fx, fy), (fx, fy + dy * 5)], fill=fc)
    return d


def draw_diamond_pips(d, x_first, y_center, pips, step=12, radius=3):
    for pi, st in enumerate(pips):
        rx = x_first + pi * step
        ry = y_center
        gcol = C["green_4"] if st == 0 else (C["blue_4"] if st == 2 else C["ink_3"])
        d.polygon(
            [(rx, ry - radius), (rx + radius, ry), (rx, ry + radius), (rx - radius, ry)],
            fill=gcol,
            outline=C["ink_0"],
        )


def draw_earned_icons(img, d, icons, earned, x_right, y_top, w=22, h=15):
    for i, (card_name, grp_col) in enumerate(earned[:2]):
        ix = x_right - w - i * (w + 4)
        tiles.draw_mini_icon(img, d, icons, card_name, ix, y_top, w, h, grp_col)
        tiles.draw_check(d, ix + w // 2 - 2, y_top + h + 2, C["green_4"])


# ---------------------------------------------------------------------------
# Variant A: Goal-First Hierarchy Swap
# Series name + tier becomes a subtle top kicker; the ACTION is the big hero title.
# ---------------------------------------------------------------------------

def build_variant_a(icons: dict[str, Image.Image]) -> Image.Image:
    img = make_canvas()
    for idx, s in enumerate(TILES_DATA):
        cx = SX0 + (idx % 2) * (CARD_W + GAP_X)
        cy = SY0 + (idx // 2) * (CARD_H + GAP_Y)
        d = draw_tablet_shell(img, cx, cy, s["accent_deep"], cx + 36, cy + 26)

        # Quiet top meta row: small glyph + muted series & tier + diamond pips
        tiles.draw_glyph(d, s["glyph"], cx + 13, cy + 12, s["accent"], s["accent_hi"])
        draw_text(d, cx + 24, cy + 9, f"{s['name']} · TIER {s['tier']}", F_TINY5_8, C["gray_0"], shadow=C["ink_0"])
        draw_diamond_pips(d, cx + CARD_W - 60, cy + 12, s["pips"], step=12, radius=3)

        # Subtle divider
        d.line([(cx + 10, cy + 21), (cx + CARD_W - 10, cy + 21)], fill=C["ink_3"])

        # HERO OBJECTIVE: large bright Ithaca-16 white with crisp drop shadow
        draw_text(d, cx + 12, cy + 26, s["desc"], F_ITHACA_16, C["white"], shadow=C["ink_0"])

        # Progress bar + counter directly below
        has_earned = len(s["earned"]) > 0
        bar_x1 = cx + (176 if has_earned else 224)
        frac = s["prog"] / max(1, s["targ"])
        tiles.draw_progress_bar(d, cx + 12, cy + 45, bar_x1, cy + 53, frac, C["gold_3"], C["gold_5"], C["ink_0"])
        draw_text(d, cx + 12, cy + 57, f"{s['prog']} / {s['targ']}", F_TINY5_8, C["gold_5"], shadow=C["ink_0"])

        # Earned card on bottom-right
        if has_earned:
            draw_earned_icons(img, d, icons, s["earned"], cx + CARD_W - 12, cy + 39, w=24, h=16)

    base.verify_apollo(img, "A_goal_hero_swap")
    return img


# ---------------------------------------------------------------------------
# Variant B: Inset Objective Plate
# A dedicated recessed high-contrast quest plate with accent bar + integrated progress bar.
# ---------------------------------------------------------------------------

def build_variant_b(icons: dict[str, Image.Image]) -> Image.Image:
    img = make_canvas()
    for idx, s in enumerate(TILES_DATA):
        cx = SX0 + (idx % 2) * (CARD_W + GAP_X)
        cy = SY0 + (idx // 2) * (CARD_H + GAP_Y)
        d = draw_tablet_shell(img, cx, cy, s["accent_deep"], cx + 28, cy + 18)

        # Compact quiet header: glyph + series name (dimmed) + tier + pips
        tiles.draw_glyph(d, s["glyph"], cx + 13, cy + 11, s["accent"], s["accent_hi"])
        draw_text(d, cx + 24, cy + 8, s["name"], F_TINY5_8, C["gray_0"], shadow=C["ink_0"])
        draw_text(
            d,
            cx + 24 + text_w(d, s["name"], F_TINY5_8) + 4,
            cy + 8,
            f"· TIER {s['tier']}",
            F_TINY5_8,
            s["accent_hi"],
        )
        draw_diamond_pips(d, cx + CARD_W - 60, cy + 11, s["pips"], step=12, radius=3)

        # Recessed high-contrast OBJECTIVE PLATE
        has_earned = len(s["earned"]) > 0
        px0, py0 = cx + 10, cy + 21
        px1, py1 = cx + (196 if has_earned else CARD_W - 10), cy + 63
        rect(d, px0, py0, px1, py1, fill=C["ink_0"], outline=C["ink_4"])
        # Inner top highlight & bright left accent stripe in series color
        d.line([(px0 + 1, py0 + 1), (px1 - 1, py0 + 1)], fill=C["ink_2"])
        rect(d, px0 + 1, py0 + 1, px0 + 3, py1 - 1, fill=s["accent_hi"])

        # Hero objective inside the plate + right-aligned progress counter
        draw_text(d, px0 + 9, py0 + 7, s["desc"], F_ITHACA_16, C["white"], shadow=C["ink_0"])
        cnt_txt = f"{s['prog']} / {s['targ']}"
        cnt_w = text_w(d, cnt_txt, F_TINY5_8)
        draw_text(d, px1 - 8 - cnt_w, py0 + 12, cnt_txt, F_TINY5_8, C["gold_5"])

        # Integrated progress bar along the bottom of the plate
        frac = s["prog"] / max(1, s["targ"])
        tiles.draw_progress_bar(d, px0 + 9, py0 + 27, px1 - 8, py0 + 35, frac, C["gold_3"], C["gold_5"], C["ink_1"])

        # Earned card neatly to the right of the plate
        if has_earned:
            draw_earned_icons(img, d, icons, s["earned"], cx + CARD_W - 10, cy + 28, w=24, h=17)

    base.verify_apollo(img, "B_inset_objective_plate")
    return img


# ---------------------------------------------------------------------------
# Variant C: Gold Target Number + Inline KPI Counter
# Dual-tone objective ("SET [100] FLAGS" with gold target) + bold right-aligned counter.
# ---------------------------------------------------------------------------

def build_variant_c(icons: dict[str, Image.Image]) -> Image.Image:
    img = make_canvas()
    for idx, s in enumerate(TILES_DATA):
        cx = SX0 + (idx % 2) * (CARD_W + GAP_X)
        cy = SY0 + (idx // 2) * (CARD_H + GAP_Y)
        d = draw_tablet_shell(img, cx, cy, s["accent_deep"], cx + 44, cy + 32, glow_rx=100, glow_ry=40)

        # Ultra-clean top strip: glyph + series + pips (no heavy header rule)
        tiles.draw_glyph(d, s["glyph"], cx + 13, cy + 11, s["accent"], s["accent_hi"])
        draw_text(d, cx + 24, cy + 8, s["name"], F_TINY5_8, C["ink_5"], shadow=C["ink_0"])
        draw_diamond_pips(d, cx + CARD_W - 60, cy + 11, s["pips"], step=12, radius=3)

        # Dual-tone HERO OBJECTIVE: white verb + GOLD target number + white noun
        ox, oy = cx + 12, cy + 23
        part1 = s["verb"] + " "
        part2 = s["num"]
        part3 = " " + s["noun"]
        draw_text(d, ox, oy, part1, F_ITHACA_16, C["white"], shadow=C["ink_0"])
        ox += text_w(d, part1, F_ITHACA_16)
        draw_text(d, ox, oy, part2, F_ITHACA_16, C["gold_5"], shadow=C["ink_0"])
        ox += text_w(d, part2, F_ITHACA_16)
        draw_text(d, ox, oy, part3, F_ITHACA_16, C["white"], shadow=C["ink_0"])

        # Right-side KPI progress readout on the same visual level
        has_earned = len(s["earned"]) > 0
        bar_x1 = cx + (178 if has_earned else 224)

        # Progress bar + bold inline counter right below
        frac = s["prog"] / max(1, s["targ"])
        tiles.draw_progress_bar(d, cx + 12, cy + 43, bar_x1, cy + 51, frac, C["gold_3"], C["gold_5"], C["ink_0"])

        # Left: muted tier badge; Right under bar: crisp gold/gray KPI counter
        draw_text(d, cx + 12, cy + 56, f"TIER {s['tier']}", F_TINY5_8, C["blue_4"])
        cnt_left = f"{s['prog']}"
        cnt_right = f" / {s['targ']}"
        w_tot = text_w(d, cnt_left + cnt_right, F_TINY5_8)
        cx_cnt = bar_x1 - w_tot
        draw_text(d, cx_cnt, cy + 56, cnt_left, F_TINY5_8, C["gold_5"])
        draw_text(d, cx_cnt + text_w(d, cnt_left, F_TINY5_8), cy + 56, cnt_right, F_TINY5_8, C["gray_0"])

        if has_earned:
            draw_earned_icons(img, d, icons, s["earned"], cx + CARD_W - 11, cy + 36, w=24, h=16)

    base.verify_apollo(img, "C_gold_number_kpi")
    return img


# ---------------------------------------------------------------------------
# Variant D: Side Emblem Column + Action-First Body
# Moves series identity into a carved left emblem column so the top-left of the body IS the task.
# ---------------------------------------------------------------------------

def build_variant_d(icons: dict[str, Image.Image]) -> Image.Image:
    img = make_canvas()
    for idx, s in enumerate(TILES_DATA):
        cx = SX0 + (idx % 2) * (CARD_W + GAP_X)
        cy = SY0 + (idx // 2) * (CARD_H + GAP_Y)
        d = draw_tablet_shell(img, cx, cy, s["accent_deep"], cx + 24, cy + 36, glow_rx=52, glow_ry=46)

        # Left carved emblem niche (40px wide)
        nx0, ny0, nx1, ny1 = cx + 8, cy + 8, cx + 44, cy + CARD_H - 8
        rect(d, nx0, ny0, nx1, ny1, fill=C["ink_0"], outline=C["ink_3"])
        # Subtle colored top bar inside niche
        d.line([(nx0 + 1, ny0 + 1), (nx1 - 1, ny0 + 1)], fill=s["accent"])
        # Glyph centered in upper niche
        tiles.draw_glyph(d, s["glyph"], (nx0 + nx1) // 2, ny0 + 18, s["accent"], s["accent_hi"])
        # Tier label at bottom of niche
        draw_text(d, nx0, ny1 - 13, f"TIER {s['tier']}", F_TINY5_8, s["accent_hi"], align="center", w=nx1 - nx0 + 1)

        # Main right body starts IMMEDIATELY with the big bright objective!
        bx = cx + 52
        has_earned = len(s["earned"]) > 0
        right_edge = cx + (196 if has_earned else CARD_W - 10)

        draw_text(d, bx, cy + 10, s["desc"], F_ITHACA_16, C["white"], shadow=C["ink_0"])

        # Progress bar right beneath the objective
        frac = s["prog"] / max(1, s["targ"])
        tiles.draw_progress_bar(d, bx, cy + 31, right_edge, cy + 39, frac, C["gold_3"], C["gold_5"], C["ink_0"])
        draw_text(d, bx, cy + 43, f"{s['prog']} / {s['targ']}", F_TINY5_8, C["gold_5"], shadow=C["ink_0"])

        # Quiet bottom footer: series name + 5 diamond pips
        d.line([(bx, cy + 54), (right_edge, cy + 54)], fill=C["ink_2"])
        draw_text(d, bx, cy + 57, s["name"], F_TINY5_8, C["ink_5"])
        draw_diamond_pips(d, right_edge - 52, cy + 60, s["pips"], step=11, radius=3)

        # Earned card on far right
        if has_earned:
            draw_earned_icons(img, d, icons, s["earned"], cx + CARD_W - 10, cy + 25, w=24, h=17)

    base.verify_apollo(img, "D_side_emblem_action_first")
    return img


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    icons = {n: base.get_card_icon_64x42(n) for n in ["Lockdown", "Shield"]}

    variants = [
        ("A_goal_hero_swap.png", build_variant_a),
        ("B_inset_objective_plate.png", build_variant_b),
        ("C_gold_number_kpi.png", build_variant_c),
        ("D_side_emblem_action_first.png", build_variant_d),
    ]
    for fname, fn in variants:
        im = fn(icons)
        out_path = OUT_DIR / fname
        im.save(out_path)
        print(f"Saved {out_path} ({im.size}, Apollo verified)")


if __name__ == "__main__":
    main()
