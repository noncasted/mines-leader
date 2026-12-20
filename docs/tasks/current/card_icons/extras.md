# Card icon inventory before replacement

[Source sheet](before.png) · [Full inventory](inventory.csv)

## Binding checks

All 68 values in `shared/Domain/CardType.cs` (52 base entries and 16 Max entries) have one entry in `client/Assets/Common/Resources/cards-info.json` and one distinct key in `client/Assets/Meta/Registries/Cards/CardsRegistry.cs`. All 72 public properties in `client/Assets/Common/Internal/Runtime/Catalogues/Sprites/CardsIconsSprites.cs` have sheet lookups and serialized entries in the adjacent `CardsIcons.asset`. Each entry has one nonzero fileID and a unique GUID that resolves to an Aseprite source in `client/Assets/Art/Cards/Icons/`. Each animated sprite ID matches its importer cell ID. These checks cover serialized data before reimport. Unity must still resolve the fileIDs after reimport.

| CardType | Public key | Imported sprite name | Source |
|---|---|---|---|
| BloodPact | Devil | BloodPactDevil | BloodPact.aseprite |
| CoinToss | CoinFlip | CoinFlip | CoinToss.aseprite |
| ManaFountain | ManaFontain | ManaFontain | ManaFountain.aseprite |

The other public keys equal their CardType with underscores removed. All 68 active source stems match the exact CardType, including underscores.

## Extra sources retained

The four GUIDs occur only in their own importer metadata and the sprite catalogue within `client/Assets`. A symbol search found no card consumer of these four keys outside the generated catalogue. The catalogue still loads them. Keep these assets and their public keys intact.

| Source | Key | Role |
|---|---|---|
| Gravedigger_Max.aseprite | GravediggerMax | Alternate upgrade art. Only Gravedigger has an enum value and registry entry. |
| HandScramble_Max.aseprite | HandScrambleMax | Alternate upgrade art. Only HandScramble has an enum value and registry entry. |
| Mobilization.aseprite | Mobilization | Alternate art sharing a display name with Scavenger. The JSON row named Mobilization has type Scavenger and resolves to Scavenger.aseprite. |
| ThermalVision_V2.aseprite | ThermalVisionV2 | Alternate 32×21 art. The base and upgraded cards resolve to ThermalVision.aseprite and ThermalVision_Max.aseprite respectively. |

## Baseline and export

Aseprite 1.3.18.6 rendered the first and only frame of each source in RGB mode to preserve blend modes on indexed layers. The sheet shows the nontransparent bounds, fitted within 160×105 using nearest-neighbor sampling. It is a source comparison, independent of Unity rendering. The CSV records canvas dimensions, color depth, top-left bounds offset, visible rectangle, alpha counts inside it, import settings and SHA-256 digests. Treat fileIDs as strings when importing into spreadsheet software.

- The base and Max images of MinefieldScout have identical visible RGBA hashes. The same holds for FogOfWar. The remaining 64 active images are distinct.
- 65 active rectangles measure 32×21. ChainReaction measures 64×42 at 24 PPU. Shield measures 31×21. ThermalVision measures 112×102 despite its default texture size limit of 32. All except ChainReaction use 12 PPU.
- Point filtering, disabled mipmaps and uncompressed default textures apply throughout. 26 active rectangles have transparent pixels, including 64 in Frost and two each in the other 25. No partially transparent pixels were found.
- `client/Assets/Common/Internal/Editor/Tools/CardIconsExporter.cs` reads a per-card `icon` field and searches under `Assets/Common/Resources`. None of the 68 current JSON rows supplies that field. Running that exporter would skip every entry. This inventory follows the same CardType labels and uses the registry and catalogue for source resolution.
