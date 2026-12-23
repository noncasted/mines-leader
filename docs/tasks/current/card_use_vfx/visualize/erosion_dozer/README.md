# Erosion Dozer — Following the vein

A pick strikes the upper right tile. Fracture marks identify each direct target once. The faces separate along the cracks. Only the reported mine explodes. Six surrounding tiles then receive the standard white outline and rupture.

The board is the same crop as the Bloodhound fixture. Direct targets in game coordinates are (9, 9), (9, 8), (8, 9). The third holds the mine. The other six positions in the central square are secondary. Three counts at y = 10 change from 2 to 1 without an opening effect. All four flags stay in place.

| Variant | Attack | Contact frames | Mine frame | Source |
|---|---|---|---|---|
| A | One broad pick swing cuts a gold line that travels from face to face. | 19, 25, 31 | 39 | A_vein |
| B | A short steel pick rebounds twice. Each stroke separates the tile and throws a fresh spray of stone. | 13, 27, 41 | 47 | B_triplet |
| C | A rotating ember pick opens a hot seam. Flames rise through widening cracks. | 17, 24, 29 | 44 | C_magma |
| D | A vertical plunge raises cold crystal facets. Shards spring upward as the halves come apart. | 15, 22, 29 | 43 | D_crystal |

## Playback

Each folder contains 104 frames at 50 fps (20 ms per frame), including a short hold. The board is 156 × 132 pixels with 12 px tiles. Run `uv run render.py` followed by `bash compose.sh`. The synchronized GIF is erosion_dozer_variants.gif. The labelled still erosion_dozer_variants.png uses frames 19, 27, 35 and 31.

The preview samples the real GameCells catalogue at frame midpoints. ExplosionNormal plays for 500 ms on the mine. HighlightShow follows for 300 ms on the six secondary cells, then Open plays for 100 ms. At 50 fps this samples five of the nine Open sprites. The same 20 secondary frames are pixel-identical in all takes. The three dedicated direct fractures replace the standard primary outline.

## Art sources and tool gaps

PixelLab MCP pixelart_workbench drawing a4d4bbec-ed64-4872-8d4b-44e86d273e95 provides parts/vein.png with the pick, fracture patterns and chips. PixelLab MCP vfx_workbench branches of 36595d13-9d8f-41ba-a071-f6085e32cb6e provide heavy_slash, debris_burst, flame_tongue and ice_spikes. The renderer maps the new art to Apollo, using the palette, game tiles and spark_burst from ../chain_reaction/parts.

Open, Highlight_Show and Explosion_Normal in parts are direct Aseprite sheet exports of the matching Game_Cells files in client/Assets/Art/Game/Cells. Their original colours and opacity are preserved, including colours outside Apollo.

The game has no generator for the pick trajectories, crack propagation or direct split. The study stages those layers and sample digits in render.py. The board layout follows the recorded fixture. In-game verification still needs the actual card snapshot, including other shapes and partial selections.

Choice: All four rejected in Lightbox. The second study moves the ground itself and drops the flying pick.
