# ChainReaction motion studies

Concept: a charge travels under the grid. Three successive impacts close adjacent tiles. Same 13 by 9 board, 12 px cells, 52 frames at 50 ms each, one launch and two transfers. This compares timing and motion on an illustrative board, not a Unity capture.

Sheets: chain_reaction_variants.png and chain_reaction_variants.gif. Run uv run render.py to regenerate all four frame sequences. Static sheet shows frame 22.

The existing Game_Cells.aseprite exported with Aseprite supplies tile and flag sprites. PixelLab MCP vfx_workbench provided the spark_burst, hit_star, shockwave_ring and fire_ring preview sheets in parts. The renderer extracts and maps them to the Apollo palette in parts/apollo.txt.

Run `uv run render.py --pack-ember` in this folder to rebuild `client/Assets/Art/Game/Vfx/Chain_Reaction.png`. The 45 sprites are ordered for the checked-in Unity importer and prefab. Five aiming frames lead into eight impact frames from fire_ring and hit_star. Nine shutter frames cover only the affected tile. The board supplies its own colour through the transparent centre after landing. The last 23 sprites are trail samples placed along the arc at runtime.

The Unity player follows the ordered TargetCells and assigns each visible TakenCells entry to its nearest impact, preferring the earlier seed on ties. The prefab advances at 50 ms per frame, with nine frames between impacts. It omits the study's idle lead-in and hold. The board updates neighbour counts once after the final shutters settle.

| Variant | Idea | Difference | Source |
|---|---|---|---|
| A | Fuse | Spark along tile seams, tiles slide outwards | A_fuse |
| B | Ember | Ballistic arc, flame burst, falling shutters | B_ember |
| C | Pressure | Expanding pulse front and concentric impacts | C_shock |
| D | Ratchet | Metal links pull opposed shutters together | D_clamp |

Choice: B, jumping ember. Selected in Lightbox.
