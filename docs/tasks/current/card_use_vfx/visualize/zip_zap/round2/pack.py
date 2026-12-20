# /// script
# dependencies = ["pillow==13.0.0"]
# ///
"""Run uv run pack.py to rebuild the Unity sheet from round two D and the PixelLab parts."""
from pathlib import Path
import storm
from storm import Image, ImageDraw, base

DEST = Path(__file__).resolve().parents[7] / "client/Assets/Art/Game/Vfx/ZipZap_Overload.png"
SIZE = 96
CENTER = (48, 48)
# The tile order matches ZipZap_Line.prefab. Arcs are two cells wide before rotation and scaling.
ROWS = dict(Charge=6, Impact=11, Last=10, Transfer=7, Live=3, Overload=3, Bolt=12, Discharge=9)


def draw(kind, age):
    x, y = CENTER
    storm.f = age
    storm.end = 10
    storm.mode = "D"
    if kind == "Charge":
        storm.corona(CENTER, age)
    elif kind in ("Impact", "Last"):
        storm.end = 11
        storm.hit(CENTER, age, kind == "Last")
    elif kind == "Transfer":
        storm.transfer((x-12, y), (x+12, y), age)
    elif kind in ("Live", "Overload"):
        path = storm.path((x-12, y), (x+12, y), age, 1.1)
        storm.channel(path, 1 if kind == "Live" else 2, storm.blue, 1)
    elif kind == "Bolt":
        # The foot lands at y=76. Unity uses a pivot 4 pixels above the bottom.
        storm.stamp(storm.bolt[age], x, 76, 52, 74, .495, .958)
    elif kind == "Discharge":
        if age < 6:
            storm.stamp(storm.zap[age], x, y, 34, 26, .4, .42)
        else:
            storm.stamp(storm.star[age-4], x, y, 17)
    else:
        raise ValueError(kind)


# Keep the original impact seed and give drifting sparks room below their cell.
BOUNDS = dict(Charge=(32,32,64,64), Impact=(16,16,80,92), Last=(16,16,80,92),
              Transfer=(28,28,68,68), Live=(28,28,68,68), Overload=(28,28,68,68),
              Bolt=(16,4,80,80), Discharge=(28,28,68,68))
sheet = Image.new("RGBA", (768, sum(b-t for _, t, _, b in BOUNDS.values())))
y = 0
for kind, count in ROWS.items():
    left, top, right, bottom = BOUNDS[kind]
    for age in range(count):
        tile = base.im = Image.new("RGBA", (SIZE, SIZE))
        storm.d = base.d = ImageDraw.Draw(tile)
        draw(kind, age)
        frame = tile.crop(BOUNDS[kind])
        sheet.alpha_composite(frame, (age * frame.width, y))
    y += bottom - top
sheet.save(DEST)
