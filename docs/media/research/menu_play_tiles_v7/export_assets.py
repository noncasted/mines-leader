#!/usr/bin/env python3
"""Export chosen Variant B (Altar obsidian & gold L-brackets) sprites into
client/Assets/Art/Menu/PlayTiles/ with strict Apollo palette compliance.
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

REPO = Path("/projects/mines-leader")
APOLLO_TXT = REPO / "docs/media/research/card_visual_chain_reaction/apollo.txt"
OUT_DIR = REPO / "client/Assets/Art/Menu/PlayTiles"
OUT_DIR.mkdir(parents=True, exist_ok=True)

HEX_PALETTE = [line.strip() for line in APOLLO_TXT.read_text().splitlines() if line.strip()]


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_SET = {hex_rgb(h) for h in HEX_PALETTE}

C = {
    "blue_0": hex_rgb("#172038"),
    "blue_4": hex_rgb("#73bed3"),
    "green_0": hex_rgb("#19332d"),
    "green_4": hex_rgb("#a8ca58"),
    "gold_3": hex_rgb("#be772b"),
    "gold_4": hex_rgb("#de9e41"),
    "gold_5": hex_rgb("#e8c170"),
    "red_2": hex_rgb("#752438"),
    "red_3": hex_rgb("#a53030"),
    "red_4": hex_rgb("#cf573c"),
    "purp_1": hex_rgb("#402751"),
    "ink_0": hex_rgb("#090a14"),
    "ink_1": hex_rgb("#10141f"),
    "ink_4": hex_rgb("#394a50"),
    "ink_5": hex_rgb("#577277"),
    "gray_0": hex_rgb("#819796"),
    "white": hex_rgb("#ebede9"),
}

BAYER4 = (
    np.array(
        [
            [0, 8, 2, 10],
            [12, 4, 14, 6],
            [3, 11, 1, 9],
            [15, 7, 13, 5],
        ],
        dtype=np.float32,
    )
    / 16.0
)

IC_COMPASS = [
    ".......A.......",
    ".......A.......",
    "......AAA......",
    "...MM.AAA.MM...",
    "..M...AAA...M..",
    ".M....A.A....M.",
    ".M.HHH...HHH.M.",
    "HHHHH..M..HHHHH",
    ".M.HHH...HHH.M.",
    ".M....H.H....M.",
    "..M...HHH...M..",
    "...MM.HHH.MM...",
    "......HHH......",
    ".......H.......",
    ".......H.......",
]

IC_HOURGLASS = [
    "MMMMMMMMMMMMM",
    ".M.........M.",
    "..M.AAAAA.M..",
    "...M.AAA.M...",
    "....M.A.M....",
    ".....M.M.....",
    "......M......",
    ".....M.M.....",
    "....M.A.M....",
    "...M.....M...",
    "..M...A...M..",
    ".M..AAAAA..M.",
    ".M.AAAAAAA.M.",
    "MMMMMMMMMMMMM",
]

IC_FLAG = [
    "M.............",
    "MA............",
    "MAA..AAAA.....",
    "MAAAAAAAAA....",
    "MAAAAAAAAAA...",
    "MAAAAAAAAAAA.A",
    "MAAAAAAAAAAAAA",
    "MAAAAAAAAAAAAA",
    "MAAA.AA.AAAA..",
    "MA.......AA...",
    "M.............",
    "M.............",
    "M.............",
    "M.............",
    "M.............",
]

IC_SCROLL = [
    ".MMMMMMMMMMM.",
    "MHHHHHHHHHHHM",
    ".MMMMMMMMMMM.",
    "..MHHHHHHHM..",
    "..MHMMMMMHM..",
    "..MHHHHHHHM..",
    "..MHMMMAAHM..",
    "..MHHHHAAHM..",
    "..MHHHHHHHM..",
    ".MMMMMMMMMMM.",
    "MHHHHHHHHHHHM",
    ".MMMMMMMMMMM.",
]


def verify_apollo_rgba(img: Image.Image, name: str) -> None:
    arr = np.array(img.convert("RGBA"))
    mask = arr[..., 3] > 0
    rgb = arr[mask][..., :3]
    uniq = set(map(tuple, rgb.tolist()))
    bad = uniq - PALETTE_SET
    if bad:
        raise AssertionError(f"{name}: colors outside Apollo: {list(bad)[:5]}")


def add_dither_radial_glow(
    img: Image.Image,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    color: tuple[int, int, int],
    strength: float,
    clip_rect: tuple[int, int, int, int],
) -> None:
    arr = np.array(img)
    cx0, cy0, cx1, cy1 = clip_rect
    x0 = max(cx0, cx - rx)
    y0 = max(cy0, cy - ry)
    x1 = min(cx1, cx + rx + 1)
    y1 = min(cy1, cy + ry + 1)
    for y in range(y0, y1):
        dy = (y - cy) / float(max(1, ry))
        row_b = BAYER4[y & 3]
        for x in range(x0, x1):
            dx = (x - cx) / float(max(1, rx))
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 1.0 and (1.0 - dist) * strength > row_b[x & 3]:
                arr[y, x] = (*color, 255)
    img.paste(Image.fromarray(arr, "RGBA"))


def make_plate(selected: bool) -> Image.Image:
    w, h = 86, 138
    img = Image.new("RGBA", (w, h), (*C["ink_1"], 255))
    cx = w // 2
    if selected:
        add_dither_radial_glow(img, cx, 30, 34, 28, C["red_2"], 0.85, (2, 2, w - 2, h - 2))
        add_dither_radial_glow(img, cx, 30, 18, 14, C["red_3"], 0.50, (2, 2, w - 2, h - 2))

    d = ImageDraw.Draw(img)
    border_c = (*C["gold_4"], 255) if selected else (*C["ink_4"], 255)
    bracket_c = (*C["gold_5"], 255) if selected else (*C["ink_5"], 255)
    d.rectangle([0, 0, w - 1, h - 1], outline=border_c)

    for (bx, by, dx, dy) in [
        (2, 2, 1, 1),
        (w - 3, 2, -1, 1),
        (2, h - 3, 1, -1),
        (w - 3, h - 3, -1, -1),
    ]:
        d.line([bx, by, bx + dx * 6, by], fill=bracket_c)
        d.line([bx, by, bx, by + dy * 6], fill=bracket_c)

    div_y = 54
    d.line([8, div_y, w - 9, div_y], fill=border_c)
    verify_apollo_rgba(img, f"plate_{'sel' if selected else 'base'}")
    return img


def make_glow_overlay() -> Image.Image:
    """White-tinted radial Bayer dither mask for per-mode idle glow inside the plate."""
    w, h = 52, 44
    cx, cy = w // 2, h // 2
    rx, ry = 24, 20
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for y in range(h):
        dy = (y - cy) / float(ry)
        row_b = BAYER4[y & 3]
        for x in range(w):
            dx = (x - cx) / float(rx)
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 1.0 and (1.0 - dist) * 0.55 > row_b[x & 3]:
                arr[y, x] = (255, 255, 255, 255)
    return Image.fromarray(arr, "RGBA")


def make_icon(rows: list[str], acc: tuple[int, int, int], selected: bool) -> Image.Image:
    size = 20
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    mh = len(rows)
    mw = max(len(r) for r in rows)
    ox = (size - mw) // 2
    oy = (size - mh) // 2
    cmap = {
        "A": C["gold_5"] if selected else acc,
        "H": C["white"],
        "M": C["gold_3"] if selected else C["gray_0"],
    }
    # 1px drop shadow (+1, +1)
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in cmap:
                sx, sy = ox + rx + 1, oy + ry + 1
                if 0 <= sx < size and 0 <= sy < size:
                    d.point((sx, sy), fill=(*C["ink_0"], 255))
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in cmap:
                d.point((ox + rx, oy + ry), fill=(*cmap[ch], 255))
    verify_apollo_rgba(img, "icon")
    return img


def main() -> None:
    make_plate(False).save(OUT_DIR / "PlayTile_Plate_Base.png")
    make_plate(True).save(OUT_DIR / "PlayTile_Plate_Selected.png")
    make_glow_overlay().save(OUT_DIR / "PlayTile_Glow_Overlay.png")

    icons = [
        ("Campaign", IC_COMPASS, C["gold_4"]),
        ("TimeLimited", IC_HOURGLASS, C["blue_4"]),
        ("Classic", IC_FLAG, C["red_4"]),
        ("Tutorial", IC_SCROLL, C["green_4"]),
    ]
    for name, rows, acc in icons:
        make_icon(rows, acc, False).save(OUT_DIR / f"PlayTile_Icon_{name}.png")
        make_icon(rows, acc, True).save(OUT_DIR / f"PlayTile_Icon_{name}_Selected.png")

    print(f"Exported {len(list(OUT_DIR.glob('*.png')))} sprites to {OUT_DIR}")


if __name__ == "__main__":
    main()
