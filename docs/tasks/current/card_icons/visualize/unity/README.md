# Final reviewed icons in Unity

Unity 7000.0.0b1 reimported all 72 Aseprite sources synchronously in an isolated copy using the WebGL target. The generated catalogue and keys remained byte-identical. All 72 GUID and local file ID pairs matched the baseline. The source files and importer settings matched the final working tree, with only the editor's automatic importer version migration from 2 to 3 in the copy. All sheets used point filtering with a single mip level.

## Prefab renders

Each grid is in ascending CardType order, eight columns per row. The [binding report](bindings.csv) contains each source hash, imported identifiers and changed RGB pixel counts relative to the original, pre-redraw art.

| Context | Original | Reviewed | Correct active sprites | Changed | Restored |
|---|---|---|---:|---:|---:|
| Deck selection | [Before](../../deck_before.png) | [Final](deck.png) | 68/68 | 66 | 2 |
| Hand | [Before](../../hand_before.png) | [Final](hand.png) | 68/68 | 66 | 2 |
| Opponent reveal | [Before](../../reveal_before.png) | [Final](reveal.png) | 68/68 | 66 | 2 |

Bloodhound and Bloodhound_Max match the original source hashes in [inventory.csv](../../inventory.csv) and show zero changed pixels in all three art windows. The other 66 icons each changed by at least 11,833 pixels in a 150 × 96 deck crop and 7,752 pixels in each 128 × 78 gameplay crop. All 204 windows contained at least 11 colors. The four-pixel margins of each grid slot stayed clear. The visual check found no blank or blurred icons, clipping at the frame, or bleed into neighboring cards.

ThermalVision now fits the same 2.67 × 1.75 world-space bounds as Trebuchet at 32 × 21 pixels and 12 PPU. ChainReaction retains 64 × 42 at 24 PPU. Shield retains 31 × 21 at 12 PPU.

## Scope

The editor probe used the [same prefab methods and camera](../../unity.md) as the original capture. It loaded actual catalogue sprites into the generated fields, initialized CardsRegistry, and checked each bound sprite in Menu_Deck_Card, Card_Local and Card_Remote. It verified the remote card was face down before Reveal and face up afterwards. These preview scenes bypass bundle loading and multiplayer play. The existing Lockdown description still displays the unresolved `{MOVES_REDUCTION}` token with the local default configuration.
