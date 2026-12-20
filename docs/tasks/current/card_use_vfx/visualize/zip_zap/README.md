# ZipZap · Short circuit

A first mine emits a charge. Its neighbour answers, the current crosses the gap and the next contact fires. Three unflagged mines are removed. A small illustrative cascade opens, adjacent counts update, and the flags stay untouched.

The four 132 × 108 studies use the same local board, 12 px tiles, 47 frames at 50 ms, 9 frames per link. Run uv run render.py to reproduce the frames. zip_zap_variants.png shows frame 20. zip_zap_variants.gif compares the clips.

Tools: Aseprite Game_Cells tile and flag sprites from the previous study, Apollo palette. PixelLab MCP vfx_workbench parts zap_hit, crackle_burst, lightning_arcs, magic_orb and hit_star. The original preview sheets are kept under parts. The renderer extracts the frames and maps each ramp to the palette.

Tool gaps: the game line renderer draws a single straight segment. A procedural study supplies the four paths, contact timing and board replay. This is a mockup. No Unity change before selection.

| Variant | Idea | Difference | Source |
|---|---|---|---|
| A | Tesla coil | Branches meet halfway, a short white arc snaps and fades | A_tesla |
| B | Twin polarities | Charged particles travel opposite halves of one loop | B_braid |
| C | Printed circuit | Two traces grow along the tile edges and latch | C_circuit |
| D | Storm | A rising leader folds back as a descending strike | D_storm |

Direction: A and D, stronger impact requested. See round2.
