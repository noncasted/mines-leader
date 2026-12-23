# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render four distinct Sonar visual direction studies on the real 12-PPU game board."""
from math import sin, cos, pi, atan2, hypot
import os
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)

COMMON = Path('../chain_reaction/parts')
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


HIT_GOLD = load_vfx_frames(COMMON / 'hit_star.png', 45, 43, 6, [36, 21, 22, 23, 45])
HIT_LIME = load_vfx_frames(COMMON / 'hit_star.png', 45, 43, 6, [36, 8, 9, 10, 11, 45])
HIT_AMETHYST = load_vfx_frames(COMMON / 'hit_star.png', 45, 43, 6, [36, 32, 34, 35, 5, 45])
RING_GOLD = load_vfx_frames(COMMON / 'shockwave_ring.png', 116, 50, 8, [36, 21, 22, 23, 45])
RING_CRIMSON = load_vfx_frames(COMMON / 'shockwave_ring.png', 116, 50, 8, [36, 26, 27, 28, 29, 23])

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

# 11x9 board (132x108 px at 12 px/tile), 76 frames @ 50 fps (1.52 s)
BOARD_W, BOARD_H = 11, 9
W, H = BOARD_W * 12, BOARD_H * 12
FRAMES = 76

# Closed patch in center with 3 unflagged hidden mines discovered by Sonar:
#   (4, 3), (7, 4), (4, 6) -> bounding-box center near (5.5, 4.5) => (66, 54) px
INITIAL = [
    "###########",
    "##1122112##",
    "##1######1#",
    "##2######2#",
    "##2######1#",
    "##1######2#",
    "##1F#####1#",
    "##2121211##",
    "###########",
]

MINES = [(4, 3), (7, 4), (4, 6)]
# Center of bounding box of discovered mines (matches runtime SonarTimeline)
CX = int(round((min(p[0] for p in MINES) + max(p[0] for p in MINES)) * 6 + 6))  # 66
CY = int(round((min(p[1] for p in MINES) + max(p[1] for p in MINES)) * 6 + 6))  # 54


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


def render_board(f, flag_triggers):
    """Render board with Flag_Show unfurling on each discovered mine at its trigger frame."""
    im = Image.new('RGBA', (W, H), A(37))
    d = ImageDraw.Draw(im)

    for row in range(BOARD_H):
        for col in range(BOARD_W):
            cx, cy = cell_center(col, row)
            ch = INITIAL[row][col]
            pos = (col, row)
            if pos in flag_triggers:
                im.alpha_composite(CLOSED, (col * 12, row * 12))
                if f >= flag_triggers[pos] + 9:
                    im.alpha_composite(FLAG_STATIC, (col * 12, row * 12))
            elif ch == '#':
                im.alpha_composite(CLOSED, (col * 12, row * 12))
            elif ch == 'F':
                im.alpha_composite(CLOSED, (col * 12, row * 12))
                im.alpha_composite(FLAG_STATIC, (col * 12, row * 12))
            else:
                im.alpha_composite(OPENED, (col * 12, row * 12))
                draw_digit(d, cx, cy, int(ch))

    for pos, tf in flag_triggers.items():
        age = f - tf
        if 0 <= age < 9:
            im.alpha_composite(FLAG_SHOW[age], (pos[0] * 12, pos[1] * 12))

    return im


def draw_pixel_circle(layer_draw, cx, cy, radius, color_rgba, thickness=1):
    r = int(round(radius))
    if r <= 0:
        return
    for t in range(thickness):
        rr = r - t
        if rr > 0:
            layer_draw.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=color_rgba)


# =============================================================================
# VARIANT A: Belfry Toll — Swinging Golden Bell (from Sonar.aseprite) + Double Sound Waves
# =============================================================================

def make_bell(swing=0):
    """24x24 golden medieval bell echoing Sonar.aseprite (swing: -1 left, 0 center, +1 right)."""
    img = Image.new('RGBA', (24, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Wooden yoke beam at top
    d.rectangle((7, 2, 16, 4), fill=A(12))
    d.line((8, 2, 15, 2), fill=A(14))
    # Bronze crown loop
    d.rectangle((10, 4, 13, 6), fill=A(21))
    d.point((11, 4), fill=A(23))
    # Bell body (flared silhouette)
    d.polygon([(9, 6), (14, 6), (17, 14), (19, 17), (4, 17), (6, 14)], fill=A(21))
    d.polygon([(10, 6), (13, 6), (15, 14), (17, 16), (6, 16), (8, 14)], fill=A(22))
    # Bright gold highlight stripe down left-center
    d.polygon([(9, 7), (11, 7), (10, 15), (7, 16)], fill=A(23))
    d.line((10, 7, 9, 13), fill=A(45))
    # Dark bronze hollow rim underneath + swinging clapper ball
    d.ellipse((5, 16, 18, 20), fill=A(18))
    d.arc((5, 16, 18, 20), 190, 350, fill=A(23))
    clap_x = 11 + swing * 3
    d.ellipse((clap_x - 1, 18, clap_x + 2, 21), fill=A(22))
    d.point((clap_x, 18), fill=A(45))
    bell = add_outline(img, INK)
    if swing != 0:
        bell = bell.rotate(-swing * 16, resample=Image.NEAREST, expand=True)
    return bell


BELL_L = make_bell(-1)
BELL_C = make_bell(0)
BELL_R = make_bell(1)


def render_variant_a(f):
    # Bell tolls at f=10 (wave 1) and f=18 (wave 2). Wave 1 expands at 1.9 px/frame from (CX, CY).
    wave1_start = 10
    speed = 1.85
    triggers = {}
    for pos in MINES:
        dist = hypot(cell_center(*pos)[0] - CX, cell_center(*pos)[1] - CY)
        triggers[pos] = wave1_start + int(round(dist / speed))

    im = render_board(f, triggers)

    # 1. Expanding crisp silvery-white acoustic sound rings (two tolls: f=10 & f=19)
    wave_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wave_layer)
    for w_start, max_r in [(10, 48), (19, 44)]:
        age = f - w_start
        if 0 <= age < 26:
            r = 4 + age * speed
            fade = max(0.0, 1.0 - age / 26.0)
            a_main = int(245 * fade)
            a_soft = int(130 * fade)
            draw_pixel_circle(wd, CX, CY, r, P[45] + (a_main,), thickness=1)
            draw_pixel_circle(wd, CX, CY, r - 2, P[43] + (a_soft,), thickness=1)
    im.alpha_composite(wave_layer)

    # 2. Swinging golden bell in center (f=2..44) with crisp side sound-wave arcs on toll beats!
    if 2 <= f <= 44:
        if f < 7:
            k = ease_out((f - 2) / 5.0)
            by = CY - 14 + k * 8
            bell = BELL_C
            alpha = int(255 * k)
        elif f <= 36:
            by = CY - 6
            # Swing left -> hit right -> swing left -> settle
            if f < 10:
                bell = BELL_L
            elif f < 16:
                bell = BELL_R
            elif f < 22:
                bell = BELL_L
            elif f < 28:
                bell = BELL_R
            else:
                bell = BELL_C
            alpha = 255
        else:
            k = (f - 36) / 8.0
            by = CY - 6 - k * 8
            bell = BELL_C
            alpha = int(255 * (1.0 - k))
        paste_center(im, bell, CX, by, alpha=alpha)

        # Iconic twin side sound arcs flanking the bell on toll hits (f=10..15, f=19..24)
        for toll_f in (10, 19):
            tage = f - toll_f
            if 0 <= tage < 6:
                d = ImageDraw.Draw(im)
                spread = 11 + tage * 2
                col = A(45 if tage < 3 else 43)
                d.arc((CX - spread - 4, by - 7, CX - spread + 4, by + 7), 125, 235, fill=col)
                d.arc((CX + spread - 4, by - 7, CX + spread + 4, by + 7), -55, 55, fill=col)

    # 3. Golden resonance echo on each discovered mine right as the sound wave reaches it!
    for pos, tf in triggers.items():
        age = f - tf
        mx, my = cell_center(*pos)
        if 0 <= age < len(RING_GOLD):
            paste_center(im, RING_GOLD[age].resize((30, 14), Image.NEAREST), mx, my + 1, alpha=230)
        if 0 <= age < len(HIT_GOLD):
            paste_center(im, HIT_GOLD[age].resize((20, 19), Image.NEAREST), mx, my - 2)

    return im


# =============================================================================
# VARIANT B: Radar Sweep — Rotating 360° Phosphor-Lime Tactical Radar Beam
# =============================================================================

def render_variant_b(f):
    # Sweeping beam starts at top (-90° = -pi/2) and sweeps clockwise 360° over f=8..44 (36 frames)
    sweep_start = 8
    sweep_dur = 36
    triggers = {}
    for pos in MINES:
        mx, my = cell_center(*pos)
        # Clockwise angle from -pi/2 (12 o'clock) in [0, 2*pi)
        ang = (atan2(my - CY, mx - CX) + pi / 2) % (2 * pi)
        triggers[pos] = sweep_start + int(round((ang / (2 * pi)) * sweep_dur))

    im = render_board(f, triggers)

    # 1. Tactical circular radar grid & rotating luminous phosphor-lime sweep sector (f=3..52)
    if 3 <= f <= 52:
        rad_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rad_layer)

        if f < 8:
            sc = ease_out((f - 3) / 5.0)
            grid_alpha = int(170 * sc)
        elif f <= 45:
            sc = 1.0
            grid_alpha = 170
        else:
            sc = 1.0
            grid_alpha = int(170 * (1.0 - (f - 45) / 7.0))

        max_r = int(round(40 * sc))
        # Subtle dark green tint disc + concentric tactical rings & crosshairs
        rd.ellipse((CX - max_r, CY - max_r, CX + max_r, CY + max_r), fill=P[6] + (grid_alpha // 3,))
        for frac in (0.45, 0.78, 1.0):
            rr = int(round(max_r * frac))
            draw_pixel_circle(rd, CX, CY, rr, P[8] + (grid_alpha,), thickness=1)
        rd.line((CX - max_r, CY, CX + max_r, CY), fill=P[7] + (grid_alpha // 2,))
        rd.line((CX, CY - max_r, CX, CY + max_r), fill=P[7] + (grid_alpha // 2,))

        # Rotating sweep wedge (trailing 45° fan behind the bright leading ray)
        if sweep_start <= f <= sweep_start + sweep_dur:
            u = (f - sweep_start) / sweep_dur
            lead_ang = -pi / 2 + u * 2 * pi
            # Draw soft trailing wedge rays
            for step in range(1, 14):
                a = lead_ang - step * 0.055
                col = P[10] if step < 4 else (P[9] if step < 8 else P[8])
                alp = max(15, int((1.0 - step / 14.0) * 155))
                ex = CX + int(round(cos(a) * max_r))
                ey = CY + int(round(sin(a) * max_r))
                rd.line((CX, CY, ex, ey), fill=col + (alp,))
            # Razor-bright leading beam
            ex = CX + int(round(cos(lead_ang) * max_r))
            ey = CY + int(round(sin(lead_ang) * max_r))
            rd.line((CX, CY, ex, ey), fill=P[11] + (255,))
            rd.point((CX, CY), fill=P[45] + (255,))
            rd.point((ex, ey), fill=P[45] + (255,))

        im.alpha_composite(rad_layer)

    # 2. Bright phosphor radar blip + locking reticle brackets when the beam crosses each mine!
    d = ImageDraw.Draw(im)
    for pos, tf in triggers.items():
        age = f - tf
        mx, my = cell_center(*pos)
        if 0 <= age < 14:
            pad = 7 if age < 3 else 5
            col = A(45 if age < 2 else (11 if age < 8 else 9))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    bx, by = mx + sx * pad, my + sy * pad
                    d.line((bx, by, bx - sx * 2, by), fill=col)
                    d.line((bx, by, bx, by - sy * 2), fill=col)
        if 0 <= age < len(HIT_LIME):
            paste_center(im, HIT_LIME[age].resize((20, 19), Image.NEAREST), mx, my)

    return im


# =============================================================================
# VARIANT C: Bat Echo — Night Scout Bat Emitting Directional Ultrasound Arcs & Receiving Echoes
# =============================================================================

def make_bat(wing_pose):
    """24x16 crisp pixel-art night scout bat (amethyst/indigo silhouette with ears and bright eyes)."""
    img = Image.new('RGBA', (24, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Fuzzy body + pointed ears
    d.ellipse((9, 5, 14, 11), fill=A(31))
    d.rectangle((10, 6, 13, 10), fill=A(32))
    d.polygon([(9, 5), (9, 2), (11, 5)], fill=A(31))
    d.polygon([(14, 5), (14, 2), (12, 5)], fill=A(31))
    # Glowing cyan/white eyes
    d.point((10, 7), fill=A(5))
    d.point((13, 7), fill=A(5))

    if wing_pose == 0:  # Wide spread wings
        d.polygon([(9, 6), (2, 3), (3, 10), (6, 9), (9, 10)], fill=A(31))
        d.line((3, 4, 8, 6), fill=A(34))
        d.polygon([(14, 6), (21, 3), (20, 10), (17, 9), (14, 10)], fill=A(31))
        d.line((15, 6, 20, 4), fill=A(34))
    else:  # Downbeat wings
        d.polygon([(9, 7), (3, 12), (6, 13), (9, 11)], fill=A(31))
        d.line((4, 11, 8, 8), fill=A(33))
        d.polygon([(14, 7), (20, 12), (17, 13), (14, 11)], fill=A(31))
        d.line((15, 8, 19, 11), fill=A(33))
    return add_outline(img, INK)


BATS = [make_bat(0), make_bat(1)]


def render_variant_c(f):
    # Bat swoops in (f=2..11), emits directional ultrasound pulses toward each mine (f=12..26),
    # echoes bounce back (f=20..36) & mines flag on hit, then bat departs upward (f=36..46).
    pulse_start = 12
    travel_frames = 11
    triggers = {}
    for i, pos in enumerate(MINES):
        triggers[pos] = pulse_start + i * 3 + travel_frames

    im = render_board(f, triggers)

    # 1. Directional ultrasound arcs flying from center bat to each mine + bright cyan return echo!
    arc_layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc_layer)
    for i, pos in enumerate(MINES):
        mx, my = cell_center(*pos)
        ang_deg = atan2(my - CY, mx - CX) * 180.0 / pi
        ps = pulse_start + i * 3
        # Outbound amethyst/pink ultrasound arcs (3 concentric chevrons travelling out)
        for wave_k in range(3):
            age = f - (ps + wave_k * 2)
            if 0 <= age <= travel_frames:
                u = age / travel_frames
                px = CX + (mx - CX) * u
                py = CY + (my - CY) * u
                r = 4 + int(u * 4)
                col = P[35] if wave_k == 0 else (P[34] if wave_k == 1 else P[5])
                alp = int(240 * (1.0 - 0.35 * u))
                ad.arc((px - r, py - r, px + r, py + r), ang_deg - 42, ang_deg + 42, fill=col + (alp,))

        # Return bright cyan echo arc bouncing back from mine toward bat!
        rage = f - triggers[pos]
        if 0 <= rage <= 9:
            u = rage / 9.0
            px = mx + (CX - mx) * u
            py = my + (CY - my) * u
            r = 5
            col = P[45] if rage < 3 else P[5]
            alp = int(230 * (1.0 - u))
            ad.arc((px - r, py - r, px + r, py + r), ang_deg + 138, ang_deg + 222, fill=col + (alp,))
    im.alpha_composite(arc_layer)

    # 2. Night scout bat swooping into center, hovering while pinging, then flying away!
    if 2 <= f <= 46:
        if f < 11:
            k = ease_out((f - 2) / 9.0)
            bx = CX - 22 * (1.0 - k)
            by = CY - 26 * (1.0 - k) - 4
            alpha = int(255 * min(1.0, k * 1.4))
        elif f <= 35:
            bx = CX
            by = CY - 4 + sin((f - 11) * 0.5) * 2.0
            alpha = 255
        else:
            k = (f - 35) / 11.0
            bx = CX + 28 * k
            by = CY - 4 - 30 * k
            alpha = int(255 * (1.0 - k))
        bat = BATS[(f // 3) % 2]
        paste_center(im, bat, bx, by, alpha=alpha)

    # 3. Sharp amethyst/cyan diamond lock + star burst on each mine when ultrasound hits!
    d = ImageDraw.Draw(im)
    for pos, tf in triggers.items():
        age = f - tf
        mx, my = cell_center(*pos)
        if 0 <= age < len(HIT_AMETHYST):
            paste_center(im, HIT_AMETHYST[age].resize((20, 19), Image.NEAREST), mx, my)
        if 0 <= age < 10:
            r = 6 - (age // 4)
            col = A(45 if age < 2 else (5 if age < 6 else 35))
            d.polygon([(mx, my - r), (mx + r, my), (mx, my + r), (mx - r, my)], outline=col)

    return im


# =============================================================================
# VARIANT D: Tuning Ripple — Vibrating Steel Tuning Fork + Cyan Wave & Crimson Counter-Echo
# =============================================================================

def make_tuning_fork(vib=0):
    """14x24 crisp steel tuning fork with vibrating prongs."""
    img = Image.new('RGBA', (14, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Stem & base knob
    d.rectangle((6, 14, 7, 22), fill=A(41))
    d.line((6, 14, 6, 22), fill=A(44))
    d.rectangle((5, 21, 8, 22), fill=A(43))
    # U-bend
    d.rectangle((3, 12, 10, 14), fill=A(42))
    d.line((4, 13, 9, 13), fill=A(44))
    # Left & right prongs (vibrate outward ±1 px)
    off = 1 if vib % 2 == 1 else 0
    d.rectangle((3 - off, 3, 4 - off, 12), fill=A(44))
    d.line((3 - off, 3, 3 - off, 12), fill=A(45))
    d.rectangle((9 + off, 3, 10 + off, 12), fill=A(42))
    d.line((9 + off, 3, 9 + off, 12), fill=A(45))
    return add_outline(img, INK)


FORK_STILL = make_tuning_fork(0)
FORK_VIB = make_tuning_fork(1)


def render_variant_d(f):
    wave_start = 10
    speed = 2.0
    triggers = {}
    for pos in MINES:
        dist = hypot(cell_center(*pos)[0] - CX, cell_center(*pos)[1] - CY)
        triggers[pos] = wave_start + int(round(dist / speed))

    im = render_board(f, triggers)

    # 1. Clean cyan acoustic ripple expanding rapidly from tuning fork (f=10..34)
    if wave_start <= f <= wave_start + 24:
        age = f - wave_start
        r = 3 + age * speed
        fade = max(0.0, 1.0 - age / 24.0)
        wl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wl)
        draw_pixel_circle(wd, CX, CY, r, P[5] + (int(245 * fade),), thickness=1)
        draw_pixel_circle(wd, CX, CY, r - 2, P[4] + (int(160 * fade),), thickness=1)
        draw_pixel_circle(wd, CX, CY, r - 4, P[3] + (int(80 * fade),), thickness=1)
        im.alpha_composite(wl)

    # 2. Vibrating steel tuning fork plunging into center (f=2..30)
    if 2 <= f <= 30:
        if f < 8:
            k = ease_out((f - 2) / 6.0)
            fy = CY - 18 + k * 11
            fork = FORK_STILL
            alpha = int(255 * k)
        elif f <= 23:
            fy = CY - 7
            fork = FORK_VIB if (f % 2 == 0) else FORK_STILL
            alpha = 255
        else:
            k = (f - 23) / 7.0
            fy = CY - 7 - k * 10
            fork = FORK_STILL
            alpha = int(255 * (1.0 - k))
        paste_center(im, fork, CX, fy, alpha=alpha)

    # 3. High-contrast crimson counter-echo ring & tightening ping on every detected mine!
    el = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ed = ImageDraw.Draw(el)
    for pos, tf in triggers.items():
        age = f - tf
        mx, my = cell_center(*pos)
        if 0 <= age < 14:
            # Expanding crisp crimson counter-ripple (wave interference!)
            rr = 3 + age * 1.4
            fade = max(0.0, 1.0 - age / 14.0)
            draw_pixel_circle(ed, mx, my, rr, P[28] + (int(240 * fade),), thickness=1)
            if age < 8:
                draw_pixel_circle(ed, mx, my, max(1, 8 - age), P[23] + (int(220 * (1 - age / 8.0)),), thickness=1)
        if 0 <= age < len(RING_CRIMSON):
            paste_center(im, RING_CRIMSON[age].resize((30, 14), Image.NEAREST), mx, my + 1, alpha=215)
    im.alpha_composite(el)

    return im


VARIANTS = [
    ('A_bell', render_variant_a),
    ('B_radar', render_variant_b),
    ('C_bat', render_variant_c),
    ('D_ripple', render_variant_d),
]

for folder, fn in VARIANTS:
    out_dir = Path(folder)
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob('*.png'):
        old.unlink()
    for f in range(FRAMES):
        fn(f).save(out_dir / f'{f:03d}.png')

print(f'Rendered {len(VARIANTS)} Sonar variants x {FRAMES} frames ({W}x{H})')
