# ZipZap · round 2

Direction: a stronger combination of the forked A and overhead D from the first round. Three unflagged mines, an identical cascade and 48 frames at 50 ms each. Compare frame 20 and the synced GIF. Regenerate using uv run storm.py.

PixelLab VFX Workbench bolt_strike and flash_burst add grounded strikes and impact rings. The first 12 frames of the bolt preview are used. See the parent README for the tile source and the remaining parts. storm.py models the path, lead-in, secondary arcs, contact markers and timings missing from the original Unity line renderer.

| Variant | Idea | Difference | Source |
|---|---|---|---|
| A | Counterstrike | Two jagged leaders meet, branch and snap | A_fork |
| B | Triple storm | Three vertical return strokes linked by a low current | B_sky |
| C | High arc | Two rising leaders close a tall violet arch | C_vault |
| D | Overload | A faster chain stays live for a final shared strike | D_overload |

Choice: D, Overload. Selected in Lightbox.

## Unity playback

Run `uv run pack.py` in this directory to rebuild `client/Assets/Art/Game/Vfx/ZipZap_Overload.png`
from the PixelLab parts in `../parts` and the drawing functions in `storm.py`. The 61 sprites use
the rectangles and pivots in the checked-in PNG metadata. Keep the row layout in sync with
`ZipZap_Line.prefab` when changing the sheet.

Frames start at zero and last 50 ms each. With three mines the contacts land on frames 7, 14 and 21.
The bolt starts descending on frame 21. The arcs thicken on frame 23, all mines discharge from
frame 24 and the bolt strikes the middle mine on frame 25. The arcs clear on frame 27 and the
last sparks fade through frame 32. At frame 33 (1.65 s) Unity outlines any cells opened beyond
the chain, then opens the tiles and updates neighbouring counts. With no cascade the update is immediate.
The concept animation starts opening the targets on frame 31 and holds the result through frame 47.

For N targets, the final contact falls on frame 7 × N and the lightning ends 12 frames later.
The bolt uses the target at zero-based index `N / 2` with integer division. A single target receives
the same final strike without a connecting arc.
