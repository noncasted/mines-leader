# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render four distinct Excavator cross-clearance visual studies on the real 12-PPU board."""
from math import sin, cos, pi
import os
import random
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)

COMMON = Path('../chain_reaction/parts')
TREB = Path('../trebuchet/parts')
DOZER = Path('../erosion_dozer/parts')
DOZER2 = Path('../erosion_dozer/round2/parts')
SCOUT = Path('../minefield_scout/parts')

P = [ImageColor.getrgb(c) for c in (COMMON / 'apollo.txt').read_text().split()]
A = lambda i, alpha=255: P[i] + (alpha,)
INK = P[36]

TILES = Image.open(COMMON / 'tiles.png').convert('RGBA')
CLOSED, OPENED, FLAG_STATIC = [TILES.crop(b) for b in [(67, 19, 79, 31), (51, 19, 63, 31), (2, 19, 14, 31)]]

def load_strip(path):
    src = Image.open(path).convert('RGBA')
    s = src.height
    return [src.crop((x, 0, x + s, s)) for x in range(0, src.width, s)]

PRIMARY = []
for fr in load_strip(DOZER2 / 'Highlight_Select.png'):
    im = fr.copy()
    im.putdata([(252, 255, 55, c[3]) for c in im.get_flattened_data()])
    PRIMARY.append(im)

HIGHLIGHT = load_strip(DOZER / 'Highlight_Show.png')
RUPTURE = load_strip(DOZER / 'Open.png')
FLAG_SHOW = load_strip(SCOUT / 'Flag_Show.png')


def load_vfx_frames(path, fw, fh, count, ramp, scale=2):
    src = Image.open(path).convert('RGB')
    cols = max(1, (src.width - 6) // (scale * fw + 6))
    raw = []
    for i in range(count):
        x = 6 + (i % cols) * (scale * fw + 6)
        y = 20 + (i // cols) * (scale * fh + 20)
        raw.append(src.crop((x, y, x + scale * fw, y + scale * fh)).resize((fw, fh), Image.NEAREST))
    bg = {(30, 30, 40), (40, 40, 54), (14, 14, 18), (22, 22, 30), (35, 35, 47)}
    colors = sorted({c for f in raw for c in f.get_flattened_data()} - bg, key=lambda c: c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114)
    denom = max(1, len(colors) - 1)
    mapping = {c: P[ramp[round(i * (len(ramp) - 1) / denom)]] + (255,) for i, c in enumerate(colors)}
    out = []
    for f in raw:
        img = Image.new('RGBA', (fw, fh))
        img.putdata([mapping.get(c, (0, 0, 0, 0)) for c in f.get_flattened_data()])
        out.append(img)
    return out


DEBRIS_EARTH = load_vfx_frames(TREB / 'debris_burst.png', 53, 43, 12, [36, 18, 12, 13, 14, 15, 16])
DEBRIS_STONE = load_vfx_frames(TREB / 'debris_burst.png', 53, 43, 12, [36, 39, 40, 41, 42, 43])
DUST_EARTH = load_vfx_frames(DOZER2 / 'dust_kick.png', 52, 28, 8, [36, 13, 14, 15, 16, 17])
LAND_DUST = load_vfx_frames(DOZER2 / 'landing_dust.png', 53, 44, 10, [36, 13, 14, 15, 16, 17])
HIT_SPARK = load_vfx_frames(COMMON / 'hit_star.png', 45, 43, 6, [36, 27, 28, 29, 23, 45])
SPARK_CLINK = load_vfx_frames(COMMON / 'spark_burst.png', 64, 35, 8, [36, 28, 29, 22, 23, 45])
RING_ALERT = load_vfx_frames(COMMON / 'shockwave_ring.png', 116, 50, 8, [36, 26, 27, 28, 29, 23])

DIGITS = [
    '',
    '010110010010010010111',
    '111001001111100100111',
    '111001001111001001111',
    '101101101111001001001',
    '111100100111001001111',
    '111100100111101101111',
    '111001001010010010010',
    '111101101111101101111',
]

# 11x9 board (132x108 px at 12 px/tile), 90 frames @ 50 fps (1.80 s)
BOARD_W, BOARD_H = 11, 9
W, H = BOARD_W * 12, BOARD_H * 12
FRAMES = 90

# Cross centered at (5, 4), Size = 2 (9 direct targets):
#   Center (5,4) safe '1'
#   Left:  (4,4) safe '0' (opens 3-cell cascade: (3,3), (4,3), (4,5)), (3,4) MINE -> flagged
#   Right: (6,4) safe '2', (7,4) MINE -> flagged
#   Up:    (5,3) safe '1', (5,2) safe '1'
#   Down:  (5,5) MINE -> flagged, (5,6) safe '1'
INITIAL = [
    "###########",
    "##2111112##",
    "##121#1F2##",
    "##1####11##",
    "##2#####1##",
    "##21###11##",
    "##2F1#112##",
    "###22222###",
    "###########",
]

CENTER = (5, 4)
TARGETS = [
    (5, 4),
    (4, 4), (3, 4),
    (6, 4), (7, 4),
    (5, 3), (5, 2),
    (5, 5), (5, 6),
]
MINES = {(3, 4), (7, 4), (5, 5)}
SAFE_TARGETS = {
    (5, 4): 1,
    (4, 4): 0,
    (6, 4): 2,
    (5, 3): 1,
    (5, 2): 1,
    (5, 6): 1,
}
CASCADE = {(3, 3): 1, (4, 3): 1, (4, 5): 1}

CASCADE_START = 56
CASCADE_OPEN_F = CASCADE_START + 15  # f=71..75


def cell_center(col, row):
    return col * 12 + 6, row * 12 + 6


def paste_center(dst, src, cx, cy, alpha=255):
    if src is None or alpha <= 0:
        return
    img = src
    if alpha < 255:
        img = src.copy()
        r, g, b, a = img.split()
        a = a.point(lambda v: (v * alpha) // 255)
        img = Image.merge('RGBA', (r, g, b, a))
    dst.alpha_composite(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))


def add_outline(img, color):
    w, h = img.size
    px = img.load()
    out = img.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                        opx[x, y] = color + (255,)
                        break
    return out


def draw_digit(d, cx, cy, n, color=P[23]):
    if n <= 0:
        return
    for l, ch in enumerate(DIGITS[n]):
        if ch == '1':
            d.point((cx - 2 + l % 3, cy - 4 + l // 3), fill=color + (255,))


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def render_board(f, trigger_frames):
    im = Image.new('RGBA', (W, H), A(37))
    d = ImageDraw.Draw(im)

    for row in range(BOARD_H):
        for col in range(BOARD_W):
            cx, cy = cell_center(col, row)
            ch = INITIAL[row][col]
            pos = (col, row)

            if pos in SAFE_TARGETS:
                tf = trigger_frames[pos]
                if f < tf:
                    im.alpha_composite(CLOSED, (col * 12, row * 12))
                else:
                    im.alpha_composite(OPENED, (col * 12, row * 12))
                    if f >= tf + 4:
                        draw_digit(d, cx, cy, SAFE_TARGETS[pos])
            elif pos in MINES:
                tf = trigger_frames[pos]
                im.alpha_composite(CLOSED, (col * 12, row * 12))
                if f >= tf + 9:
                    im.alpha_composite(FLAG_STATIC, (col * 12, row * 12))
            elif pos in CASCADE:
                if f < CASCADE_OPEN_F:
                    im.alpha_composite(CLOSED, (col * 12, row * 12))
                else:
                    im.alpha_composite(OPENED, (col * 12, row * 12))
                    if f >= CASCADE_OPEN_F + 4:
                        draw_digit(d, cx, cy, CASCADE[pos])
            elif ch == '#':
                im.alpha_composite(CLOSED, (col * 12, row * 12))
            elif ch == 'F':
                im.alpha_composite(CLOSED, (col * 12, row * 12))
                im.alpha_composite(FLAG_STATIC, (col * 12, row * 12))
            else:
                im.alpha_composite(OPENED, (col * 12, row * 12))
                draw_digit(d, cx, cy, int(ch))

    # Stage 0: Shared primary yellow selection (f=0..14, 300 ms) on all 9 cross cells
    if 0 <= f < 15:
        sel = PRIMARY[(2 * f + 1) * 8 // 30]
        for col, row in TARGETS:
            im.alpha_composite(sel, (col * 12, row * 12))

    # Direct ruptures & Flag_Show unfurls
    for pos, tf in trigger_frames.items():
        cx, cy = cell_center(*pos)
        age = f - tf
        if pos in SAFE_TARGETS and 0 <= age < 5:
            paste_center(im, RUPTURE[(2 * age + 1) * 9 // 10], cx, cy)
        elif pos in MINES and 0 <= age < 9:
            im.alpha_composite(FLAG_SHOW[age], (pos[0] * 12, pos[1] * 12))

    # Stage 2: Mandatory shared secondary white outline (f=56..70) + rupture (f=71..75) on CASCADE only
    if CASCADE_START <= f < CASCADE_START + 20:
        t = f - CASCADE_START
        sprite = HIGHLIGHT[(2 * t + 1) * 8 // 30] if t < 15 else RUPTURE[(2 * (t - 15) + 1) * 9 // 10]
        for col, row in CASCADE:
            paste_center(im, sprite, *cell_center(col, row))

    return im


# =============================================================================
# VARIANT A: Core Auger — Spinning Steel Drill Plunges into Center, 4 Trench Ridges Radiate Out
# =============================================================================

def make_auger(phase):
    """18x28 vertical spinning iron drill bit with T-handle and spiral flutes."""
    img = Image.new('RGBA', (18, 28), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Wooden/brass T-handle across top
    d.rectangle((2, 2, 15, 5), fill=A(13))
    d.line((2, 2, 15, 2), fill=A(15))
    d.rectangle((7, 1, 10, 7), fill=A(22))
    d.line((7, 1, 8, 6), fill=A(23))
    # Steel collar
    d.rectangle((5, 7, 12, 9), fill=A(41))
    d.line((6, 7, 10, 7), fill=A(44))
    # Tapered spiral auger cone (y=10..25)
    for y in range(10, 26):
        half = max(1, int(round((26 - y) * 0.34)))
        x0, x1 = 9 - half, 8 + half
        for x in range(x0, x1 + 1):
            flute = ((y + phase * 2 + (x - x0)) % 4)
            if flute == 0:
                col = 45 if x < 9 else 43
            elif flute == 1:
                col = 42 if x < 9 else 40
            elif flute == 2:
                col = 40
            else:
                col = 39
            d.point((x, y), fill=A(col))
    return add_outline(img, INK)


AUGERS = [make_auger(i) for i in range(4)]


def make_earth_crest():
    """12x10 churning soil crest travelling along an arm."""
    img = Image.new('RGBA', (12, 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((1, 2, 10, 8), fill=A(13))
    d.ellipse((2, 2, 9, 6), fill=A(14))
    d.line((3, 3, 7, 3), fill=A(16))
    d.point((4, 5), fill=A(12))
    d.point((7, 6), fill=A(18))
    return add_outline(img, INK)


CREST = make_earth_crest()


def render_variant_a(f):
    # Radial wave from center: ring 0 @ f=23, ring 1 @ f=29, ring 2 @ f=35
    triggers = {pos: 23 + (abs(pos[0] - CENTER[0]) + abs(pos[1] - CENTER[1])) * 6 for pos in TARGETS}
    im = render_board(f, triggers)
    cx, cy = cell_center(*CENTER)

    # 1. Steel auger slams down into center (f=15..28), spins hard (f=20..30), retracts (f=30..36)
    if 15 <= f <= 36:
        if f < 21:
            k = ease_out((f - 15) / 6.0)
            ay = cy - 26 + k * 19
            vis = 1.0
        elif f < 30:
            # Drilling vibrate into center tile
            ay = cy - 7 + (1 if f % 2 == 0 else 0)
            vis = 0.85
        else:
            k = ease_in_out((f - 30) / 6.0)
            ay = cy - 7 - k * 24
            vis = 1.0
        auger = AUGERS[(f // 2) % 4]
        alpha = 255 if f < 33 else int(255 * (1 - (f - 33) / 4.0))
        paste_center(im, auger, cx + (1 if 21 <= f < 29 and f % 2 == 0 else 0), ay, alpha=alpha)

    # Center drilling debris burst at f=21
    if 21 <= f < 21 + len(DEBRIS_EARTH):
        db = DEBRIS_EARTH[f - 21].resize((36, 30), Image.NEAREST)
        paste_center(im, db, cx, cy - 2)

    # 2. Four churning underground crests racing outward along + arms (f=23..39)
    if 23 <= f <= 39:
        t = (f - 23) / 14.0
        dist = min(2.15, t * 2.15) * 12.0
        alpha = 255 if f <= 35 else int(255 * (1 - (f - 35) / 4.0))
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            wx = cx + dx * dist
            wy = cy + dy * dist
            paste_center(im, CREST, wx, wy, alpha=alpha)

    # 3. Per-target bursts: safe -> dust kick, mine -> metallic spark clink!
    for pos, tf in triggers.items():
        age = f - tf
        px, py = cell_center(*pos)
        if pos in MINES:
            if 0 <= age < len(HIT_SPARK):
                paste_center(im, HIT_SPARK[age].resize((20, 19), Image.NEAREST), px, py - 1)
            if 0 <= age < len(SPARK_CLINK):
                paste_center(im, SPARK_CLINK[age].resize((28, 16), Image.NEAREST), px, py - 2)
        elif pos in SAFE_TARGETS and pos != CENTER:
            if 0 <= age < len(DUST_EARTH):
                paste_center(im, DUST_EARTH[age].resize((22, 12), Image.NEAREST), px, py + 2, alpha=190)

    return im


# =============================================================================
# VARIANT B: Burrow Moles — 4 Cute/Tactical Digging Moles Race Out Along the Cross
# =============================================================================

def make_mole(step=0):
    """14x12 top-down pixel-art burrowing mole facing right (brown furry mound + paws + pink nose)."""
    img = Image.new('RGBA', (14, 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Digging front paws alternating by step
    paw_f = 1 if step % 2 == 0 else -1
    d.rectangle((8 + paw_f, 1, 10 + paw_f, 3), fill=A(16))
    d.rectangle((8 - paw_f, 8, 10 - paw_f, 10), fill=A(16))
    # Plump dark-brown mole body / dirt helmet
    d.ellipse((1, 2, 10, 9), fill=A(12))
    d.ellipse((2, 2, 9, 8), fill=A(13))
    d.line((3, 3, 7, 3), fill=A(14))
    # Tiny eyes
    d.point((8, 4), fill=A(36))
    d.point((8, 7), fill=A(36))
    # Bright pink twitchy nose pointing right!
    d.rectangle((10, 5, 12, 6), fill=A(35))
    d.point((12, 5), fill=A(45))
    return add_outline(img, INK)


def make_alert_mark():
    """7x11 crisp pixel '!' alert icon when a mole sniffs a mine."""
    img = Image.new('RGBA', (7, 11), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((2, 1, 4, 5), fill=A(28))
    d.line((3, 1, 3, 5), fill=A(23))
    d.point((3, 1), fill=A(45))
    d.rectangle((2, 7, 4, 9), fill=A(28))
    d.point((3, 8), fill=A(23))
    return add_outline(img, INK)


MOLES = [make_mole(0), make_mole(1)]
ALERT_MARK = make_alert_mark()


def render_variant_b(f):
    # Moles burst out from center (5,4) at f=20 -> ring 1 @ f=27 -> ring 2 @ f=34
    triggers = {pos: 20 + (abs(pos[0] - CENTER[0]) + abs(pos[1] - CENTER[1])) * 7 for pos in TARGETS}
    im = render_board(f, triggers)
    cx, cy = cell_center(*CENTER)

    # Center burrow dust pop when moles emerge (f=17..26)
    if 17 <= f < 17 + len(LAND_DUST):
        paste_center(im, LAND_DUST[f - 17].resize((26, 22), Image.NEAREST), cx, cy)

    # Four moles scurrying out along Left, Right, Up, Down arms!
    arms = [
        ((-1, 0), 180, (3, 4)),  # left hits mine at dist 2
        ((1, 0), 0, (7, 4)),     # right hits mine at dist 2
        ((0, -1), 90, None),     # up is all safe (dist 2)
        ((0, 1), -90, (5, 5)),   # down hits mine at dist 1 (then skips over to safe dist 2!)
    ]
    for (dx, dy), deg, mine_pos in arms:
        if 19 <= f <= 44:
            # Travel outward 0 -> 2.1 cells on f=19..36, then duck underground f=37..44
            if f <= 36:
                dist = ((f - 19) / 14.0) * 2.0
                # If mole meets a mine, brief startle hop back 3 px!
                if mine_pos is not None:
                    mtf = triggers[mine_pos]
                    if 0 <= f - mtf < 4:
                        dist -= 0.28 * sin((f - mtf) / 4.0 * pi)
                dist = max(0.0, min(2.1, dist))
                mx = cx + dx * dist * 12.0
                my = cy + dy * dist * 12.0
                mole = MOLES[(f // 2) % 2].rotate(deg, resample=Image.NEAREST, expand=True)
                paste_center(im, mole, mx, my)
                # Tiny dirt crumbs trailing behind mole
                d = ImageDraw.Draw(im)
                for k in (1, 2):
                    tx = int(mx - dx * (5 + k * 3) + ((f + k) % 3 - 1))
                    ty = int(my - dy * (5 + k * 3) + ((f * 2 + k) % 3 - 1))
                    d.point((tx, ty), fill=A(14 if k == 1 else 13))
            elif f <= 42:
                # Dive back down with quick dust puff at arm tip
                end_dist = 2.0
                ex = cx + dx * end_dist * 12.0
                ey = cy + dy * end_dist * 12.0
                idx = f - 37
                if 0 <= idx < len(DUST_EARTH):
                    paste_center(im, DUST_EARTH[idx].resize((20, 10), Image.NEAREST), ex, ey, alpha=190)

    # Crisp popping '!' alert icons floating up above mines when moles sniff them!
    for pos in MINES:
        age = f - triggers[pos]
        if 0 <= age < 14:
            mx, my = cell_center(*pos)
            hop = sin(min(1.0, age / 6.0) * pi * 0.5) * 9
            alpha = 255 if age < 10 else int(255 * (1 - (age - 10) / 4.0))
            paste_center(im, ALERT_MARK, mx, my - 5 - hop, alpha=alpha)

    return im


# =============================================================================
# VARIANT C: Trench Shovel — Two Crisp Sweeps (Horizontal then Vertical) with Toothed Icon Spade
# =============================================================================

def make_toothed_spade():
    """24x20 toothed iron excavator spade (from Excavator.aseprite) angled along horizontal cut."""
    img = Image.new('RGBA', (24, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Wooden handle going upper-left to collar
    for k in range(8):
        d.rectangle((2 + k, 2 + k, 4 + k, 3 + k), fill=A(13))
        d.point((2 + k, 2 + k), fill=A(15))
    # Heavy serrated steel shovel scoop at bottom-right
    d.polygon([(9, 9), (16, 7), (21, 13), (15, 17), (9, 14)], fill=A(41))
    d.polygon([(11, 9), (16, 8), (19, 12), (14, 15)], fill=A(43))
    d.line((12, 9, 18, 12), fill=A(45))
    # Serrated digging teeth on cutting edge
    for tx, ty in [(21, 13), (19, 15), (17, 17)]:
        d.rectangle((tx - 1, ty - 1, tx, ty), fill=A(45))
    return add_outline(img, INK)


SPADE = make_toothed_spade()


def render_variant_c(f):
    # Two-beat cross cut:
    #   Beat 1 (f=16..31): Horizontal sweep left -> right across row 4 (cols 3,4,5,6,7 @ f=18,21,24,27,30)
    #   Beat 2 (f=33..48): Vertical sweep top -> bottom across col 5 (rows 2,3,4,5,6 @ f=35,38,41,44,47)
    triggers = {
        (3, 4): 18, (4, 4): 21, (5, 4): 24, (6, 4): 27, (7, 4): 30,
        (5, 2): 35, (5, 3): 38, (5, 5): 44, (5, 6): 47,
    }
    im = render_board(f, triggers)
    d = ImageDraw.Draw(im)

    # Beat 1: Horizontal shovel trench cut (f=15..32)
    if 15 <= f <= 32:
        t = (f - 15) / 17.0
        sx = cell_center(3, 4)[0] - 8 + t * (4 * 12 + 16)
        sy = cell_center(5, 4)[1] - 4 + sin(t * pi * 4.0) * 1.5
        # Furrow soil streak behind blade
        x_start = cell_center(3, 4)[0] - 5
        d.line((x_start, cell_center(5, 4)[1] + 2, int(sx - 4), cell_center(5, 4)[1] + 2), fill=A(14))
        d.line((x_start, cell_center(5, 4)[1] + 3, int(sx - 4), cell_center(5, 4)[1] + 3), fill=A(12))
        paste_center(im, SPADE, sx, sy)

    # Beat 2: Vertical shovel trench cut (f=32..49)
    if 32 <= f <= 49:
        t = (f - 32) / 17.0
        sx = cell_center(5, 4)[0] + 4 + sin(t * pi * 4.0) * 1.5
        sy = cell_center(5, 2)[1] - 8 + t * (4 * 12 + 16)
        y_start = cell_center(5, 2)[1] - 5
        d.line((cell_center(5, 4)[0] - 2, y_start, cell_center(5, 4)[0] - 2, int(sy - 4)), fill=A(14))
        d.line((cell_center(5, 4)[0] - 1, y_start, cell_center(5, 4)[0] - 1, int(sy - 4)), fill=A(12))
        sp_v = SPADE.rotate(-75, resample=Image.NEAREST, expand=True)
        paste_center(im, sp_v, sx, sy)

    # Per-cell contact cues along both cuts
    for pos, tf in triggers.items():
        age = f - tf
        px, py = cell_center(*pos)
        if pos in MINES:
            if 0 <= age < len(HIT_SPARK):
                paste_center(im, HIT_SPARK[age].resize((18, 17), Image.NEAREST), px, py - 1)
            if 0 <= age < len(SPARK_CLINK):
                paste_center(im, SPARK_CLINK[age].resize((26, 15), Image.NEAREST), px, py - 2)
        elif pos in SAFE_TARGETS:
            if 0 <= age < len(DUST_EARTH):
                paste_center(im, DUST_EARTH[age].resize((22, 12), Image.NEAREST), px, py + 2, alpha=190)

    return im


# =============================================================================
# VARIANT D: Seismic Cross — Center Stamp + 4 Amber Fissure Beams & Crimson Mine Echoes
# =============================================================================

def render_variant_d(f):
    # Snappy shockwave cross: ring 0 @ f=19, ring 1 @ f=24, ring 2 @ f=29
    triggers = {pos: 19 + (abs(pos[0] - CENTER[0]) + abs(pos[1] - CENTER[1])) * 5 for pos in TARGETS}
    im = render_board(f, triggers)
    d = ImageDraw.Draw(im)
    cx, cy = cell_center(*CENTER)

    # 1. Center seismic stamp flash & stone dust (f=16..27)
    if 16 <= f < 16 + len(HIT_SPARK):
        paste_center(im, HIT_SPARK[f - 16].resize((26, 25), Image.NEAREST), cx, cy)
    if 18 <= f < 18 + len(DEBRIS_STONE):
        paste_center(im, DEBRIS_STONE[f - 18].resize((32, 26), Image.NEAREST), cx, cy - 2)

    # 2. Four glowing jagged amber fissure lines shooting out along + arms (f=17..42)
    if 17 <= f <= 42:
        grow = min(1.0, (f - 17) / 11.0)
        fade = 1.0 if f <= 33 else max(0.0, 1.0 - (f - 33) / 9.0)
        max_len = int(round(2.45 * 12 * grow))
        if fade > 0.05:
            col_core = P[45] if f < 24 else (P[23] if f < 32 else P[22])
            col_edge = P[22] if f < 30 else P[21]
            alpha = int(255 * fade)
            layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            for arm_idx, (dx, dy) in enumerate([(-1, 0), (1, 0), (0, -1), (0, 1)]):
                px, py = -dy, dx
                for step in range(2, max_len + 1):
                    # Crisp 1px jagged tectonic zigzag
                    zig = ((step // 4 + arm_idx) % 3) - 1
                    x = cx + dx * step + px * zig
                    y = cy + dy * step + py * zig
                    ld.point((x, y), fill=col_core + (alpha,))
                    ld.point((x + px, y + py), fill=col_edge + (alpha // 2,))
                    ld.point((x - px, y - py), fill=P[36] + (alpha // 2,))
                # Bright spearhead spark at leading tip while growing
                if grow < 1.0:
                    tx, ty = cx + dx * max_len, cy + dy * max_len
                    ld.rectangle((tx - 1, ty - 1, tx + 1, ty + 1), fill=P[45] + (255,))
            im.alpha_composite(layer)

    # 3. Crimson seismic echo rings on detected mines + crisp amber tile border flash on safe cells
    for pos, tf in triggers.items():
        age = f - tf
        px, py = cell_center(*pos)
        if pos in MINES:
            if 0 <= age < len(RING_ALERT):
                paste_center(im, RING_ALERT[age].resize((34, 15), Image.NEAREST), px, py + 1, alpha=235)
            if 0 <= age < 5:
                d.rectangle((px - 5, py - 5, px + 5, py + 5), outline=A(28 if age < 3 else 23))
        elif pos in SAFE_TARGETS and 0 <= age < 5:
            d.rectangle((px - 5, py - 5, px + 5, py + 5), outline=A(23 if age < 2 else 22))

    return im


VARIANTS = [
    ('A_auger', render_variant_a),
    ('B_moles', render_variant_b),
    ('C_shovel', render_variant_c),
    ('D_seismic', render_variant_d),
]

for folder, fn in VARIANTS:
    out_dir = Path(folder)
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob('*.png'):
        old.unlink()
    for f in range(FRAMES):
        fn(f).save(out_dir / f'{f:03d}.png')

print(f'Rendered {len(VARIANTS)} Excavator variants x {FRAMES} frames ({W}x{H})')
