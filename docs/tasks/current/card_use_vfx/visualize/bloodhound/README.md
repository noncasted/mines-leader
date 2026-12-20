# Bloodhound motion studies

A hound follows scent across the owner's green board, signals at the mine and springs clear. The viewer sees five outlined targets, one detonation, a wave of four additional openings, and three counts changing from 2 to 1. The four flags remain intact.

The scene matches the normal card recording around board position (8, 8). The mine lies at (8, 9). The crop covers x 2 through 14 and y 13 down to 3. The study uses a 156 × 132 px canvas with 12 px tiles and the Apollo palette. All four takes play for 56 frames at 20 fps, including a final hold.

| Variant | Approach and signal | Jump | Detonation | Source |
|---|---|---|---|---|
| A | A chestnut hound tracks golden prints, raises a paw, barks and jumps over the target. | 25 | 30 | A_bark |
| B | From the lower right, the hound noses into the ground, digs with alternating paws, kicks up grit and doubles back. | 28 | 32 | B_dig |
| C | A spectral hound sweeps down a blue trail, points at a glint and leaves a second silhouette in its wake. | 21 | 26 | C_wisp |
| D | A larger hound follows a curling trail, sits, bays into a spreading ring and leaps away to the left. | 29 | 33 | D_howl |

## Sources and reproduction

Run `uv run render.py` and `bash compose.sh` in this directory. The synchronized comparison is bloodhound_variants.gif. The labelled still bloodhound_variants.png uses signal frames 23, 22, 19 and 25.

PixelLab MCP pixelart_workbench drawing 5ba216f7-bc8d-4dbf-b6d4-c60181e29dbf supplies the separate body, head poses, ears, legs, tail, shadow, tracks and cues in parts/hound.png. PixelLab MCP vfx_workbench branches of a67c1f5b-3f17-403f-9b43-f5925dfadba9 supply dust_kick, flash_burst and smoke_puff. The renderer maps the previews to Apollo and assembles the poses. It reuses the game tiles, flag, mine and palette from ../chain_reaction/parts, plus PixelLab's earlier star, sparks and wave from that folder and debris from ../trebuchet/parts.

## Tool gaps

The game has no generator for the character animation. The pose rig, timing and board playback are staged in render.py using the recorded board layout and illustrative count glyphs. The card UI is outside the crop. Client playback should follow the actual snapshot, including the larger Max footprint. For several exploded cells, signal each reported location and leave the area before the bursts. With none, finish the search and open the reported cells without a warning or blast. These additional cases require client verification.

Choice: All four rejected in Lightbox. See round2 for a treatment without the character.
