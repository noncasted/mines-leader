# Final card icon coverage

[Before and final art](comparison.png) · [Final inventory by CardType](final.csv) · [Review decisions](README.md) · [Original inventory](../inventory.csv)

| Set | Reviewed | Selected art | Original restored |
|---|---:|---:|---:|
| Base cards | 52 | 51 | 1 |
| Max variants | 16 | 15 | 1 |
| Total | 68 | 66 | 2 |

Aseprite rendered each final source in RGB mode. The comparison shows the original and final visible bounds at nearest-neighbor scale. The CSV records each decision, candidate path, placement, sprite binding and SHA-256 digests.

- All 66 selected images match their reviewed PNGs pixel for pixel after placement and masking. Bloodhound and Bloodhound_Max match their original source files byte for byte, as requested. All 68 final images are distinct.
- The 67 unchanged canvas sizes retain identical alpha masks. ThermalVision stays opaque on its corrected 32×21 canvas. Shield omits the rightmost candidate column to fit 31×21. ChainReaction uses exact 2× pixels at 64×42 and 24 PPU. The other sprites use 12 PPU.
- All 72 catalogue keys, GUIDs, fileIDs, sprite IDs, names and import options match the baseline. Only the derived dimensions in ThermalVision metadata changed. The [four extra sources](../extras.md) and their metadata are byte-identical to the originals.
