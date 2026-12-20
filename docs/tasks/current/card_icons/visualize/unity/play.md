# Play Mode verification of the reviewed icons

[Live hand in the game camera](play.png) · [Expected source hashes and sprite identities](bindings.csv)

Unity 7000.0.0b1 ran the current working tree in an isolated editor copy. Opening `Assets/GamePlay/Assets/Scenes/Game_Field.unity` in Play Mode started `GameMock` and a bot match through the running local cluster. The first launch used the project's Production editor setting and received WebSocket close code 4001 (client outdated). Only the disposable copy was switched to the existing Local environment on port 7301. Protocol checks remained enabled.

- The normal bootstrap loaded all 72 sheets through `StartupAssetsPreload` and the generated `Sprites.CardsIcons` group. In editor Play Mode the framework uses `EditorContentSource`.
- A temporary editor probe resolved the existing `ICardsRegistry` through a live hand card's container. It did not initialize a separate registry or assign catalogue fields. All 68 registered sprites belonged to the loaded group and used point filtering with a single mip level.
- Every registered path, GUID and local file ID matched the reviewed table. All 68 source hashes matched the reviewed files and the working tree, including SoulLink, MirrorMatch and DimensionRift. The generated catalogue and keys matched the project.
- Six face-up local cards had active image objects and enabled renderers bound to their registered sprites. From left to right the hand shows Trebuchet, ZipZap, ZipZap, ChainReaction, Bloodhound and Sonar. The screenshot is a direct 640 × 480 render of the running match's `Camera_Game` in batch mode. The normal hand layout overlaps the edges of neighboring cards.

This check covers local editor gameplay. It does not validate built WebGL bundles or a production deployment.
