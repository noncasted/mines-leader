# Card icon source coverage

[Before and after by CardType](comparison.png) · [Baseline inventory](inventory.csv) · [Final inventory](after.csv) · [PixelLab selections](selections.csv)

| Set | Replaced | Verified |
|---|---:|---|
| Base cards | 52/52 | Each visible image matches its selected candidate. |
| Max variants | 16/16 | Each differs from its base, including MinefieldScout and FogOfWar, formerly identical pairs. |
| Extra sources | 0/4 | Source and metadata hashes unchanged. [Roles and references](extras.md) |

The two inventories follow enum order. Each active row joins to exactly one selection by `CardType`. The last four rows have no card type. All 68 final visible RGBA hashes are unique and distinct from every baseline hash.

## Artwork

- Aseprite rendered each final source in RGB mode. Every visible pixel matched the corresponding PixelLab candidate after placement. All 68 job IDs and indices matched the generation receipts and candidate files. Each image uses at most 18 colors from Apollo.
- Trebuchet_Max uses a horizontal flip. Shield omits the rightmost candidate column to fit its existing 31×21 canvas. ChainReaction retains 64×42 at 24 PPU. The other 66 icons have 32×21 visible rectangles at 12 PPU.
- All 67 unchanged canvas sizes retain byte-identical alpha masks. ThermalVision stays fully opaque. Its old 112×102 sheet became a single 32×21 scene to fit the existing import limit. Only its derived sprite, cell, texture and canvas dimensions changed in metadata.

## References

All 72 catalogue entries keep their keys, GUIDs, fileIDs, sprite IDs, names and import options. The registry still maps BloodPact to Devil, CoinToss to CoinFlip and ManaFountain to ManaFontain. The checks above cover source files and serialized references. See [Unity checks](unity.md) for runtime evidence.
