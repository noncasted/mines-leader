## Card Use VFX

### What was done
- Implemented dedicated Apollo 12-PPU pixel-art VFX (atlases, prefabs, views, actions, DI registrations and EditMode tests) for 100% of playable cards (51/51 playable families, 67/67 playable `CardType` values including `_Max` variants; `Dud` is unplayable and injected by `SabotageDeck`).
- Preserved the two-stage board reveal cue (`ShowTargets` / custom primary cue -> `ShowCascade` secondary white outline -> `OpenCells` rupture) across every reveal card, keeping count-only neighbours distinct.
- Added HUD/player-side VFX on the `UI` overlay layer (`order = 5000`) anchored via `PlayerHudAnchor` and `GravediggerPosition`, including grave-origin recovered card spawning for `Gravedigger` and a pre-copy mirror flash for `MirrorMatch`.
- Fixed two backend confirmation payload bugs (`Dud` false `CardUse` on rejection, `TrebuchetAimer` missing `TargetPlayer`) and verified Menu preview cancellation and full client test/build gates (`198/198 GamePlay.Tests`, `ContainerGenerator.Verify`, `client.slnx`).

### Key files
- `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardBoardPlayback.cs` — shared `ShowTargets`, `ShowCascade`, `ShowReveal` and `OpenCells` board reveal sequence.
- `client/Assets/GamePlay/Cards/Entities/Actions/Common/PlayerHudAnchor.cs` — match and Menu preview HUD anchor geometry (`Center`, `King`, `Buffs`).
- `client/Assets/GamePlay/Cards/Entities/Actions/Common/CardActionSyncRegistrationExtensions.cs` — DI registration for every card action sync and injectable VFX view.
- `client/Assets/GamePlay/Cards/Entities/Actions/Hand/CardActionDraws.cs` — tracks play-driven card draws and grave-origin spawns for `Gravedigger` / `MirrorMatch`.
- `client/Assets/Common/Internal/Runtime/Catalogues/Prefabs/GamePlay.asset` & `client/Assets/GamePlay/Assets/Generated/GamePlayPrefabs.cs` — prefab catalogue for all 55 gameplay prefabs.
- `client/Assets/GamePlay/Tests/Cards/` — EditMode test suites covering board timelines, cascade separation, grave draws, HUD anchors and cancellation.

### Notes
- Board VFX prefabs render on `Field` (`order = 4`); HUD/player-side VFX prefabs render on `UI` (`order = 5000`, above dropped cards and below cards in hand).
- Every `Snapshot.Sync` runs pooled VFX views on a `lifetime.Child()` scope and checks `lifetime.IsTerminated` after awaiting `PlayCoinFlip`, `PlayDiceRoll`, or `MirrorMatch`'s pre-copy flash.
- `Snapshot` constructors must only inject Menu-safe services because `MenuCardPreviewPlayer` dispatches card previews on a shared board without live match cards.
