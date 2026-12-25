# Interactive Background — Result

## Summary

Menu and Gameplay background interactivity are now unified under a single shared runtime driver (`Global.Background.InteractiveBackgroundDriver`), and the Gameplay background reacts live to active turns, HP loss, and board mine/ZipZap explosions in both PvP/vs-bot matches and Tutorial.

## Architecture Overview

- **Shared utility (`client/Assets/Common/Global/Background/`)**:
  - `InteractiveBackgroundDriver`: owns cloned `Material` lifecycle (destroyed on scope `IReadOnlyLifetime`), continuous primary/secondary phase accumulation without jumps on speed changes, and 4 concurrent radial pulse slots (`BackgroundPulse` / `BackgroundPulseState`).
- **Menu feature (`client/Assets/Menu/Background/`)**:
  - `MenuBackground`: refactored onto `InteractiveBackgroundDriver` with `.NoAwait()`.
- **Gameplay feature (`client/Assets/GamePlay/Background/`)**:
  - `GameFieldBackgroundView` (`ISceneService` on `Game_Field.unity` `Background`): binds `Left` and `Right` background `Image`s with no `GameObject.Find`.
  - `GameBackground`: maps `SetActiveTurn`, `TriggerDamage`, and `TriggerExplosion` onto `InteractiveBackgroundDriver` and `GameplayBackground.shader`.
  - `GameBackgroundTurnReaction`: subscribes to `IRoundChanged` and `IMatchCompleted` (dims inactive half to `0.62`, boosts active half to `1.0` with livelier wave speed, resets to neutral on match end).
  - `GameBackgroundHealthReaction`: subscribes to `ILocalPlayerCreated` / `IRemotePlayerCreated` -> `Health.Current.Advise(lifetime, ...)`; flashes damage strictly on HP decrease (ignores initial sync and healing).
  - `GameBackgroundExplosionReaction`: subscribes to `ILocalPlayerCreated` / `IRemotePlayerCreated` -> `Board.CellExploded.Advise(lifetime, ...)`; projects exploded cell world position to viewport UV and fires radial shockwaves (`Mine` ember-orange `#cf573c`, `ZipZap` electric cyan `#73bed3`).
  - `TutorialBackgroundTurnReaction`: highlights player side in Tutorial.
  - `GameBackgroundExtensions`: composes `AddGameBackground()` (PvP / vs-bot) and `AddTutorialBackground()` (Tutorial).
- **Board event (`client/Assets/GamePlay/Boards/`)**:
  - `BoardCellExplosion`, `IBoardCell.OnExploded`, `IBoard.CellExploded` — downward-only event with zero dependency on `Background`.

## Verification

- `tools/scripts/run-tests.sh --skip-backend`: **ALL TESTS PASSED** (format, ContainerGenerator.Verify, Unity EditMode 982/0/47 including 9 new background tests, client build, zero shader warnings).
- Live Unity GPU animation capture: `docs/media/research/dynamic_backgrounds_v2/preview/unity_interactive_gameplay_demo.mp4` (verified visually and shown in Lightbox).
