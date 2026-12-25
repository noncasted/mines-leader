# Interactive Background — Progress Log

## Completed Steps

- **[0] Shared driver (`Global.Background`)**: created `BackgroundPulse`, `BackgroundPulseState`, `IInteractiveBackgroundDriver`, `InteractiveBackgroundDriver` with lifetime-bound cloned material cleanup (PlayMode `Object.Destroy` / EditMode `Object.DestroyImmediate`), continuous dual-phase integration, 4 concurrent radial pulse slots, `.NoAwait()`, and fail-fast validation.
- **[1] Menu migration**: refactored `MenuBackground` onto `InteractiveBackgroundDriver` preserving all tab/search/match-found visuals and removing `.Forget()`.
- **[2] Gameplay shader & material**: extended `GameplayBackground.shader` and `GameplayBackground.mat` with `_UseExternalPhase`, `_LeftPhase`, `_RightPhase`, `_LeftIntensity`, `_RightIntensity`, `_LeftDamagePulse`, `_RightDamagePulse`, `_DamageColor`, `_DamageDimColor`, 4 concurrent explosion slots (`_Explosion0..3`, `_ExplosionColor0..3`), `UNITY_UV_STARTS_AT_TOP` Y-normalization, and GLES3-safe `pow(max(..., 0.0001), ...)`.
- **[3] Scene service & board explosion event**: added `IGameFieldBackgroundView` / `GameFieldBackgroundView` (`ISceneService`) to `Game_Field.unity` and updated `ContainerGraph.AssetMap.cs`; added `BoardCellExplosion`, `IBoardCell.OnExploded`, and `IBoard.CellExploded` (forwarded in `Board.OnSetup` and `FakeBoard`).
- **[4] Gameplay background controller**: added `GameBackgroundSide`, `GameBackgroundPalette`, `IGameBackground`, `GameBackground`.
- **[5] Event subscribers & scope wiring**: added `GameBackgroundTurnReaction`, `GameBackgroundHealthReaction`, `GameBackgroundExplosionReaction`, `TutorialBackgroundTurnReaction`, and `GameBackgroundExtensions` (`AddGameBackground`, `AddTutorialBackground`); wired into `GamePlayScopeExtensions` and `TutorialScopeExtensions`.
- **[6] EditMode unit tests**: added `"Global"` reference to `GamePlay.Tests.asmdef`, `InteractiveBackgroundDriverTests` (5 tests) and `GameBackgroundReactionsTests` (4 tests).
- **[7] Verification**:
  - `audit.sh` across all touched background folders: clean (P1-P14, CODE_STYLE_FULL).
  - `tools/scripts/run-tests.sh --skip-backend`: **ALL TESTS PASSED** (`format` PASS, `generator` PASS, `unity` EditMode 982 passed / 0 failed / 47 skipped, `client` build PASS, zero shader warnings for both background shaders).
  - Captured live Unity GPU 9s demo (`docs/media/research/dynamic_backgrounds_v2/preview/unity_interactive_gameplay_demo.mp4`), visually inspected keyframes, and presented in Lightbox.
