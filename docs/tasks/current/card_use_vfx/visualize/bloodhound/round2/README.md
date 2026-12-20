# Bloodhound, round 2 — Scent of Gunpowder

The search plays across the five closed tile faces on the owner's board. A fuse catches on the reported mine, a short jet breaks through, then the five tiles open and four corners follow. Three nearby counts fall from two to one. The board matches the first study and the Unity fixture at (8, 8), cropped to 132 × 108 pixels with 12 px cells.

| Variant | Material and motion | Detonation frame | Source |
|---|---|---|---|
| A | Two branching powder trains collect grains and light up along the seams. | 18 | A_powder |
| B | Thin silver trails rise out of the cracks and twist together over the fuse. | 19 | B_breath |
| C | Hot paw prints land one by one. A loose ember skips between the impressions. | 21 | C_cinders |
| D | Short strokes rake the tile faces, leaving dark grooves and lifted charcoal flakes. | 17 | D_rake |

## Reproduce

Run `uv run render.py` and `bash compose.sh` here. Each take lasts 1.9 seconds at 20 fps, including a final hold. The comparison files are bloodhound_variants.gif and bloodhound_variants.png. The still compares search frames 14, 7, 16 and 10.

The powder, wick, curls, print and grooves come from PixelLab MCP pixelart_workbench drawing 138bedb3-9b66-4a3c-8181-65e18e630d56, saved in parts/powder.png. The dust, embers and ignition jets use PixelLab MCP vfx_workbench previews branched from 3b7f0855-ff3c-4a6b-8106-bef76b24011f. The renderer maps the previews to Apollo and reuses the game tiles, mine, flags, palette and PixelLab sparks from ../../chain_reaction/parts.

## Tool gaps

The game has no generator for this effect. The study stages movement, tile compression, sample digits and reveal timing with the recorded board layout in render.py. The live client needs the actual target, detonation, opened and changed cell lists. A search without a mine ends directly in the reveal. Several reported mines can ignite together. Those cases and Max are outside this recording.

Choice: D, Rake (selected in Lightbox).
