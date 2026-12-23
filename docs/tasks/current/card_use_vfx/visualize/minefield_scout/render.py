# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render four distinct MinefieldScout visual direction studies on the real 12-PPU game board."""
from math import sin, cos, pi
import os
import random
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)

COMMON = Path('../chain_reaction/parts')
DOZER = Path('../erosion_dozer/parts')
DOZER2 = Path('../erosion_dozer/round2/parts')
PARTS = Path('parts')

P = [ImageColor.getrgb(c) for c in (COMMON / 'apollo.txt').read_text().split()]
A = lambda i, alpha=255: P[i] + (alpha,)
INK = P[36]

# Load real game tiles and shared cell animation strips (exact unmodified game sprites)
TILES = Image.open(COMMON / 'tiles.png').convert('RGBA')
CLOSED, OPENED, FLAG_STATIC = [TILES.crop(b) for b in [(67, 19, 79, 31), (51, 19, 63, 31), (2, 19, 14, 31)]]

def load_strip(path):
    src = Image.open(path).convert('RGBA')
    s = src.height
    return [src.crop((x, 0, x + s, s)) for x in range(0, src.width, s)]

PRIMARY_RAW = load_strip(DOZER2 / 'Highlight_Select.png')
PRIMARY = []
for fr in PRIMARY_RAW:
    im = fr.copy()
    im.putdata([(252, 255, 55, c[3]) for c in im.get_flattened_data()])
    PRIMARY.append(im)

HIGHLIGHT = load_strip(DOZER / 'Highlight_Show.png')
RUPTURE = load_strip(DOZER / 'Open.png')
FLAG_SHOW = load_strip(PARTS / 'Flag_Show.png')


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


# Existing PixelLab VFX sheets remapped to Apollo ramps (exact sheet frame sizes from chain_reaction/render.py)
HIT_GOLD = load_vfx_frames(COMMON / 'hit_star.png', 45, 43, 6, [36, 21, 22, 23, 45])
HIT_SPARK = load_vfx_frames(COMMON / 'hit_star.png', 45, 43, 6, [36, 27, 28, 29, 23, 45])
SPARK_CLINK = load_vfx_frames(COMMON / 'spark_burst.png', 64, 35, 8, [36, 28, 29, 22, 23, 45])
RING_ALERT = load_vfx_frames(COMMON / 'shockwave_ring.png', 116, 50, 8, [36, 26, 27, 28, 29, 23])
RING_GOLD = load_vfx_frames(COMMON / 'shockwave_ring.png', 116, 50, 8, [36, 21, 22, 23, 45])
DUST_EARTH = load_vfx_frames(DOZER2 / 'dust_kick.png', 52, 28, 8, [36, 13, 14, 15, 16, 17])

# 3x7 pixel digits matching previous studies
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

# 11x9 board (132x108 px at 12 px/tile)
# Row 4 cols 3..7 are the 5 horizontal MinefieldScout targets:
#   (3,4) safe '2'
#   (4,4) MINE -> flagged
#   (5,4) safe '0' (triggers cascade on (5,3), (4,5), (5,5), (6,5))
#   (6,4) MINE -> flagged
#   (7,4) safe '1'
BOARD_W, BOARD_H = 11, 9
W, H = BOARD_W * 12, BOARD_H * 12  # 132 x 108
FRAMES = 88  # 50 fps (20 ms/frame, 1.76 s)

INITIAL = [
    "###########",
    "##2211122##",
    "##2F1#1F2##",
    "##111#111##",
    "##2#####1##",
    "##21###11##",
    "##2F11112##",
    "###22222###",
    "###########",
]

TARGETS = [(3, 4), (4, 4), (5, 4), (6, 4), (7, 4)]
MINES = {(4, 4), (6, 4)}
SAFE_TARGETS = {(3, 4): 2, (5, 4): 0, (7, 4): 1}
CASCADE = {(5, 3): 1, (4, 5): 1, (5, 5): 1, (6, 5): 1}

# Shared secondary cascade timing (identical across all 4 variants: f=54..73)
CASCADE_START = 54
CASCADE_OPEN_F = CASCADE_START + 15  # 69..73 = 5 frames (100 ms) of GameCellsOpen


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


def render_board(f, target_trigger_frames):
    """
    Render the real 12-PPU game board at frame f.
    target_trigger_frames: dict[(col, row) -> trigger_frame] when each direct target is scanned.
    Safe direct targets play GameCellsOpen (5 frames) then show opened tile + digit.
    Mined direct targets play Flag_Show (9 frames, 180 ms) then show static flag.
    Cascade cells play Highlight_Show (f=54..68) then GameCellsOpen (f=69..73) then opened + digit.
    """
    im = Image.new('RGBA', (W, H), A(37))
    d = ImageDraw.Draw(im)

    for row in range(BOARD_H):
        for col in range(BOARD_W):
            cx, cy = cell_center(col, row)
            ch = INITIAL[row][col]
            pos = (col, row)

            if pos in SAFE_TARGETS:
                tf = target_trigger_frames[pos]
                if f < tf:
                    im.alpha_composite(CLOSED, (col * 12, row * 12))
                else:
                    im.alpha_composite(OPENED, (col * 12, row * 12))
                    if f >= tf + 4:
                        draw_digit(d, cx, cy, SAFE_TARGETS[pos])
            elif pos in MINES:
                tf = target_trigger_frames[pos]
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

    # Stage 0: Shared primary yellow selection (f=0..14, 300 ms) on all 5 line targets
    if 0 <= f < 15:
        sel_sprite = PRIMARY[(2 * f + 1) * 8 // 30]
        for col, row in TARGETS:
            im.alpha_composite(sel_sprite, (col * 12, row * 12))

    # Direct target ruptures (safe cells) & Flag_Show unfurl (mined cells)
    for pos, tf in target_trigger_frames.items():
        cx, cy = cell_center(*pos)
        age = f - tf
        if pos in SAFE_TARGETS and 0 <= age < 5:
            rup = RUPTURE[(2 * age + 1) * 9 // 10]
            paste_center(im, rup, cx, cy)
        elif pos in MINES and 0 <= age < 9:
            im.alpha_composite(FLAG_SHOW[age], (pos[0] * 12, pos[1] * 12))

    # Stage 2: Mandatory shared secondary white outline (f=54..68) + standard rupture (f=69..73) on CASCADE only
    if CASCADE_START <= f < CASCADE_START + 20:
        t = f - CASCADE_START
        sprite = HIGHLIGHT[(2 * t + 1) * 8 // 30] if t < 15 else RUPTURE[(2 * (t - 15) + 1) * 9 // 10]
        for col, row in CASCADE:
            cx, cy = cell_center(col, row)
            paste_center(im, sprite, cx, cy)

    return im


# =============================================================================
# VARIANT A: Falcon Flyby — White Scout Falcon swooping along the line
# =============================================================================

def make_falcon(wing_pose):
    """28x24 crisp top-down pixel-art white scout falcon flying right (echoing MinefieldScout.aseprite)."""
    img = Image.new('RGBA', (28, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Tail feathers (left)
    d.polygon([(2, 10), (8, 11), (8, 13), (2, 14)], fill=A(43))
    d.line((3, 11, 7, 11), fill=A(44))
    d.line((3, 13, 7, 13), fill=A(41))
    # Sleek white/cream torso
    d.ellipse((7, 9, 21, 15), fill=A(45))
    d.line((9, 10, 19, 10), fill=A(45))
    d.line((9, 14, 19, 14), fill=A(17))
    # Head + dark eye + golden beak pointing right
    d.rectangle((19, 10, 23, 14), fill=A(45))
    d.point((21, 11), fill=A(36))  # sharp eye
    d.point((22, 11), fill=A(22))
    d.polygon([(23, 11), (26, 12), (23, 13)], fill=A(22))  # golden beak
    d.point((24, 12), fill=A(23))

    if wing_pose == 0:  # Wide swept wings
        # Top wing
        d.polygon([(11, 10), (18, 10), (14, 2), (9, 3)], fill=A(45))
        d.polygon([(10, 9), (14, 4), (11, 3), (9, 6)], fill=A(17))
        d.line((14, 2, 18, 10), fill=A(45))
        d.point((9, 3), fill=A(42))
        # Bottom wing
        d.polygon([(11, 14), (18, 14), (14, 22), (9, 21)], fill=A(44))
        d.polygon([(10, 15), (14, 20), (11, 21), (9, 18)], fill=A(16))
        d.point((9, 21), fill=A(41))
    elif wing_pose == 1:  # Swept back fast glide
        d.polygon([(12, 10), (19, 10), (11, 4), (7, 6)], fill=A(45))
        d.line((8, 6, 13, 9), fill=A(17))
        d.polygon([(12, 14), (19, 14), (11, 20), (7, 18)], fill=A(44))
        d.line((8, 18, 13, 15), fill=A(16))
    else:  # Compact power downstroke
        d.polygon([(11, 10), (18, 10), (15, 6), (10, 7)], fill=A(44))
        d.polygon([(11, 14), (18, 14), (15, 18), (10, 17)], fill=A(43))
        d.line((11, 7, 16, 8), fill=A(45))
        d.line((11, 17, 16, 16), fill=A(17))

    return add_outline(img, INK)


FALCONS = [make_falcon(0), make_falcon(1), make_falcon(2), make_falcon(1)]


def render_variant_a(f):
    # Falcon swoops across cols 3..7 on frames 16..46 (6 frames per cell)
    triggers = {pos: 20 + i * 5 for i, pos in enumerate(TARGETS)}
    im = render_board(f, triggers)
    d = ImageDraw.Draw(im)

    # Falcon flight from left edge (x=-12) to right edge (x=W+14) on f=14..48
    if 14 <= f <= 48:
        t = (f - 14) / 34.0
        bx = -10 + t * (W + 24)
        _, row_y = cell_center(5, 4)
        # Slight predatory swoop curve
        by = row_y - 7 + sin(t * pi * 2.0) * 2.5

        # Crisp translucent ground shadow directly below bird on the tiles
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.ellipse((int(bx) - 8, int(row_y) + 1, int(bx) + 8, int(row_y) + 6), fill=P[36] + (105,))
        im.alpha_composite(sh)

        # Crisp white/cyan wind slipstream behind wings
        for k in range(1, 6):
            tx = bx - 8 - k * 5
            ty1 = by - 5 + (k % 2)
            ty2 = by + 5 - (k % 2)
            col = P[45] if k <= 2 else P[5]
            d.line((int(tx), int(ty1), int(tx + 3), int(ty1)), fill=col + (200 - k * 28,))
            d.line((int(tx), int(ty2), int(tx + 3), int(ty2)), fill=col + (200 - k * 28,))

        bird = FALCONS[(f // 3) % len(FALCONS)]
        paste_center(im, bird, bx, by)

    # Floating white feathers kicked up behind safe tile openings
    for i, pos in enumerate(TARGETS):
        tf = triggers[pos]
        age = f - tf
        cx, cy = cell_center(*pos)
        if pos in SAFE_TARGETS and 0 <= age < 16:
            for k in range(2):
                fx = cx - 2 + (k * 5 - 2) - age * 0.4 + sin(age * 0.6 + k) * 2.5
                fy = cy - 3 - age * 0.65 + (age * age) * 0.025
                col = P[45] if k == 0 else P[17]
                d.point((int(fx), int(fy)), fill=col + (255,))
                d.point((int(fx) + 1, int(fy)), fill=P[43] + (255,))
        elif pos in MINES:
            # Golden sight-lock ring + crisp glint star when falcon spots a mine!
            if 0 <= age < len(RING_GOLD):
                rg = RING_GOLD[age].resize((30, 14), Image.NEAREST)
                paste_center(im, rg, cx, cy + 1, alpha=220)
            if 0 <= age < len(HIT_GOLD):
                hs = HIT_GOLD[age].resize((20, 19), Image.NEAREST)
                paste_center(im, hs, cx, cy - 2)

    return im


# =============================================================================
# VARIANT B: Sapper Probe — Steel mine prod tapping each cell along the line
# =============================================================================

def make_probe():
    """20x24 crisp pixel-art sapper steel prod angled down-left (tip at bottom-left (2, 21))."""
    img = Image.new('RGBA', (20, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Tapered steel spike from (2,21) up-right to (11,11)
    for k in range(11):
        x = 2 + k
        y = 21 - k
        d.point((x, y), fill=A(45 if k < 3 else 43))
        d.point((x + 1, y), fill=A(41 if k > 2 else 44))
    # Brass ferrule collar at (12,10)
    d.rectangle((11, 9, 13, 11), fill=A(22))
    d.point((11, 9), fill=A(23))
    # Wooden grip handle up-right to (17,4)
    for k in range(6):
        x = 13 + k
        y = 9 - k
        d.rectangle((x - 1, y - 1, x, y), fill=A(13))
        d.point((x - 1, y - 1), fill=A(15))
    return add_outline(img, INK)


PROBE = make_probe()


def render_variant_b(f):
    # 6 frames per cell (f=16..46): swift jab into each of the 5 tiles!
    triggers = {pos: 19 + i * 6 for i, pos in enumerate(TARGETS)}
    im = render_board(f, triggers)

    # Probe visits each cell i=0..4 on f=15..48
    if 15 <= f <= 48:
        seg = (f - 15) // 6
        local_f = (f - 15) % 6
        if seg < len(TARGETS):
            pos = TARGETS[seg]
            cx, cy = cell_center(*pos)
            is_mine = pos in MINES
            if local_f < 2:
                # Approach / raise above cell
                k = local_f / 2.0
                px = cx + 8 - k * 2
                py = cy - 14 + k * 2
                ang = 0
            elif local_f < 4:
                # Sharp jab down onto tile center!
                px = cx + 6
                py = cy - 8
                ang = 0
            else:
                # Lift out — sharp metallic recoil if mine!
                recoil = 7 if is_mine else 3
                px = cx + 6 + recoil // 2
                py = cy - 10 - recoil
                ang = -16 if is_mine else -5
            pr = PROBE.rotate(ang, resample=Image.NEAREST, expand=True) if ang else PROBE
            paste_center(im, pr, px, py)

    # Per-cell contact cues: safe -> earthy dust puff, mine -> metallic CLINK sparks!
    for pos, tf in triggers.items():
        age = f - tf
        cx, cy = cell_center(*pos)
        if pos in SAFE_TARGETS:
            if 0 <= age < len(DUST_EARTH):
                dk = DUST_EARTH[age].resize((26, 14), Image.NEAREST)
                paste_center(im, dk, cx, cy + 2, alpha=210)
        elif pos in MINES:
            if 0 <= age < len(HIT_SPARK):
                hs = HIT_SPARK[age].resize((20, 19), Image.NEAREST)
                paste_center(im, hs, cx, cy - 2)
            if 0 <= age < len(SPARK_CLINK):
                sp = SPARK_CLINK[age].resize((32, 18), Image.NEAREST)
                paste_center(im, sp, cx, cy - 3)

    return im


# =============================================================================
# VARIANT C: Spyglass Sweep — Brass surveyor track + gliding crosshair lens
# =============================================================================

def make_spyglass_lens(alert=False):
    """20x20 crisp brass-rimmed optical reticle lens with translucent glass and crosshair."""
    img = Image.new('RGBA', (20, 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Translucent tinted glass interior
    glass_col = P[28] + (95,) if alert else P[4] + (85,)
    d.ellipse((3, 3, 16, 16), fill=glass_col)
    # Specular glass glint arc (top-left)
    d.line((5, 6, 7, 4), fill=P[45] + (210,))
    d.point((5, 7), fill=P[5] + (180,))
    # Fine pixel crosshair
    xh = A(28 if alert else 5)
    d.line((4, 10, 7, 10), fill=xh)
    d.line((12, 10, 15, 10), fill=xh)
    d.line((10, 4, 10, 7), fill=xh)
    d.line((10, 12, 10, 15), fill=xh)
    d.point((10, 10), fill=A(45 if alert else 23))
    # Brass outer bezel ring
    rim_dark = A(27 if alert else 20)
    rim_mid = A(28 if alert else 22)
    rim_hi = A(23 if alert else 23)
    d.arc((2, 2, 17, 17), 0, 360, fill=rim_mid)
    d.arc((1, 1, 18, 18), 0, 360, fill=INK + (255,))
    d.arc((2, 2, 17, 17), 200, 340, fill=rim_hi)
    d.arc((2, 2, 17, 17), 20, 160, fill=rim_dark)
    # Four tiny cardinal brass studs
    for sx, sy in [(10, 1), (10, 18), (1, 10), (18, 10)]:
        d.point((sx, sy), fill=A(23))
    return img


LENS_CALM = make_spyglass_lens(alert=False)
LENS_ALERT = make_spyglass_lens(alert=True)


def render_variant_c(f):
    triggers = {pos: 19 + i * 6 for i, pos in enumerate(TARGETS)}
    im = render_board(f, triggers)
    d = ImageDraw.Draw(im)

    x0, y0 = cell_center(*TARGETS[0])
    x1, _ = cell_center(*TARGETS[-1])

    # 1. Brass surveyor guide rail with graduation ticks along the scanned line (f=14..50)
    if 14 <= f <= 50:
        if f < 19:
            k = ease_out((f - 14) / 5.0)
            rx1 = x0 - 6 + int((x1 - x0 + 12) * k)
        elif f <= 46:
            rx1 = x1 + 6
        else:
            k = 1.0 - (f - 46) / 4.0
            rx1 = x0 - 6 + int((x1 - x0 + 12) * k)
        # Subtle dark backing + brass tick rule along top & bottom edges of the line
        d.line((x0 - 6, y0 - 6, rx1, y0 - 6), fill=A(21))
        d.line((x0 - 6, y0 + 6, rx1, y0 + 6), fill=A(21))
        for tx in range(x0 - 6, rx1 + 1, 6):
            d.point((tx, y0 - 7), fill=A(23))
            d.point((tx, y0 + 7), fill=A(23))

    # 2. Gliding optical lens sweeping cell-by-cell with crisp lock pause on mines (f=16..48)
    if 16 <= f <= 48:
        t = (f - 16) / 32.0
        # Slight dwell over mine cells for crisp readability
        lx = x0 - 4 + t * (x1 - x0 + 8)
        # Check if lens is right over a mine cell
        over_mine = any(abs(lx - cell_center(*m)[0]) <= 4 for m in MINES)
        lens = LENS_ALERT if over_mine else LENS_CALM
        paste_center(im, lens, lx, y0)

    # 3. Crisp corner lock brackets on detected mines + cyan optical glint on safe cells
    for pos, tf in triggers.items():
        age = f - tf
        cx, cy = cell_center(*pos)
        if pos in MINES and 0 <= age < 12:
            # Corner danger brackets snapping onto the tile
            pad = 6 if age < 3 else 5
            col = A(45 if age < 2 else (28 if age < 8 else 22))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    bx, by = cx + sx * pad, cy + sy * pad
                    d.line((bx, by, bx - sx * 2, by), fill=col)
                    d.line((bx, by, bx, by - sy * 2), fill=col)
        elif pos in SAFE_TARGETS and 0 <= age < 6:
            # Crisp cyan optical diagonal glint across opened tile
            gx = cx - 4 + age * 2
            d.line((gx, cy - 4, gx - 2, cy + 4), fill=A(5 if age < 3 else 45))

    return im


# =============================================================================
# VARIANT D: Scanner Wave — High-speed luminous cyan pulse + crimson mine echo
# =============================================================================

def make_scan_wave():
    """14x22 curved vertical cyan-mint luminous scanner front."""
    img = Image.new('RGBA', (14, 22), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for y in range(2, 20):
        ny = (y - 10.5) / 9.0
        curve_x = int(round(10 - ny * ny * 3.5))
        # Trailing soft blue glow
        for dx, col, alp in [(-5, 2, 80), (-4, 3, 130), (-3, 3, 180), (-2, 4, 230), (-1, 5, 255), (0, 45, 255)]:
            px = curve_x + dx
            if 0 <= px < 14:
                d.point((px, y), fill=P[col] + (alp,))
    return img


SCAN_WAVE = make_scan_wave()


def render_variant_d(f):
    # Snappy high-speed energy wave sweeping cols 3..7 (4 frames per cell, f=17..37!)
    triggers = {pos: 19 + i * 4 for i, pos in enumerate(TARGETS)}
    im = render_board(f, triggers)
    d = ImageDraw.Draw(im)

    x0, y0 = cell_center(*TARGETS[0])
    x1, _ = cell_center(*TARGETS[-1])

    # 1. Luminous trailing scan corridor behind the moving front (f=16..42)
    if 16 <= f <= 42:
        t = min(1.0, (f - 16) / 22.0)
        head_x = x0 - 8 + t * (x1 - x0 + 20)
        tail_x = max(x0 - 8, head_x - 36)
        if f <= 38:
            corridor = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            cd = ImageDraw.Draw(corridor)
            alpha = 95 if f <= 34 else int(95 * (1 - (f - 34) / 5.0))
            cd.rectangle((int(tail_x), y0 - 5, int(min(head_x, x1 + 6)), y0 + 5), fill=P[4] + (alpha,))
            cd.line((int(tail_x), y0 - 5, int(min(head_x, x1 + 6)), y0 - 5), fill=P[5] + (min(255, alpha * 2),))
            cd.line((int(tail_x), y0 + 5, int(min(head_x, x1 + 6)), y0 + 5), fill=P[5] + (min(255, alpha * 2),))
            im.alpha_composite(corridor)

            # Moving curved cyan wave front
            if head_x <= x1 + 10:
                paste_center(im, SCAN_WAVE, head_x, y0)
                # Trailing scan pixels
                rng = random.Random(f * 37)
                for _ in range(6):
                    sx = int(head_x - rng.uniform(4, 24))
                    sy = int(y0 + rng.uniform(-7, 7))
                    if x0 - 6 <= sx <= x1 + 6:
                        d.point((sx, sy), fill=A(rng.choice([4, 5, 45])))

    # 2. Sharp crimson-orange sonar echo ping ring on each detected mine!
    for pos, tf in triggers.items():
        age = f - tf
        cx, cy = cell_center(*pos)
        if pos in MINES:
            if 0 <= age < len(RING_ALERT):
                rg = RING_ALERT[age].resize((38, 17), Image.NEAREST)
                paste_center(im, rg, cx, cy + 1, alpha=235)
            if 0 <= age < 5:
                # Brief red core ping pulse inside tile before flag unfurls
                d.rectangle((cx - 4, cy - 4, cx + 4, cy + 4), outline=A(28 if age < 3 else 23))
        elif pos in SAFE_TARGETS and 0 <= age < 5:
            # Crisp cyan scanline border flash
            d.rectangle((cx - 5, cy - 5, cx + 5, cy + 5), outline=A(45 if age < 2 else 5))

    return im


VARIANTS = [
    ('A_falcon', render_variant_a),
    ('B_probe', render_variant_b),
    ('C_spyglass', render_variant_c),
    ('D_wave', render_variant_d),
]

for folder, fn in VARIANTS:
    out_dir = Path(folder)
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob('*.png'):
        old.unlink()
    for f in range(FRAMES):
        fn(f).save(out_dir / f'{f:03d}.png')

print(f'Rendered {len(VARIANTS)} MinefieldScout variants x {FRAMES} frames ({W}x{H})')
