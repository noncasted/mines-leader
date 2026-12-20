# Trebuchet motion studies

A heavy shot enters from the played card side on the right. Its shadow meets the falling projectile on the opposing red board. The hit depresses and closes a 2–4–4–2 diamond. Changed counts lift briefly in white. All four takes have the same final state. The concealed contents are never drawn.

Each sequence has 47 frames at 20 fps, 180 × 120 px, 12 px per tile, in the Apollo palette. The sample uses twelve free cells at the default size. In the client the snapshot supplies the actual affected cells and updated counts, including boosted and partially blocked patterns.

| Variant | Flight and impact | Contact frame | Source |
|---|---|---|---|
| A | Tumbling granite splits in two. A rolling dust skirt clears as the inner tiles sink first. | 17 | A_quarry |
| B | A short, low arc with a flame tail. The hot core breaks into a crown of fire and cooling fissures. | 13 | B_inferno |
| C | The iron die levels out over a rotating seal and drops almost vertically. All tiles press together as the die rebounds. | 21 | C_stamp |
| D | Orbiting facets split off one geode. A pale shock front carries shards into separate bouncing arcs. | 16 | D_geode |

## Reproduce

Run `uv run render.py` and then `bash compose.sh` here. The projectile strip and shadow in parts/shot.png came from PixelLab MCP pixelart_workbench drawing 3efae2ca-3a16-4775-aa26-455e760f5877. The other six sheets in parts are PixelLab MCP vfx_workbench previews branched from step 2e071642-369e-4639-8972-10f92ca2de69. The renderer removes preview backgrounds and maps the effects to Apollo. The sibling chain_reaction/parts supplies the palette, game tile and flag sprites and the earlier PixelLab ring, star and spark sheets.

The synchronized sheet is trebuchet_variants.gif. The labelled still trebuchet_variants.png uses frames 21, 16, 23 and 20 respectively to compare the impact silhouettes.

## Tool gaps

The game has no generator for this effect. Board layout, sample digits, motion, sprite layers and tile timing are staged in render.py for comparison. The view crops to the target area. Card UI, input and live snapshot playback are outside this study. A selected treatment will need client playback and in-game verification.

Choice: A, Quarry (selected in chat).
