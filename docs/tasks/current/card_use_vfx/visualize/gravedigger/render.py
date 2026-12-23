# /// script
# dependencies = ["pillow>=12.1"]
# ///
"""Render four distinct Gravedigger VFX direction studies on the real 12-PPU game backdrop."""
from math import sin, cos, pi, atan2, hypot
import os
import random
from pathlib import Path
from PIL import Image, ImageColor, ImageDraw

os.chdir(Path(__file__).parent)

COMMON = Path('../chain_reaction/parts')
TREB = Path('../trebuchet/parts')
HOUND = Path('../bloodhound/parts')
DOZER2 = Path('../erosion_dozer/round2/parts')
ZIP = Path('../zip_zap/parts')
PARTS = Path('parts')

# Apollo palette (46 colors from parts/apollo.txt)
P = [ImageColor.getrgb(c) for c in (COMMON / 'apollo.txt').read_text().split()]
A = lambda i, alpha=255: P[i] + (alpha,)

# Useful named Apollo ramps
# Blues/Cyans: 0..5 (#172038, #253a5e, #3c5e8b, #4f8fba, #73bed3, #a4dddb)
# Greens: 6..11 (#19332d, #25562e, #468232, #75a743, #a8ca58, #d0da91)
# Earth/Browns: 12..17 (#4d2b32, #7a4841, #ad7757, #c09473, #d7b594, #e7d5b3)
# Deep/Gold/Ochre: 18..23 (#341c27, #602c2c, #884b2b, #be772b, #de9e41, #e8c170)
# Reds/Plums: 24..29 (#241527, #411d31, #752438, #a53030, #cf573c, #da863e)
# Purples/Pinks: 30..35 (#1e1d39, #402751, #7a367b, #a23e8c, #c65197, #df84a5)
# Neutrals/Slate/White: 36..45 (#090a14, #10141f, #151d28, #202e37, #394a50, #577277, #819796, #a8b5b2, #c7cfcc, #ebede9)

INK = P[36]
DARK = P[37]
WHITE = P[45]

RAMP_EARTH = [36, 18, 12, 13, 14, 15, 16]
RAMP_DUST = [36, 13, 14, 15, 16, 17]
RAMP_STONE = [36, 38, 39, 40, 41, 42, 43]
RAMP_GOLD = [36, 20, 21, 22, 23, 45]
RAMP_NECRO = [36, 6, 7, 8, 9, 10, 11]
RAMP_GHOST = [36, 0, 1, 2, 3, 4, 5, 45]
RAMP_ARCANE = [36, 30, 31, 32, 33, 34, 35, 45]
RAMP_CYAN_ARCANE = [36, 31, 32, 3, 4, 5, 45]

FRAMES = 56
W, H = 184, 176
CROP_X, CROP_Y = 164, 112
CX, CY_PIT = 256 - CROP_X, 170 - CROP_Y        # (92, 58) center of dark pit
CY_GRAVE = 200 - CROP_Y                         # (92, 88) focal grave center above hand
HAND_DEST = (314 - CROP_X, 260 - CROP_Y)        # (150, 148) 5th hand slot on right of fan

# --- Load PixelLab VFX sheets with palette remapping ---

def load_vfx_frames(path, fw, fh, count, ramp, scale=2, step_x=None, step_y=None):
    src = Image.open(path).convert('RGB')
    sx = step_x if step_x is not None else (scale * fw + 6)
    sy = step_y if step_y is not None else (scale * fh + 20)
    cols = max(1, (src.width - 6 + 6) // sx)
    raw_frames = []
    for i in range(count):
        x = 6 + (i % cols) * sx
        y = 20 + (i // cols) * sy
        crop = src.crop((x, y, x + scale * fw, y + scale * fh)).resize((fw, fh), Image.NEAREST)
        raw_frames.append(crop)
    bg = {(30, 30, 40), (40, 40, 54), (14, 14, 18), (22, 22, 30), (35, 35, 47)}
    colors = sorted({c for f in raw_frames for c in f.get_flattened_data()} - bg, key=lambda c: c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114)
    if not colors:
        return [Image.new('RGBA', (fw, fh)) for _ in raw_frames]
    denom = max(1, len(colors) - 1)
    mapping = {c: P[ramp[round(i * (len(ramp) - 1) / denom)]] + (255,) for i, c in enumerate(colors)}
    out = []
    for f in raw_frames:
        img = Image.new('RGBA', (fw, fh))
        img.putdata([mapping.get(c, (0, 0, 0, 0)) for c in f.get_flattened_data()])
        out.append(img)
    return out


# Preload PixelLab VFX clips in distinct Apollo ramps
DEBRIS_EARTH = load_vfx_frames(TREB / 'debris_burst.png', 53, 43, 12, RAMP_EARTH)
DUST_EARTH = load_vfx_frames(DOZER2 / 'dust_kick.png', 52, 28, 8, RAMP_DUST)
LAND_DUST_EARTH = load_vfx_frames(DOZER2 / 'landing_dust.png', 53, 44, 10, RAMP_DUST)
LAND_DUST_STONE = load_vfx_frames(DOZER2 / 'landing_dust.png', 53, 44, 10, [36, 39, 40, 41, 42, 43])
DUST_STONE = load_vfx_frames(DOZER2 / 'dust_kick.png', 52, 28, 8, [36, 39, 40, 41, 42, 43])

CRACKS_NECRO = load_vfx_frames(TREB / 'ground_cracks.png', 91, 37, 10, RAMP_NECRO)
SMOKE_NECRO = load_vfx_frames(HOUND / 'smoke_puff.png', 47, 48, 10, [36, 6, 7, 8, 9, 10])
FLASH_NECRO = load_vfx_frames(HOUND / 'flash_burst.png', 48, 51, 7, [36, 7, 9, 10, 5, 45])

SIGIL_ARCANE = load_vfx_frames(TREB / 'square_sigil.png', 74, 36, 16, RAMP_ARCANE)
ORB_ARCANE = load_vfx_frames(ZIP / 'magic_orb.png', 54, 25, 8, RAMP_ARCANE)
ORB_CYAN = load_vfx_frames(ZIP / 'magic_orb.png', 54, 25, 8, RAMP_GHOST)
FLASH_ARCANE = load_vfx_frames(ZIP / 'flash_burst.png', 48, 51, 7, RAMP_CYAN_ARCANE)
SMOKE_ARCANE = load_vfx_frames(HOUND / 'smoke_puff.png', 47, 48, 10, [36, 30, 31, 32, 34, 35])
STARS_ARCANE = load_vfx_frames(ZIP / 'star_burst.png', 65, 80, 12, RAMP_CYAN_ARCANE, scale=2, step_x=136, step_y=181)
STARS_GOLD = load_vfx_frames(ZIP / 'star_burst.png', 65, 80, 12, RAMP_GOLD, scale=2, step_x=136, step_y=181)
FLASH_GOLD = load_vfx_frames(ZIP / 'flash_burst.png', 48, 51, 7, RAMP_GOLD)


# --- Build real 512x288 backdrop (4 cards in hand + empty dark center pit) ---

def build_backdrop():
    cached = PARTS / 'backdrop_crop.png'
    if cached.exists():
        return Image.open(cached).convert('RGBA')
    fl = Image.open('/home/nndd/.gemini/antigravity/brain/a24d8a71-e289-474e-95c2-0aa2c9ad7f02/scratch/gd_ref/frame_local.png').resize((512, 288), Image.NEAREST).convert('RGBA')
    cl = Image.open(PARTS / 'backdrop_512.png').convert('RGBA')
    clean_pit = cl.crop((224, 126, 288, 218))
    fl.paste(clean_pit, (224, 126))
    crop = fl.crop((CROP_X, CROP_Y, CROP_X + W, CROP_Y + H))
    crop.save(cached)
    return crop

BACKDROP = build_backdrop()


# --- Build real miniature game cards from Game_Cards.aseprite + card icons ---

def build_card_sprite(icon_path, cost_digit, tint_text=P[18]):
    sheet = Image.open(PARTS / 'game_cards_sheet.png').convert('RGBA')
    frame = sheet.crop((51, 456, 93, 504))  # 42x48 (card body at x=3..38, y=0..48)
    icon_src = Image.open(icon_path).convert('RGBA')
    icon = icon_src.crop((16, 10, 48, 31))  # 32x21
    card = Image.new('RGBA', (42, 48), (0, 0, 0, 0))
    # Fill art window background first, then paste icon, then paste frame on top
    d = ImageDraw.Draw(card)
    d.rectangle((5, 2, 36, 23), fill=P[37] + (255,))
    card.alpha_composite(icon, (5, 2))
    card.alpha_composite(frame, (0, 0))
    # Tiny crisp pixel lines for title & rules text inside parchment box
    d = ImageDraw.Draw(card)
    for tx in range(7, 34, 2):
        if tx not in (17, 27):
            d.point((tx, 26), fill=P[17] + (255,))
            d.point((tx, 27), fill=P[16] + (255,))
    for row_y, span in [(32, (8, 33)), (36, (9, 31)), (40, (11, 29))]:
        for tx in range(span[0], span[1], 2):
            if (tx + row_y) % 5 != 0:
                d.point((tx, row_y), fill=tint_text + (255,))
                d.point((tx, row_y + 1), fill=P[12] + (255,))
    # Tiny cost digit in top-right badge (around x=31..35, y=2..7)
    digits = {
        '1': ['010', '110', '010', '010', '111'],
        '2': ['111', '001', '111', '100', '111'],
        '3': ['111', '001', '111', '001', '111'],
    }
    pat = digits[cost_digit]
    for ry, row in enumerate(pat):
        for rx, ch in enumerate(row):
            if ch == '1':
                d.point((33 + rx, 3 + ry), fill=P[4] + (255,))
    return card

CARD_GRAVEDIGGER = build_card_sprite(PARTS / 'gravedigger_icon.png', '1')
CARD_RECOVERED = build_card_sprite(PARTS / 'trebuchet_icon.png', '3')


# --- Pixel-art drawing helpers ---

def paste_center(dst, src, cx, cy, alpha=255):
    if src is None or alpha <= 0:
        return
    img = src
    if alpha < 255:
        img = src.copy()
        r, g, b, a = img.split()
        a = a.point(lambda v: (v * alpha) // 255)
        img = Image.merge('RGBA', (r, g, b, a))
    x = int(round(cx - img.width / 2))
    y = int(round(cy - img.height / 2))
    dst.alpha_composite(img, (x, y))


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


def tint_silhouette(img, color, alpha=255):
    w, h = img.size
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    px = img.load()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y][3] > 0:
                opx[x, y] = color + (alpha,)
    return out


def crop_vertical_reveal(img, visible_frac, from_bottom=False):
    """Clip card cleanly as if emerging from ground/pit/rift."""
    if visible_frac <= 0:
        return None
    if visible_frac >= 1:
        return img
    h = img.height
    vis = max(1, int(round(h * visible_frac)))
    out = Image.new('RGBA', img.size, (0, 0, 0, 0))
    if from_bottom:
        sub = img.crop((0, h - vis, img.width, h))
        out.paste(sub, (0, h - vis))
    else:
        sub = img.crop((0, 0, img.width, vis))
        out.paste(sub, (0, 0))
    return out


def transform_card(card, scale=1.0, angle=0.0):
    w = max(4, int(round(card.width * scale)))
    h = max(4, int(round(card.height * scale)))
    scaled = card.resize((w, h), Image.NEAREST)
    if abs(angle) > 0.5:
        scaled = scaled.rotate(angle, resample=Image.NEAREST, expand=True)
    return scaled


def draw_plus_one(dst, cx, cy, age, max_age=14):
    """Crisp pixel '+1' cue matching game hand-gain feedback."""
    if age < 0 or age >= max_age:
        return
    t = age / max_age
    y = int(round(cy - t * 14))
    alpha = 255 if t < 0.7 else int(255 * (1 - (t - 0.7) / 0.3))
    glyph = [
        "...........",
        "..#....##..",
        "..#...###..",
        "#####..##..",
        "..#....##..",
        "..#....##..",
        "......####.",
        "...........",
    ]
    img = Image.new('RGBA', (13, 10), (0, 0, 0, 0))
    px = img.load()
    for gy, row in enumerate(glyph):
        for gx, ch in enumerate(row):
            if ch == '#':
                px[gx + 1, gy + 1] = P[10] + (255,)
    # Highlight top pixels
    for gy in range(2, 4):
        for gx in range(1, 12):
            if px[gx, gy][3] > 0:
                px[gx, gy] = P[11] + (255,)
    img = add_outline(img, INK)
    paste_center(dst, img, cx, y, alpha)


def draw_sparkle(d, x, y, size, core_col, edge_col):
    x, y = int(round(x)), int(round(y))
    if size <= 0:
        return
    d.point((x, y), fill=core_col + (255,))
    for k in range(1, size + 1):
        c = core_col if k == 1 and size > 1 else edge_col
        d.point((x - k, y), fill=c + (255,))
        d.point((x + k, y), fill=c + (255,))
        d.point((x, y - k), fill=c + (255,))
        d.point((x, y + k), fill=c + (255,))


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def draw_played_gravedigger(canvas, f):
    """Draw the played Gravedigger card resting at the upper table slot, receding softly during VFX."""
    # Slight landing settle on f=0..4, then stays quietly behind/above the grave
    if f < 4:
        sc = 1.05 - 0.13 * (f / 4)
        y = CY_PIT - 6 - int((1 - f / 4) * 3)
    else:
        sc = 0.92
        y = CY_PIT - 10
    card = transform_card(CARD_GRAVEDIGGER, scale=sc, angle=3.0)
    # Brief white confirm pulse on f=1..2
    if f in (1, 2):
        glow = add_outline(card, P[11])
        paste_center(canvas, glow, CX, y)
    else:
        # Slightly dim when VFX takes center stage so focus stays razor-sharp on the grave
        alpha = 255 if f < 6 or f > 48 else 165
        paste_center(canvas, card, CX, y, alpha=alpha)


def draw_card_flight_to_hand(canvas, f, start_f, end_f, start_pos, card_img=None, trail_cols=None):
    """Shared arc from grave apex down into the 5th slot of the player's hand."""
    if f < start_f:
        return
    if card_img is None:
        card_img = CARD_RECOVERED
    if f >= end_f:
        # Settled in hand as 5th card on right edge of fan
        landed = transform_card(card_img, scale=0.92, angle=-13.0)
        paste_center(canvas, landed, HAND_DEST[0], HAND_DEST[1])
        draw_plus_one(canvas, HAND_DEST[0] - 4, HAND_DEST[1] - 25, f - end_f)
        return
    t = (f - start_f) / (end_f - start_f)
    et = ease_in_out(t)
    sx, sy = start_pos
    dx, dy = HAND_DEST
    # Gentle outward arc
    x = sx + (dx - sx) * et + sin(t * pi) * 10
    y = sy + (dy - sy) * et - sin(t * pi) * 12
    angle = -13.0 * et + sin(t * pi) * 7.0
    sc = 1.0 - 0.08 * et
    if trail_cols:
        d = ImageDraw.Draw(canvas)
        for k in range(1, 5):
            pt = max(0.0, t - k * 0.06)
            pet = ease_in_out(pt)
            px = sx + (dx - sx) * pet + sin(pt * pi) * 10
            py = sy + (dy - sy) * pet - sin(pt * pi) * 12
            col = trail_cols[min(k - 1, len(trail_cols) - 1)]
            sz = 2 if k <= 2 else 1
            draw_sparkle(d, px + ((k * 7) % 9 - 4), py + ((k * 5) % 7 - 3), sz, col, col)
    c = transform_card(card_img, scale=sc, angle=angle)
    paste_center(canvas, c, x, y)


# =============================================================================
# VARIANT A: Fresh Mound — Tombstone + Shovel Excavation + Earth Clods
# =============================================================================

def make_tombstone():
    """22x26 crisp pixel-art gravestone with engraved cross and moss."""
    img = Image.new('RGBA', (22, 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Stone silhouette (rounded arch top)
    d.rectangle((4, 6, 17, 24), fill=A(40))
    d.rectangle((5, 4, 16, 6), fill=A(40))
    d.rectangle((7, 3, 14, 4), fill=A(40))
    # Lit left/top bevel
    d.line((5, 5, 15, 5), fill=A(42))
    d.line((7, 4, 14, 4), fill=A(43))
    d.line((5, 6, 5, 23), fill=A(41))
    d.rectangle((6, 6, 14, 22), fill=A(41))
    # Shadow right edge & crack
    d.rectangle((15, 6, 17, 24), fill=A(39))
    d.line((14, 12, 16, 14), fill=A(38))
    d.line((6, 19, 8, 21), fill=A(39))
    # Engraved dark cross
    d.rectangle((10, 8, 11, 17), fill=A(38))
    d.rectangle((8, 10, 13, 11), fill=A(38))
    # Highlight bottom/right of engraving
    d.line((12, 9, 12, 17), fill=A(42))
    d.line((9, 12, 13, 12), fill=A(42))
    # Subtle moss accents on top-left corner
    for mx, my, mc in [(5, 5, 7), (6, 4, 8), (7, 5, 7), (15, 20, 7), (16, 21, 6)]:
        d.point((mx, my), fill=A(mc))
    return add_outline(img, INK)


def make_mound(trench_open=0.0):
    """62x24 pixel-art fresh dirt mound with optional central dug-out trench."""
    img = Image.new('RGBA', (62, 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Layered hill profile
    for x in range(3, 59):
        nx = (x - 31) / 27.0
        if abs(nx) > 1:
            continue
        hill_h = int(round((1 - nx * nx) * 14 + sin(x * 0.45) * 1.2))
        top_y = 22 - hill_h
        for y in range(top_y, 22):
            depth = y - top_y
            # Pixel-art banding & clod texture
            hsh = (x * 19 + y * 31) % 11
            if depth == 0:
                col = 15 if nx < 0.25 else 14
            elif depth <= 2:
                col = 14 if hsh > 2 else 15
            elif depth <= 6:
                col = 13 if hsh > 3 else 14
            elif depth <= 10:
                col = 12 if hsh > 2 else 13
            else:
                col = 18 if hsh > 3 else 12
            d.point((x, y), fill=A(col))
    # Base shadow
    d.rectangle((5, 21, 56, 22), fill=A(18))
    # Dug-out dark trench in the middle
    if trench_open > 0.05:
        tw = int(round(18 * trench_open))
        th = int(round(7 * trench_open))
        d.ellipse((31 - tw, 12 - th // 2, 31 + tw, 14 + th), fill=A(36))
        d.arc((31 - tw, 12 - th // 2, 31 + tw, 14 + th), 190, 350, fill=A(12))
        d.arc((31 - tw, 13 - th // 2, 31 + tw, 15 + th), 10, 170, fill=A(15))
    return add_outline(img, INK)


def make_shovel():
    """Crisp pixel-art vertical shovel (16x38) ready for rotation."""
    img = Image.new('RGBA', (16, 38), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # D-grip top handle
    d.rectangle((5, 2, 10, 3), fill=A(14))
    d.rectangle((4, 3, 5, 6), fill=A(13))
    d.rectangle((10, 3, 11, 6), fill=A(13))
    d.rectangle((5, 6, 10, 7), fill=A(14))
    # Wooden shaft
    d.rectangle((7, 7, 8, 22), fill=A(13))
    d.line((7, 7, 7, 22), fill=A(15))
    # Metal collar
    d.rectangle((6, 21, 9, 24), fill=A(41))
    d.line((6, 21, 6, 24), fill=A(43))
    # Steel spade blade (tapered tip)
    d.rectangle((4, 24, 11, 31), fill=A(41))
    d.rectangle((5, 24, 9, 30), fill=A(43))
    d.line((5, 25, 5, 31), fill=A(44))
    d.line((10, 25, 11, 31), fill=A(40))
    d.rectangle((5, 32, 10, 33), fill=A(42))
    d.rectangle((6, 34, 9, 35), fill=A(44))
    d.rectangle((7, 36, 8, 36), fill=A(45))
    return add_outline(img, INK)


TOMBSTONE = make_tombstone()
SHOVEL = make_shovel()


def render_variant_a(f):
    canvas = BACKDROP.copy()
    draw_played_gravedigger(canvas, f)

    # Mound rise/sink factor
    if f < 4:
        mound_t = 0.0
    elif f < 11:
        mound_t = ease_out((f - 4) / 7)
    elif f < 42:
        mound_t = 1.0
    elif f < 49:
        mound_t = 1.0 - ease_in_out((f - 42) / 7)
    else:
        mound_t = 0.0

    trench = 0.0
    if 15 <= f < 22:
        trench = 0.55 * ease_out((f - 15) / 4)
    elif 22 <= f < 44:
        trench = 0.55 + 0.45 * ease_out((f - 22) / 5)
    elif 44 <= f < 52:
        trench = max(0.0, 1.0 - (f - 44) / 6)

    # Subtle rumble during digs
    shake_x = 1 if f in (14, 22) else (-1 if f in (15, 23) else 0)

    # 1. Tombstone behind mound (tilted left)
    if mound_t > 0.05:
        ts = TOMBSTONE.rotate(8, resample=Image.NEAREST, expand=True)
        ts_vis = crop_vertical_reveal(ts, mound_t)
        ts_y = CY_GRAVE + 4 - int(mound_t * 15)
        paste_center(canvas, ts_vis, CX - 18 + shake_x, ts_y)

    # 2. Back half of mound
    if mound_t > 0.05:
        mound = make_mound(trench)
        m_vis = crop_vertical_reveal(mound, mound_t)
        m_y = CY_GRAVE + 14 - int(mound_t * 8)
        paste_center(canvas, m_vis, CX + shake_x, m_y)

    # 3. Animated Shovel (two punchy digs: f=10..19, f=19..27)
    if 10 <= f <= 27:
        if f <= 18:
            # Dig 1
            lt = (f - 10) / 8.0
            if lt < 0.45:  # plunge down
                k = ease_out(lt / 0.45)
                sx = CX + 20 - k * 14
                sy = CY_GRAVE - 24 + k * 20
                ang = 28 - k * 12
            else:  # scoop heave right
                k = ease_out((lt - 0.45) / 0.55)
                sx = CX + 6 + k * 14
                sy = CY_GRAVE - 4 - sin(k * pi) * 14
                ang = 16 + k * 42
        else:
            # Dig 2 (deeper & bigger fling!)
            lt = (f - 19) / 8.0
            if lt < 0.35:
                k = ease_out(lt / 0.35)
                sx = CX + 18 - k * 16
                sy = CY_GRAVE - 22 + k * 21
                ang = 22 - k * 10
            else:
                k = ease_out((lt - 0.35) / 0.65)
                sx = CX + 2 + k * 22
                sy = CY_GRAVE - 1 - sin(k * pi) * 18 - k * 10
                ang = 12 + k * 58
        sh = SHOVEL.rotate(ang, resample=Image.NEAREST, expand=True)
        sh_alpha = 255 if f < 25 else int(255 * (1 - (f - 25) / 3.0))
        paste_center(canvas, sh, sx, sy, alpha=sh_alpha)

    # 4. Recovered card popping out of the dug trench (f=24..36), then flying to hand (f=36..47)
    if 24 <= f < 36:
        t = (f - 24) / 12.0
        if t < 0.45:
            # Erupting up from trench
            k = ease_out(t / 0.45)
            cy_card = CY_GRAVE + 8 - k * 34
            vis = min(1.0, 0.25 + k * 0.9)
            c_img = crop_vertical_reveal(CARD_RECOVERED, vis)
            c_img = transform_card(c_img, scale=0.95 + 0.08 * k, angle=-6 * (1 - k))
            paste_center(canvas, c_img, CX, cy_card)
        else:
            # Quick shake at apex to shed dirt crumbs!
            k = (t - 0.45) / 0.55
            wiggle = sin(k * pi * 3.0) * 6.0 * (1 - k * 0.5)
            cy_card = CY_GRAVE - 26 - sin(k * pi) * 4
            c_img = transform_card(CARD_RECOVERED, scale=1.03, angle=wiggle)
            paste_center(canvas, c_img, CX, cy_card)
            # Shedding dirt flecks off the card
            d = ImageDraw.Draw(canvas)
            rng = random.Random(401)
            for _ in range(10):
                ox = rng.randint(-16, 16)
                oy = rng.randint(-18, 12)
                vx = rng.uniform(-1.5, 1.5)
                vy = rng.uniform(-0.8, 1.2)
                age = (f - 29)
                if age >= 0:
                    px = CX + ox + vx * age * 2.2
                    py = cy_card + oy + vy * age * 1.8 + 0.35 * age * age
                    col = rng.choice([12, 13, 14, 15])
                    d.rectangle((int(px), int(py), int(px) + 1, int(py) + 1), fill=A(col))
    elif f >= 36:
        draw_card_flight_to_hand(canvas, f, 36, 47, (CX, CY_GRAVE - 26), trail_cols=[P[15], P[14], P[13], P[12]])

    # 5. Front lip of mound so rising card emerges from INSIDE the trench
    if mound_t > 0.05 and 24 <= f < 30:
        mound_lip = make_mound(0.0).crop((0, 14, 62, 24))
        paste_center(canvas, mound_lip, CX + shake_x, CY_GRAVE + 14)

    # 6. PixelLab earth debris bursts on digs & card eruption (anchored at mound rim so card stays legible)
    for start_d, ox, oy in [(14, 4, -4), (22, -2, -4), (25, 0, 5)]:
        idx = f - start_d
        if 0 <= idx < len(DEBRIS_EARTH):
            paste_center(canvas, DEBRIS_EARTH[idx], CX + ox, CY_GRAVE + oy)

    # 7. Dust kicks on mound arrival & settling
    for start_k, ox, oy in [(6, 0, 8), (15, 6, 4), (45, 0, 8)]:
        idx = f - start_k
        if 0 <= idx < len(DUST_EARTH):
            paste_center(canvas, DUST_EARTH[idx], CX + ox, CY_GRAVE + oy)
    if 46 <= f < 46 + len(LAND_DUST_EARTH):
        paste_center(canvas, LAND_DUST_EARTH[f - 46], CX, CY_GRAVE + 6)

    return canvas


# =============================================================================
# VARIANT B: Undead Reach — Glowing Fissure + Iconic Ghostly Cyan Hand
# =============================================================================

def make_ghost_hand(pose='reach'):
    """
    Crisp pixel-art ghostly cyan skeletal hand echoing Gravedigger.aseprite icon!
    40x36 sprite. Poses: 'reach' (splayed fingers), 'grip' (fingers curled around card edge),
    'open' (wide triumphant release), 'fist' (clenched pulling back down).
    """
    img = Image.new('RGBA', (40, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Wrist / forearm (bottom center)
    d.rectangle((16, 22, 23, 34), fill=A(3))
    d.rectangle((17, 22, 20, 34), fill=A(4))
    d.line((17, 22, 17, 34), fill=A(5))
    d.line((22, 22, 23, 34), fill=A(2))
    # Wrist bone notch
    d.point((19, 27), fill=A(2))
    d.point((20, 29), fill=A(2))

    # Palm
    d.polygon([(12, 16), (27, 15), (26, 24), (14, 24)], fill=A(3))
    d.polygon([(13, 17), (24, 16), (22, 23), (15, 23)], fill=A(4))
    d.polygon([(14, 17), (20, 17), (19, 21), (15, 21)], fill=A(5))
    # Knuckle shadows
    for kx in (14, 18, 22, 25):
        d.point((kx, 17), fill=A(2))

    if pose == 'reach':
        # Splayed reaching fingers (thumb left, 4 bony fingers up-right)
        # Thumb
        d.polygon([(12, 19), (6, 13), (8, 11), (14, 16)], fill=A(4))
        d.line((7, 13, 12, 17), fill=A(5))
        d.point((7, 12), fill=A(45))
        # Index, middle, ring, pinky
        fingers = [
            [(13, 16), (11, 7), (13, 6), (15, 15)],
            [(17, 15), (17, 5), (19, 5), (20, 15)],
            [(21, 15), (23, 6), (25, 7), (24, 15)],
            [(25, 16), (29, 10), (31, 11), (27, 18)],
        ]
        for poly in fingers:
            d.polygon(poly, fill=A(3))
            # Bone highlight along left side + bright tip
            d.line((poly[0][0], poly[0][1] - 1, poly[1][0], poly[1][1]), fill=A(5))
            d.point(poly[1], fill=A(45))
            # Joint dot
            mx = (poly[0][0] + poly[1][0]) // 2
            my = (poly[0][1] + poly[1][1]) // 2
            d.point((mx + 1, my), fill=A(2))
    elif pose == 'grip':
        # Thumb hooking left edge, 4 fingers curled tightly forward clutching the card!
        # Thumb across front-left
        d.polygon([(11, 20), (6, 15), (8, 13), (14, 16)], fill=A(4))
        d.line((7, 15, 12, 17), fill=A(5))
        # Curled finger tips gripping forward
        for fx, fy, fh in [(13, 12, 5), (17, 11, 6), (21, 11, 6), (25, 13, 5)]:
            d.rectangle((fx, fy, fx + 2, fy + fh), fill=A(3))
            d.rectangle((fx, fy, fx + 1, fy + fh - 1), fill=A(4))
            d.point((fx, fy), fill=A(45))
            d.point((fx + 1, fy), fill=A(5))
            d.point((fx + 2, fy + 2), fill=A(2))
    elif pose == 'open':
        # Wide triumphant release (fingers arched outward!)
        d.polygon([(12, 20), (4, 15), (6, 12), (14, 17)], fill=A(4))
        d.point((5, 13), fill=A(45))
        fingers = [
            [(13, 16), (8, 8), (10, 7), (15, 15)],
            [(17, 15), (15, 5), (18, 5), (20, 15)],
            [(21, 15), (24, 5), (26, 6), (24, 15)],
            [(25, 16), (32, 9), (33, 11), (27, 19)],
        ]
        for poly in fingers:
            d.polygon(poly, fill=A(4))
            d.line((poly[0][0], poly[0][1] - 1, poly[1][0], poly[1][1]), fill=A(5))
            d.point(poly[1], fill=A(45))
    elif pose == 'fist':
        # Curled fist retracting back down
        d.rectangle((12, 13, 27, 23), fill=A(3))
        d.rectangle((13, 14, 24, 21), fill=A(4))
        for fx in (14, 17, 20, 23):
            d.line((fx, 14, fx, 19), fill=A(2))
            d.point((fx + 1, 14), fill=A(5))
        d.rectangle((11, 17, 17, 20), fill=A(5))

    return add_outline(img, P[0])


HAND_REACH = make_ghost_hand('reach')
HAND_GRIP = make_ghost_hand('grip')
HAND_OPEN = make_ghost_hand('open')
HAND_FIST = make_ghost_hand('fist')


def render_variant_b(f):
    canvas = BACKDROP.copy()
    draw_played_gravedigger(canvas, f)

    # 1. Necromantic glowing ground crack tears open (f=2..50)
    if 2 <= f <= 50:
        if f < 8:
            c_idx = min(4, (f - 2))
        elif f < 44:
            c_idx = 4 + (f % 3)
        else:
            c_idx = min(9, 7 + (f - 44) // 2)
        crack = CRACKS_NECRO[c_idx].resize((68, 28), Image.NEAREST)
        paste_center(canvas, crack, CX, CY_GRAVE + 10)
        # Organic jagged chasm maw in center of crack while wide open
        if 7 <= f <= 45:
            d = ImageDraw.Draw(canvas)
            open_k = 1.0 if 10 <= f <= 42 else (min(1.0, (f - 7) / 3.0) if f < 10 else max(0.0, (45 - f) / 3.0))
            pts = [
                (-20, 0), (-14, -3), (-7, -5), (1, -4), (9, -5), (16, -2),
                (21, 1), (15, 4), (7, 5), (-2, 6), (-11, 4), (-17, 3),
            ]
            poly = [(int(round(CX + px * open_k)), int(round(CY_GRAVE + 10 + py * open_k))) for px, py in pts]
            d.polygon(poly, fill=A(36), outline=A(9))
            inner = [(int(round(CX + px * open_k * 0.72)), int(round(CY_GRAVE + 10 + py * open_k * 0.65))) for px, py in pts]
            d.polygon(inner, fill=A(36), outline=A(7))

    # 2. Spectral necro mist billowing from the rift
    for sm_start, ox, oy in [(5, -10, 4), (9, 10, 2), (17, 0, 2), (37, 0, 6)]:
        idx = f - sm_start
        if 0 <= idx < len(SMOKE_NECRO):
            paste_center(canvas, SMOKE_NECRO[idx], CX + ox, CY_GRAVE + oy, alpha=210)

    # 3. Phase 1: Ghostly hand lunges out & reaches down to grab (f=7..17)
    if 7 <= f < 17:
        if f < 12:
            k = ease_out((f - 7) / 5.0)
            hy = CY_GRAVE + 14 - k * 24
            vis = min(1.0, 0.25 + k * 0.85)
            h_img = crop_vertical_reveal(HAND_REACH, vis)
            paste_center(canvas, h_img, CX, hy)
        else:
            # Dives back slightly into rift to snatch the card
            k = ease_in_out((f - 12) / 5.0)
            hy = CY_GRAVE - 10 + k * 22
            vis = max(0.35, 1.0 - k * 0.55)
            h_img = crop_vertical_reveal(HAND_REACH, vis)
            paste_center(canvas, h_img, CX, hy)

    # Release flash burst BEHIND released card & open hand so fingers stay crisp and readable (f=28..34)
    if 28 <= f < 28 + len(FLASH_NECRO):
        paste_center(canvas, FLASH_NECRO[f - 28], CX, CY_GRAVE - 26, alpha=210)

    # 4. Phase 2: Hand rises carrying the glowing green-rimmed recovered card! (f=17..33)
    if 17 <= f < 33:
        if f < 28:
            k = ease_out((f - 17) / 11.0)
            tremor = 1 if f in (19, 22, 25) else (-1 if f in (20, 23) else 0)
            hy = CY_GRAVE + 12 - k * 28
            cy_card = hy - 18
            vis_card = min(1.0, 0.2 + k * 1.1)
            # Recovered card with iconic lime-green ghostly rim!
            c_img = crop_vertical_reveal(CARD_RECOVERED, vis_card)
            c_img = add_outline(c_img, P[10] if f % 2 == 0 else P[11])
            c_img = transform_card(c_img, scale=0.98, angle=-4.0 + k * 4.0)
            paste_center(canvas, c_img, CX + tremor, cy_card)
            # Hand palm behind + curled gripping fingers OVER card bottom!
            vis_h = min(1.0, 0.35 + k * 0.75)
            h_img = crop_vertical_reveal(HAND_GRIP, vis_h)
            paste_center(canvas, h_img, CX + tremor, hy)
        else:
            # Release moment (f=28..32): fingers splay open, card floats free & flash bursts behind!
            k = (f - 28) / 5.0
            hy = CY_GRAVE - 16 + k * 4
            cy_card = CY_GRAVE - 34 - sin(k * pi) * 6
            c_img = add_outline(CARD_RECOVERED, P[11]) if f < 31 else CARD_RECOVERED
            paste_center(canvas, c_img, CX, cy_card)
            paste_center(canvas, HAND_OPEN, CX, hy)

    # 5. Recovered card flies down into player's hand (f=33..45)
    if f >= 33:
        draw_card_flight_to_hand(canvas, f, 33, 45, (CX, CY_GRAVE - 34), trail_cols=[P[11], P[10], P[5], P[4]])

    # 6. Ghostly hand clenches into a fist and snaps back into the fissure (f=33..44)
    if 33 <= f <= 44:
        k = ease_in_out((f - 33) / 11.0)
        hy = CY_GRAVE - 12 + k * 28
        vis = max(0.0, 1.0 - k * 1.05)
        h_img = crop_vertical_reveal(HAND_FIST, vis)
        paste_center(canvas, h_img, CX, hy)

    # 7. Rising eerie lime/cyan soul sparks around the fissure (f=8..44)
    if 8 <= f <= 44:
        d = ImageDraw.Draw(canvas)
        for i in range(8):
            age = (f - 8 + i * 5) % 18
            px = CX + sin(i * 1.9 + age * 0.2) * (12 + (i % 3) * 8)
            py = CY_GRAVE + 10 - age * 2.6
            col = P[11] if i % 2 == 0 else P[5]
            edge = P[9] if i % 2 == 0 else P[3]
            sz = 2 if 4 <= age <= 10 else 1
            draw_sparkle(d, px, py, sz, col, edge)

    return canvas


# =============================================================================
# VARIANT C: Soul Lantern — Spinning Arcane Sigil + 3 Wisps Flying from Stash
# =============================================================================

def render_variant_c(f):
    canvas = BACKDROP.copy()
    draw_played_gravedigger(canvas, f)

    # 1. Spinning amethyst arcane sigil at grave focal center (f=2..50)
    if 2 <= f <= 50:
        sig = SIGIL_ARCANE[f % len(SIGIL_ARCANE)]
        if f < 9:
            sc = ease_out((f - 2) / 7.0)
        elif f < 42:
            sc = 1.0 + 0.04 * sin(f * 0.5)
        else:
            sc = max(0.05, 1.0 - ease_in_out((f - 42) / 8.0))
        sw = max(4, int(round(68 * sc)))
        sh = max(4, int(round(30 * sc)))
        sig_s = sig.resize((sw, sh), Image.NEAREST)
        paste_center(canvas, sig_s, CX, CY_GRAVE + 8, alpha=235)

    # 2. Three glowing wisps streaking in FROM BOTTOM-LEFT (Stash_Own direction!) and spiraling in (f=5..26)
    wisp_defs = [
        (5, (-8, H - 36), ORB_ARCANE, [P[35], P[34], P[32]], 0.0),
        (8, (-12, H - 14), ORB_CYAN, [P[45], P[5], P[4]], 2.1),
        (11, (6, H + 6), ORB_ARCANE, [P[35], P[34], P[33]], 4.2),
    ]
    d = ImageDraw.Draw(canvas)
    for w_start, (sx, sy), orb_frames, trail_c, phase in wisp_defs:
        w_end = 26
        if w_start <= f <= w_end:
            t = (f - w_start) / (w_end - w_start)
            # First half: swoop from bottom-left stash edge to orbit; second half: spiral tightly into center!
            def wisp_pos(u):
                eu = ease_in_out(u)
                # Spiral radius shrinks to 0 at u=1
                rad = 28 * sin(u * pi) * (1.0 - 0.55 * u)
                ang = phase + u * pi * 2.8
                bx = sx + (CX - sx) * eu
                by = sy + ((CY_GRAVE - 16) - sy) * eu - sin(u * pi) * 18
                return bx + cos(ang) * rad, by + sin(ang) * rad * 0.55

            # Glowing dotted pixel ribbon trail
            for k in range(1, 10):
                ut = max(0.0, t - k * 0.032)
                tx, ty = wisp_pos(ut)
                col = trail_c[min(k // 3, len(trail_c) - 1)]
                if k <= 3:
                    d.rectangle((int(tx) - 1, int(ty) - 1, int(tx) + 1, int(ty) + 1), fill=col + (255,))
                else:
                    d.point((int(tx), int(ty)), fill=col + (255,))

            wx, wy = wisp_pos(t)
            prev_x, prev_y = wisp_pos(max(0.0, t - 0.04))
            ang_deg = -atan2(wy - prev_y, wx - prev_x) * 180.0 / pi
            orb = orb_frames[f % len(orb_frames)].resize((28, 13), Image.NEAREST)
            orb_r = orb.rotate(ang_deg, resample=Image.NEAREST, expand=True)
            paste_center(canvas, orb_r, wx, wy)

    # 3. Arcane smoke & convergence flash BEHIND the materializing card (f=23..32)
    if 23 <= f < 23 + len(SMOKE_ARCANE):
        paste_center(canvas, SMOKE_ARCANE[f - 23], CX, CY_GRAVE - 16, alpha=190)
    if 24 <= f < 24 + len(FLASH_ARCANE):
        paste_center(canvas, FLASH_ARCANE[f - 24], CX, CY_GRAVE - 18, alpha=225)

    # 4. Card materializes out of glowing silhouette in the vortex (f=24..34)
    if 24 <= f < 35:
        t = (f - 24) / 11.0
        cy_card = CY_GRAVE - 16 - sin(t * pi * 0.5) * 10
        if f < 29:
            # Translucent cyan/amethyst spirit card materializing cleanly from bottom up
            k = (f - 24) / 5.0
            sil = tint_silhouette(CARD_RECOVERED, P[5] if f % 2 == 0 else P[35], alpha=int(140 + 100 * k))
            sil = add_outline(sil, P[45])
            vis = crop_vertical_reveal(sil, 0.25 + 0.75 * k, from_bottom=True)
            paste_center(canvas, vis, CX, cy_card)
        else:
            # Snaps to crisp real card with pulsing arcane halo
            glow_col = P[45] if f == 29 else (P[5] if f == 30 else P[34])
            c_img = add_outline(CARD_RECOVERED, glow_col) if f < 33 else CARD_RECOVERED
            sc = 1.08 - 0.08 * ((f - 29) / 6.0)
            paste_center(canvas, transform_card(c_img, scale=sc), CX, cy_card)

    # Expanding star ring framing the newly materialized card (staggered f=28..39)
    if 28 <= f < 28 + len(STARS_ARCANE):
        st = STARS_ARCANE[f - 28].resize((68, 78), Image.NEAREST)
        paste_center(canvas, st, CX, CY_GRAVE - 22, alpha=230)

    # 5. Recovered card glides smoothly into player's hand (f=35..47)
    if f >= 35:
        draw_card_flight_to_hand(canvas, f, 35, 47, (CX, CY_GRAVE - 26), trail_cols=[P[45], P[5], P[35], P[34]])

    return canvas


# =============================================================================
# VARIANT D: Crypt Vault — Sliding Carved Granite Doors + Golden Relic Beam
# =============================================================================

def make_crypt_door(side='left'):
    """22x48 carved stone crypt slab with iron trim and glowing rune slot."""
    img = Image.new('RGBA', (22, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Stone slab body
    d.rectangle((1, 1, 20, 46), fill=A(39))
    d.rectangle((2, 2, 19, 45), fill=A(40))
    # Beveled granite edges
    d.line((2, 2, 19, 2), fill=A(42))
    d.line((2, 2, 2, 45), fill=A(41) if side == 'left' else A(38))
    d.line((19, 2, 19, 45), fill=A(38) if side == 'left' else A(41))
    d.line((2, 45, 19, 45), fill=A(38))
    # Recessed inner stone panel
    d.rectangle((5, 6, 16, 41), fill=A(39))
    d.rectangle((6, 7, 15, 40), fill=A(40))
    d.line((6, 7, 15, 7), fill=A(38))
    d.line((6, 40, 15, 40), fill=A(41))
    # Iron corner rivets
    for rx, ry in [(3, 4), (18, 4), (3, 43), (18, 43)]:
        d.rectangle((rx, ry, rx + 1, ry + 1), fill=A(38))
        d.point((rx, ry), fill=A(42))
    # Carved geometric gold-inlaid half-arch rune facing the center seam
    seam_x = 15 if side == 'left' else 6
    step = -1 if side == 'left' else 1
    for ry in range(13, 35):
        d.point((seam_x, ry), fill=A(21))
    for k in range(1, 6):
        d.point((seam_x + step * k, 13 + k), fill=A(22))
        d.point((seam_x + step * k, 34 - k), fill=A(22))
    rx0, rx1 = sorted((seam_x + step * 4, seam_x + step * 6))
    d.rectangle((rx0, 20, rx1, 27), fill=A(21))
    d.point((seam_x + step * 5, 23), fill=A(23))
    # Subtle stone cracks
    d.line((7, 10, 10, 13), fill=A(38))
    d.line((12, 37, 14, 39), fill=A(38))
    return add_outline(img, INK)


DOOR_L = make_crypt_door('left')
DOOR_R = make_crypt_door('right')


def render_variant_d(f):
    canvas = BACKDROP.copy()
    draw_played_gravedigger(canvas, f)

    vault_y = CY_GRAVE - 8
    # Doors alpha (materialize f=1..5, stay solid f=5..49, fade f=49..54)
    if f < 1 or f > 54:
        door_alpha = 0
    elif f < 5:
        door_alpha = int(255 * (f / 4.0))
    elif f <= 49:
        door_alpha = 255
    else:
        door_alpha = int(255 * (1 - (f - 49) / 5.0))

    # Door slide offset (0 = shut, 19 = wide open cleanly framing the center pit)
    if f < 9:
        slide = 0.0
    elif f < 19:
        slide = 19.0 * ease_in_out((f - 9) / 10.0)
    elif f < 41:
        slide = 19.0
    elif f < 47:
        slide = 19.0 * (1.0 - ease_in_out((f - 41) / 6.0))
    else:
        slide = 0.0

    # Grinding rumble while moving or slamming
    rumble_y = 0
    if 9 <= f < 19:
        rumble_y = 1 if f % 2 == 0 else -1
    elif f in (4, 47):
        rumble_y = 2
    elif f in (5, 48):
        rumble_y = -1

    # 1. Pitch-black vault shaft & warm golden relic beam INSIDE the opening (f=9..47)
    if slide > 1.0:
        half_w = int(round(slide))
        shaft = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shaft)
        x0, x1 = CX - half_w, CX + half_w
        y0, y1 = vault_y - 23, vault_y + 23
        sd.rectangle((x0, y0, x1, y1), fill=A(36))
        # Inner stone lip shadow
        sd.rectangle((x0, y0, x1, y0 + 2), fill=A(38))
        sd.rectangle((x0, y1 - 2, x1, y1), fill=A(38))
        # Layered golden vertical beam rising from the vault floor!
        beam_alpha = 180 if f < 38 else int(180 * max(0.0, (46 - f) / 8.0))
        if beam_alpha > 10:
            bw_outer = max(2, int(half_w * 0.92))
            bw_mid = max(1, int(half_w * 0.62))
            bw_core = max(1, int(half_w * 0.28))
            sd.rectangle((CX - bw_outer, y0 - 16, CX + bw_outer, y1), fill=P[21] + (beam_alpha // 3,))
            sd.rectangle((CX - bw_mid, y0 - 22, CX + bw_mid, y1), fill=P[22] + (beam_alpha // 2,))
            sd.rectangle((CX - bw_core, y0 - 26, CX + bw_core, y1), fill=P[23] + (beam_alpha,))
            # Rising golden dust motes in the shaft
            for i in range(10):
                age = (f - 9 + i * 4) % 20
                mx = CX + int(sin(i * 2.3 + age * 0.15) * max(2, half_w - 4))
                my = y1 - 3 - int(age * 3.1)
                if y0 - 20 <= my <= y1:
                    col = P[45] if i % 3 == 0 else P[23]
                    sd.point((mx, my), fill=col + (min(255, beam_alpha + 60),))
        canvas.alpha_composite(shaft)

    # 2. Golden burst behind card as it breaks free (f=31..37)
    if 31 <= f < 31 + len(FLASH_GOLD):
        paste_center(canvas, FLASH_GOLD[f - 31], CX, vault_y - 22, alpha=210)

    # 3. Recovered card levitating majestically up out of the vault shaft (f=15..34)
    if 15 <= f < 35:
        t = (f - 15) / 20.0
        et = ease_out(min(1.0, t / 0.72))
        cy_card = vault_y + 18 - et * 40
        vis = min(1.0, 0.15 + et * 1.15)
        c_img = crop_vertical_reveal(CARD_RECOVERED, vis)
        # Golden relic halo rim
        c_img = add_outline(c_img, P[23] if f < 32 else P[45])
        # Diagonal golden sheen sweep across the card face (f=24..32)
        if 24 <= f <= 32:
            sheen = c_img.copy()
            spx = sheen.load()
            diag = (f - 24) * 9 - 10
            for yy in range(sheen.height):
                for xx in range(sheen.width):
                    if spx[xx, yy][3] > 0 and abs((xx + yy) - diag) <= 2:
                        spx[xx, yy] = P[45] + (255,)
            c_img = sheen
        paste_center(canvas, c_img, CX, cy_card)

    # 4. Carved granite crypt doors (on top of shaft edges, framing the rising card)
    if door_alpha > 0:
        paste_center(canvas, DOOR_L, CX - 11 - slide, vault_y + rumble_y, alpha=door_alpha)
        paste_center(canvas, DOOR_R, CX + 11 + slide, vault_y + rumble_y, alpha=door_alpha)
        # Glowing vertical gold crack along the closed seam right before opening (f=5..10)
        if 5 <= f <= 10:
            d = ImageDraw.Draw(canvas)
            glow_k = (f - 5) / 5.0
            col = P[22] if glow_k < 0.4 else (P[23] if glow_k < 0.75 else P[45])
            gh = int(round(19 * min(1.0, glow_k * 1.4)))
            d.line((CX, vault_y - gh, CX, vault_y + gh), fill=col + (255,))
            if glow_k >= 0.6:
                d.line((CX - 1, vault_y - gh // 2, CX - 1, vault_y + gh // 2), fill=P[22] + (255,))
                d.line((CX + 1, vault_y - gh // 2, CX + 1, vault_y + gh // 2), fill=P[22] + (255,))

    # 5. Golden star ring framing the freed card (f=32..43)
    if 32 <= f < 32 + len(STARS_GOLD):
        st = STARS_GOLD[f - 32].resize((62, 74), Image.NEAREST)
        paste_center(canvas, st, CX, vault_y - 22, alpha=230)

    # 5. Recovered card arcs down into player's hand (f=35..47)
    if f >= 35:
        draw_card_flight_to_hand(canvas, f, 35, 47, (CX, vault_y - 22), trail_cols=[P[45], P[23], P[22], P[21]])

    # 6. Stone dust puffs on door arrival (f=4), opening (f=10), and heavy slam shut (f=47)
    for st_k, oy in [(4, 20), (10, 18), (47, 16)]:
        idx = f - st_k
        if 0 <= idx < len(DUST_STONE):
            paste_center(canvas, DUST_STONE[idx], CX, vault_y + oy)
    if 47 <= f < 47 + len(LAND_DUST_STONE):
        paste_center(canvas, LAND_DUST_STONE[f - 47], CX, vault_y + 4, alpha=210)

    return canvas


VARIANTS = [
    ('A_mound', render_variant_a),
    ('B_grasp', render_variant_b),
    ('C_wisps', render_variant_c),
    ('D_vault', render_variant_d),
]

for folder, fn in VARIANTS:
    out_dir = Path(folder)
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob('*.png'):
        old.unlink()
    for f in range(FRAMES):
        fn(f).save(out_dir / f'{f:03d}.png')

print(f'Rendered {len(VARIANTS)} variants x {FRAMES} frames ({W}x{H})')
