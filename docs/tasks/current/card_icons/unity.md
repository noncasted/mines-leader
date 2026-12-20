# Unity card icon checks

## Baseline

Unity 7000.0.0b1, WebGL target, isolated project copy. The fresh import loaded all 72 sheets from CardsIcons.asset. Each had a GUID and local file ID. The generated catalogue and its asset remained unchanged. In the copy, Unity automatically migrated importer version 2 to 3. No migration was applied to the working tree.

A temporary editor probe populated the generated CardsIconsSprites fields from the actual SpriteGroupAsset using the field-to-sheet assignments in the generated loader, then called CardsRegistry.Initialize with the project resources. All 68 CardType values resolved and all 204 prefab bindings matched the registered sprite. This test uses editor assets and bypasses bundle loading. It does not simulate a networked match.

The following grids show every CardType in ascending numeric order, eight columns per row, on a neutral backdrop. The game cards use 48 screen pixels per world unit. Each image is a direct render of a Unity preview scene.

- [Deck selection](deck_before.png) uses Menu_Deck_Card and MenuDeckCard.OnForceMove with a populated pool slot.
- [Hand](hand_before.png) uses Card_Local and CardDataView.OnSetup.
- [Opponent reveal](reveal_before.png) uses Card_Remote and CardRevealView.OnSetup followed by Reveal. The probe checked the concealed state first and the exposed front and hidden back afterwards.

All sheets use point filtering with a single mip level.

| Source | Imported rect in pixels | Pixels per unit | World bounds |
|---|---|---|---|
| Trebuchet and 68 other standard sheets | 32 × 21 | 12 | 2.67 × 1.75 |
| ChainReaction | 64 × 42 | 24 | 2.67 × 1.75 |
| Shield | 31 × 21 | 12 | 2.58 × 1.75 |
| ThermalVision | 28 × 25.5 | 3 | 9.33 × 8.50 |

The baseline ThermalVision art extends outside the frame in the hand and opponent reveal, visible in row 6, column 7. The source canvas is 112 × 102. Point filtering alone does not prevent this overspill.

## Final reimport and prefab checks

Unity synchronously reimported all 72 Aseprite sources with ForceUpdate in the isolated copy. The sprite catalogue asset, generated keys and all 72 GUID and local file ID pairs matched the baseline. After reimport all source files and metadata matched the final working tree apart from the editor's automatic importer version migration. All 72 textures used point filtering with one mip level.

| Render | Correct sprite and active image | Smallest changed pixel count in any icon crop |
|---|---:|---:|
| [Deck selection](deck_after.png) | 68/68 | 11,318 |
| [Hand](hand_after.png) | 68/68 | 7,752 |
| [Opponent reveal](reveal_after.png) | 68/68 | 7,752 |

The probe used the same ordering, prefab methods and camera as the baseline. It checked the face-down and revealed states for every opponent card. The 204 source paths matched the baseline. Comparing RGB values inside the art windows (150 × 96 pixels for deck, 128 × 78 for hand and reveal) showed changes in every crop. Each crop contained at least 11 colors. The outer four pixels of every grid slot on each side stayed clear. Visual review found no blank icons, bleed into neighboring cards, or blurred edges.

ThermalVision now imports at 32 × 21 pixels, 12 pixels per unit, with bounds of 2.67 × 1.75 world units. Its artwork stays within the card frame. ChainReaction and Shield retain their original sizes.

The existing Lockdown description shows the unresolved `{MOVES_REDUCTION}` token with the local default configuration in both runs. The icon checks did not change card text.
