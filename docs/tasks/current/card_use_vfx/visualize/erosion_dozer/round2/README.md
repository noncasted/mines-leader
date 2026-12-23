# Erosion Dozer, round 2 — Undermining

The board moves under the three selected faces. All takes start with the game's yellow selection on the exact footprint and end with the same six-cell cascade. The camera crop is 132 × 108 pixels, at 12 pixels per cell. Each take runs 104 frames at 50 fps.

| Variant | Material and motion | First movement by tile | Detonation | Source |
|---|---|---|---|---|
| A | A rolling ridge lifts each edge and piles loose rocks ahead of the collapsing ground. | 15, 22, 29 | 43 | A_ridge |
| B | Two edges fold into a dark pocket. Surface grit falls inward as each pocket closes. | 15, 23, 31 | 47 | B_sinkhole |
| C | Three narrow cuts divide the face into strips sliding in opposing directions, exposing the soil underneath. | 15, 21, 27 | 45 | C_shear |
| D | Pressure raises the turf, splits its surface, then breaks the clods into a low dust cloud. | 15, 20, 25 | 41 | D_heave |

## Playback

The fixture matches round 1. Game coordinates are (9, 9), (9, 8), (8, 9) in target order. Only (8, 9) detonates. The other six cells of the central square open on the standard cascade. The three counts above the opening decrease from 2 to 1 without a rupture. Four flags remain.

GameCellsHighlightSelect runs for 300 ms with the catalogue tint. It precedes all custom motion. GameCellsExplosionNormal plays for 500 ms. GameCellsHighlightShow plays for 300 ms on the six secondary cells and GameCellsOpen for 100 ms. Frames sample the source strips at 20 ms midpoints. The 15 primary frames are identical in all four takes. The 20 cascade frames match the equivalent crop of round 1.

## Reproduction and tool gaps

Run `uv run render.py` and `bash compose.sh`. The synchronized GIF is erosion_dozer_variants.gif. The labelled still erosion_dozer_variants.png uses frames 36, 34, 29 and 31.

PixelLab MCP pixelart_workbench drawing f6941d37-74f1-4801-9ec9-71906f5c0f8b provides the turf, exposed soil, shadowed pockets, cracks and stones in parts/soil.png. The dust_kick and landing_dust previews come from PixelLab MCP vfx_workbench branches of 2772a516-c8de-47fe-b58e-36947837d024. Custom frames use Apollo. The game supplies its own colours for the selection, explosion and secondary animations.

The new selection strip in parts and the existing shared animation strips in ../parts are Aseprite exports of the matching Game_Cells files. The game tiles, flag and Apollo palette are in ../../chain_reaction/parts. The client has no generator for the physical breaks. The study composes those motions and illustrative digits in render.py. The selected treatment still needs runtime snapshot handling and client verification.

Choice: D, Heave (selected in Lightbox).
