---
task: interactive_background
status: done
phase: complete
created: 2026-12-25
updated: 2026-12-25
total_steps: 8
---

# Interactive Background System (Menu + Gameplay)

## Requirements

1. **Gameplay HP loss background animation**: animate the gameplay background when either player loses HP (distinct feedback on the damaged player's half — enemy left vs local player right; ignore initial sync and healing).
2. **Gameplay mine/bomb explosion background animation**: animate a pixel-art radial shockwave on the gameplay background originating from the exploded cell's screen position whenever a mine/bomb explodes on either board (covers regular mine clicks, card explosions like Bomb / Chain Reaction / Carpet Bomb / ZipZap, and Tutorial).
3. **Gameplay active-turn indication**: clearly communicate via the gameplay background whose turn it currently is (highlight active player's half, gently dim the inactive half, reset smoothly on round end / match completion).
4. **Unified background interactivity mechanism**: unify Menu background interactivity (tab transitions, matchmaking search ripple, match-found shockwave) and Gameplay background interactivity (turn highlight, HP loss, mine explosion shockwave) under one shared mechanism in code.
5. **Visual constraints (established earlier)**: 100% strict Apollo 46-color pixel art on the native 288px-tall pixel grid (`512x288` at 16:9), Bayer 4x4 ordered dithering, calm and non-distracting during play, zero GLES3/WebGL shader warnings.

## Documentation Map

- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P1-P14 hard rules
- `tools/framework/.claude/docs/ARCHITECTURE_PATTERNS.md` — C-LAY, C-DI, C-SC, C-LT, C-RX, C-VW, C-API
- `tools/framework/.claude/docs/GAMEPLAY_ARCHITECTURE.md` — Gameplay assembly layout, features, services
- `.agents/docs/GAMEPLAY.md` — Board, cell, explosion, and round flow
- `.agents/docs/TESTING.md` — EditMode tests and `tools/scripts/run-tests.sh`

## Audit

Confirmed findings from `.claude/skills/code-audit/audit.sh` over the touched area (`Menu/Background`, `Menu/Navigation`, `Menu/Play`, `GamePlay/Loop`, `GamePlay/Boards/Cells`, `GamePlay/Services`, `Common/Rendering`):

| File | Lines | Problem | Principle | Step / outside the task |
|------|-------|---------|-----------|-------------------------|
| `client/Assets/Menu/Background/MenuBackground.cs` | 150 | Uses `.Forget()` instead of `.NoAwait()`; duplicates material clone, phase integration, exponential easing, and pulse timing that Gameplay also needs | C-API-1, P13, P14 | Fixed when refactoring `MenuBackground` onto `InteractiveBackgroundDriver` |
| `client/Assets/GamePlay/Assets/Scenes/Game_Field.unity` (`Background`) | — | `Background/Canvas/Left` and `Right` have no `ISceneService` / bindings component; runtime code cannot reach their `Image`s without `GameObject.Find` | P3, C-SC-1, C-SC-2 | Fixed by adding `GameFieldBackgroundView` (`ISceneService`) + `Scan services` + asset map update |
| `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs` | 33 | 3 top-level types in one file (`IBoardCell`, `CellExplosionType`, `BoardCellExtensions`) | P11 | Outside the task |
| `client/Assets/GamePlay/Loop/Context/MatchEventLoop.cs`, `GameCallbacks.cs`, `GameState.cs` | 30-110 | Multiple top-level callback/state types in one file | P11 | Outside the task |
| `client/Assets/GamePlay/Services/Sync/*.cs` & `GameServicesInitializer.cs` | — | Utility folder `GamePlay/Services/` references feature types (`IBoard`, `IGameContext`, `ICard`) | P14 | Outside the task (existing Sync architecture) |
| `client/Assets/GamePlay/Services/FloatingText/GameFloatingTextRequest.cs` | 45 | Public mutable fields | P6 | Outside the task |

### Dependency hierarchy

As is:
- `Menu/Common` (`MenuScopeExtensions`) -> `Menu/Navigation`, `Menu/Play` -> `Menu/Background` (self-contained material/phase/pulse loop)
- `GamePlay/Loop` (`GamePlayScopeExtensions`) -> `GameRoundVisuals` (`IRoundChanged`), `Boards` (`Board`, `CellView`), `Players` (`PlayerHealth`); no interactive gameplay background service exists

As planned (P14 top-down, zero upward or sibling coupling):
- **Roots / composers**: `MenuScopeExtensions` (`Menu`), `GamePlayScopeExtensions` + `TutorialScopeExtensions` (`GamePlay`)
- **Feature layer**:
  - `Menu/Background` (`MenuBackground`, `MenuBackgroundTheme`) -> calls `InteractiveBackgroundDriver`
  - `GamePlay/Background` (`GameBackgroundExtensions` composer -> `GameBackground` + `GameFieldBackgroundView` + 3 single-purpose subscribers: `GameBackgroundTurnReaction`, `GameBackgroundHealthReaction`, `GameBackgroundExplosionReaction`) -> subscribes downward to `IRoundChanged`/`IMatchCompleted`, `IPlayersCreated` (`IPlayerHealth.Current`, `IBoard.CellExploded`), `IGameCamera`, and drives `InteractiveBackgroundDriver`
- **Shared utility layer (`/Common/`)**:
  - `Common/Global/Background` (`InteractiveBackgroundDriver`, `BackgroundPulse`) -> knows zero game features (`Menu` or `GamePlay`)
  - `Common/Rendering` (`MenuBackground.shader`, `GameplayBackground.shader`)

## Folder tree

```text
client/Assets/
  Common/
    Rendering/
      MenuBackground.shader                 (existing)
      MenuBackground.mat                    (existing)
      GameplayBackground.shader             (existing — add turn emphasis, HP hit flash, radial explosion wave uniforms)
      GameplayBackground.mat                (existing — default interactive uniform values)
    Global/
      Background/                           (new — shared interactive background utility under /Common/, P14)
        BackgroundPulse.cs                  (new — readonly struct: origin UV, color, radius, duration)
        BackgroundPulseState.cs             (new — internal active pulse slot updated by driver)
        IInteractiveBackgroundDriver.cs     (new — unified runtime driver contract)
        InteractiveBackgroundDriver.cs      (new — material clone & lifetime cleanup, phase integration, easing, pulse slots)
  Menu/
    Background/                             (existing feature folder)
      MenuTab.cs                            (existing)
      IMenuBackground.cs                    (existing)
      MenuBackgroundTheme.cs                (existing)
      MenuBackground.cs                     (existing — refactored onto InteractiveBackgroundDriver + .NoAwait())
  GamePlay/
    Background/                             (new feature folder in GAMEPLAY_ARCHITECTURE.md <Feature>/ cell)
      Definitions/
        GameBackgroundSide.cs               (new — enum: None, Opponent, Self)
        GameBackgroundPalette.cs            (new — Apollo color/timing presets for turn, damage, mine/zipzap explosions)
      Services/
        IGameFieldBackgroundView.cs         (new — scene binding interface exposing Left/Right Images)
        GameFieldBackgroundView.cs          (new — MonoBehaviour ISceneService on Game_Field Background, C-SC-1/C-SC-2)
        IGameBackground.cs                  (new — intent API: SetActiveTurn, TriggerDamage, TriggerExplosion)
        GameBackground.cs                   (new — maps gameplay intents to InteractiveBackgroundDriver & shader uniforms)
        GameBackgroundTurnReaction.cs       (new — IRoundChanged, IMatchCompleted -> SetActiveTurn)
        GameBackgroundHealthReaction.cs     (new — IPlayersCreated -> advises Health.Current -> TriggerDamage on decrease)
        GameBackgroundExplosionReaction.cs  (new — IPlayersCreated -> advises Board.CellExploded -> TriggerExplosion at cell viewport UV)
        GameBackgroundExtensions.cs         (new — composer AddGameBackground())
    Boards/
      Cells/
        BoardCellExplosion.cs               (new — readonly struct: Position, WorldPosition, CellExplosionType)
        IBoardCell.cs                       (existing — add read-only IViewableDelegate<CellExplosionType> Exploded)
        CellView.cs                         (existing — fire Exploded inside Explode())
      Root/
        IBoard.cs                           (existing — add IViewableDelegate<BoardCellExplosion> CellExploded)
        Board.cs                            (existing — forward cell Exploded events to CellExploded on lifetime)
    Loop/
      GamePlayScopeExtensions.cs            (existing — wire builder.AddGameBackground())
    Tutorial/
      Services/
        TutorialScopeExtensions.cs          (existing — wire builder.AddGameBackground())
    Tests/
      Background/                           (new — EditMode unit tests, P10)
        InteractiveBackgroundDriverTests.cs (new)
        GameBackgroundReactionsTests.cs     (new)
```

Reasons for folders outside `GAMEPLAY_ARCHITECTURE.md` entity cells:
- `Common/Global/Background/`: shared utility referenced by both `Menu` and `GamePlay` assemblies (`Global.asmdef` is already referenced by both and marked as utility `/Common/` in `.claude/code-audit.json`), preventing duplication of material cloning, phase integration, easing, and timed pulse slots (P13, P14).
- `GamePlay/Background/` omits `Entity/`: the match background is a single scene-bound visual service (`Game_Field.unity`), not a spawned/pooled world entity.

Approved: 2026-12-25

### User decisions
- **Folder tree**: approved as designed (`Common/Global/Background/` shared driver + `GamePlay/Background/{Definitions,Services}/` feature + `IBoard.CellExploded` event).
- **Active-turn style**: dim inactive half (~35%) + slightly livelier wave on active player's half.
- **Tutorial coverage**: enabled in both PvP / vs-bot matches and Tutorial.

## Behaviour changes

- **Gameplay turn visual**: active player's half of the duel lattice smoothly brightens slightly and runs slightly livelier waves while the inactive half gently dims (~35% lower lattice accent), resetting to neutral on match end.
- **Gameplay HP loss visual**: when a player's `Health.Current` decreases (damage taken, ignoring initial sync and healing), a crisp pixel-dithered crimson/amber damage pulse sweeps across that player's half of the background.
- **Gameplay mine/bomb explosion visual**: when any cell explodes (`Mine` or `ZipZap`, whether via click, card, or tutorial), a pixel-dithered radial shockwave ring expands across the diamond lattice centered on the exploded cell's exact screen position (`Mine`: warm ember-orange `#cf573c`/`#da863e`; `ZipZap`: electric cyan `#73bed3`/`#a4dddb`).
- **Menu background**: visually preserved (100% identical look and transitions), refactored internally to share `InteractiveBackgroundDriver` with Gameplay.

## Risks

- **C-SC-2 bootstrap order**: adding `GameFieldBackgroundView` (`ISceneService`) to `Game_Field.unity` requires updating `ContainerGraph.AssetMap.cs` (via Unity `Assets/Scan services` / container generator) before compiling constructor dependencies on `IGameFieldBackgroundView`, otherwise `CINGR003` fails the build.
- **Tutorial scope compatibility**: `TutorialScopeExtensions` does not register `MatchEventLoop` (`IRoundChanged` / `IPlayersCreated`); `GameBackground` must cleanly handle Tutorial (either optional/separate registration or subscribing via `IGameContext` / wiring `TutorialLoop`) without breaking `ContainerGenerator.Verify`.
- **Simultaneous explosions (Chain Reaction / Carpet Bomb)**: multiple cells can explode within the same second; `InteractiveBackgroundDriver` should support at least 4 concurrent radial pulse slots (`float4 _Pulse0..3` in HLSL) so rapid chain explosions overlap smoothly instead of cutting each other off.
- **Linear color space & WebGL GLES3**: all pulse/tint colors must be passed via shader `Color` properties (auto sRGB->Linear) and `pow` bases clamped with `max(..., 0.0001)`.

## Questions to the user

*(All resolved — see User decisions above.)*

## Architecture check

- **P1 (One thing - one class, composer on top)** — `InteractiveBackgroundDriver` handles driver mechanics, `GameBackground` handles shader mapping, 3 dedicated reaction classes handle Turn / Health / Explosion independently, `GameBackgroundExtensions` composes them.
- **P2 (Subscribe, do not poll)** — `IRoundChanged`, `IMatchCompleted`, `IPlayerHealth.Current.Advise`, `IBoard.CellExploded.Advise`, all bound to scoped `IReadOnlyLifetime`.
- **P3 (Views are prefabs / scene bindings)** — `GameFieldBackgroundView` (`ISceneService`) exposes serialized `_left`/`_right` `Image`s from `Game_Field.unity`; zero `GameObject.Find` or `new GameObject`.
- **P4 (Data is assets / references)** — Apollo colors kept as explicit structured presets (`GameBackgroundPalette` / `MenuBackgroundTheme`) and shader properties on `.mat` assets; no string/index lookups.
- **P5 (Network ids)** — n/a (pure client-side visuals, no protocol changes).
- **P6 (Data changes only through methods)** — `readonly struct` value types (`BackgroundPulse`, `BoardCellExplosion`), intent methods only (`SetActiveTurn`, `TriggerDamage`, `TriggerExplosion`, `TriggerPulse`), zero public setters.
- **P7 (ECS)** — n/a (single background surface with 4 fixed shader pulse slots).
- **P8 (Fail fast)** — `InteractiveBackgroundDriver` throws `InvalidOperationException` if template material is null or lacks expected properties; no silent fallbacks.
- **P9 (Separate roots per variant)** — n/a for background surface itself; player sides are modeled explicitly via `GameBackgroundSide` without `if (IsLocal)` branching inside shared entities.
- **P10 (Tests & behaviour proven)** — EditMode tests (`InteractiveBackgroundDriverTests`, `GameBackgroundReactionsTests`) + real Unity GPU animation capture verified in Lightbox.
- **P11 (Small classes, small files)** — 1 top-level type per file, every file <150 lines.
- **P12 (Folders by feature, no clutter)** — `Common/Global/Background/` (shared utility), `Menu/Background/` (Menu feature), `GamePlay/Background/{Definitions,Services}/` (Gameplay feature).
- **P13 (No dead or duplicated code)** — `MenuBackground` refactored onto `InteractiveBackgroundDriver`, removing duplicated material/phase/easing/pulse code.
- **P14 (Top-down dependency direction)** — `Loop`/`Menu` composers -> `GamePlay/Background` & `Menu/Background` features -> `Common/Global/Background` utility; `Boards`/`Players` expose events only and know nothing about `Background`.

## Plan

### Step [0] — Baseline & shared driver contract tests
- **Status**: `[x] done`
- **Goal**: Establish the shared utility contract (`Global.Background`) and unit test coverage for phase integration, exponential easing, and multi-slot radial pulses before refactoring Menu and adding Gameplay reactions (P10, P13, P14).
- **How**:
  - Create `BackgroundPulse` (`readonly struct`), `BackgroundPulseState`, `IInteractiveBackgroundDriver`, and `InteractiveBackgroundDriver` in `client/Assets/Common/Global/Background/` (material clone on `IReadOnlyList<Image>`, `lifetime.Listen(() => Object.Destroy(...))`, continuous phase accumulation, scalar/color exponential easing, 4 concurrent pulse slots, `.NoAwait()` on `IUpdater.RunUpdateAction`) (P1, P6, P8, P13, P14; C-LT-1, C-API-1).
  - Add `InteractiveBackgroundDriverTests` covering: phase advances continuously without jump on speed change, exponential easing converges smoothly, 4 concurrent pulses tick `0 -> 1` and expire cleanly, null/invalid template material throws `InvalidOperationException` (P8, P10).
- **Check**: `tools/scripts/run-tests.sh --skip-backend` (or targeted EditMode filter `InteractiveBackgroundDriverTests`) passes; grep confirms zero game-feature namespace imports in `Common/Global/Background/` (P14).
- **Files**:
  - `client/Assets/Common/Global/Background/BackgroundPulse.cs` [new]
  - `client/Assets/Common/Global/Background/BackgroundPulseState.cs` [new]
  - `client/Assets/Common/Global/Background/IInteractiveBackgroundDriver.cs` [new]
  - `client/Assets/Common/Global/Background/InteractiveBackgroundDriver.cs` [new]
  - `client/Assets/GamePlay/Tests/Background/InteractiveBackgroundDriverTests.cs` [new]
- **Depends on**: none
- **Blocks**: [1], [4]

### Step [1] — Refactor MenuBackground onto unified driver
- **Status**: `[x] done`
- **Goal**: Migrate `MenuBackground` to use `InteractiveBackgroundDriver` so Menu and Gameplay share one interactivity mechanism, and fix `.Forget()` -> `.NoAwait()` (P13, P14; C-API-1).
- **How**:
  - Replace manual material cloning, lifetime destroy, phase/pulse ticking, and color lerping in `MenuBackground` with `InteractiveBackgroundDriver` calls while keeping `IMenuBackground` (`SetTab`, `SetSearching`, `TriggerMatchFound`) and `MenuBackgroundTheme` unchanged visually.
  - Ensure zero `.Forget()` remains in `Menu/Background/`.
- **Check**: `client/client.slnx` compiles with zero new warnings; `MenuBackground` is <100 lines and delegates driver mechanics cleanly (P11, P13).
- **Files**:
  - `client/Assets/Menu/Background/MenuBackground.cs`
- **Depends on**: [0]
- **Blocks**: [7]

### Step [2] — Extend GameplayBackground shader & material with interactive uniforms
- **Status**: `[x] done`
- **Goal**: Add strict Apollo pixel-art turn dim/boost, per-side HP-loss pulse, and 4 concurrent radial explosion shockwaves to `GameplayBackground.shader` and `.mat` (P4, P8).
- **How**:
  - Add uniforms to `GameplayBackground.shader` (`UnityPerMaterial` CBUFFER):
    - `_LeftPhase`, `_RightPhase` (independent continuous phase per side so the active side's wave runs livelier without phase jumps)
    - `_LeftIntensity`, `_RightIntensity` (smoothly drives inactive side ~0.65 dim vs active side 1.0 full intensity)
    - `_LeftDamagePulse`, `_RightDamagePulse` (`0..1` hit flash & ripple across the damaged side) + `_DamageColor` (Apollo crimson/amber)
    - `_Explosion0..3` (`float4(uv.x, uv.y, progress, radius)`) and `_ExplosionColor0..3` (`Mine`: `#cf573c`/`#da863e`, `ZipZap`: `#73bed3`/`#a4dddb`) rendered strictly through Bayer 4x4 ordered dithering on the native 288px grid
  - Clamp all `pow` bases with `max(..., 0.0001)` for zero GLES3/WebGL warnings.
  - Add default neutral property values to `GameplayBackground.mat` so EditMode preview looks identical to the approved G3 look.
- **Check**: Unity shader compilation logs zero errors and zero GLES3 warnings for `Game/UI/GameplayDuelLattice`.
- **Files**:
  - `client/Assets/Common/Rendering/GameplayBackground.shader`
  - `client/Assets/Common/Rendering/GameplayBackground.mat`
- **Depends on**: none
- **Blocks**: [4], [7]

### Step [3] — Add GameFieldBackgroundView scene service & Board explosion event
- **Status**: `[x] done`
- **Goal**: Expose `Game_Field.unity` background `Image`s via `ISceneService` (no `GameObject.Find`, P3) and expose a downward-safe read-only `CellExploded` event on `IBoard` (P2, P14).
- **How**:
  - Create `IGameFieldBackgroundView` and `GameFieldBackgroundView : MonoBehaviour, ISceneService` in `GamePlay/Background/Services/` with serialized `Image _left` and `Image _right`; attach it to `Background` in `Game_Field.unity` and update `ContainerGraph.AssetMap.cs` (`C-SC-1`, `C-SC-2`).
  - Create `BoardCellExplosion` (`readonly struct`: `Position`, `WorldPosition`, `CellExplosionType`) in `GamePlay/Boards/Cells/`.
  - Add `IViewableDelegate<CellExplosionType> Exploded` on `IBoardCell` / `CellView` (invoked inside `CellView.Explode`), and forward it in `Board.OnSetup(lifetime)` to `IViewableDelegate<BoardCellExplosion> CellExploded` on `IBoard` / `Board` (P2, P6, P14; C-LT-1, C-RX-1).
- **Check**: `ContainerGenerator.Verify` passes with `GameFieldBackgroundView` registered in `Game_Field` asset map; grep confirms `Boards/` has zero references to `Background` (P14; C-SC-2).
- **Files**:
  - `client/Assets/GamePlay/Background/Services/IGameFieldBackgroundView.cs` [new]
  - `client/Assets/GamePlay/Background/Services/GameFieldBackgroundView.cs` [new]
  - `client/Assets/GamePlay/Assets/Scenes/Game_Field.unity`
  - `client/Assets/Common/Internal/Runtime/Tools/Container/ContainerGraph.AssetMap.cs`
  - `client/Assets/GamePlay/Boards/Cells/BoardCellExplosion.cs` [new]
  - `client/Assets/GamePlay/Boards/Cells/IBoardCell.cs`
  - `client/Assets/GamePlay/Boards/Cells/CellView.cs`
  - `client/Assets/GamePlay/Boards/Root/IBoard.cs`
  - `client/Assets/GamePlay/Boards/Root/Board.cs`
- **Depends on**: none
- **Blocks**: [4], [5]

### Step [4] — Implement Gameplay Background definitions and controller
- **Status**: `[x] done`
- **Goal**: Implement `GameBackground` driving `GameplayBackground.shader` via `InteractiveBackgroundDriver` with clean intent methods (P1, P6, P8, P14).
- **How**:
  - Create `GameBackgroundSide` (`None`, `Opponent`, `Self`) and `GameBackgroundPalette` (Apollo colors, speeds, dim factor `0.65f`, pulse durations/radii) under `GamePlay/Background/Definitions/` (P4, P6).
  - Create `IGameBackground` and `GameBackground : IGameBackground, IScopeSetup` under `GamePlay/Background/Services/`:
    - Uses `InteractiveBackgroundDriver` bound to `IGameFieldBackgroundView.Left` and `Right`
    - `SetActiveTurn(side)`: sets target intensities (`1.0f` active vs `0.65f` inactive, `1.0f`/`1.0f` on `None`) and wave speeds (`1.25f` active vs `0.85f` inactive)
    - `TriggerDamage(side)`: triggers side damage pulse (`0 -> 1`)
    - `TriggerExplosion(side, screenUv, type)`: pushes a radial shockwave slot at `screenUv` with `Mine` or `ZipZap` Apollo color
- **Check**: Compiles cleanly, <150 lines per file, fail-fast on missing shader properties (P8, P11).
- **Files**:
  - `client/Assets/GamePlay/Background/Definitions/GameBackgroundSide.cs` [new]
  - `client/Assets/GamePlay/Background/Definitions/GameBackgroundPalette.cs` [new]
  - `client/Assets/GamePlay/Background/Services/IGameBackground.cs` [new]
  - `client/Assets/GamePlay/Background/Services/GameBackground.cs` [new]
- **Depends on**: [0], [2], [3]
- **Blocks**: [5], [6]

### Step [5] — Implement Gameplay event subscribers and feature composer (PvP + Tutorial)
- **Status**: `[x] done`
- **Goal**: Wire Turn, HP Loss, and Board Explosion signals via 3 independent single-purpose subscribers and one `AddGameBackground()` composer (P1, P2, P12, P14).
- **How**:
  - Create `GameBackgroundTurnReaction : IRoundChanged, IMatchCompleted` (maps `player == Self / Other / null` -> `SetActiveTurn`, resets on match completed) (P1, P2).
  - Create `GameBackgroundHealthReaction : IPlayersCreated` (subscribes to `self.Health.Current` and `other.Health.Current` with `Advise(lifetime, ...)`, tracks previous HP, triggers `TriggerDamage` strictly on HP decrease — ignoring initial sync and healing) (P1, P2; C-LT-1, C-RX-2).
  - Create `GameBackgroundExplosionReaction : IPlayersCreated` (subscribes to `self.Board.CellExploded` and `other.Board.CellExploded` on `lifetime`, projects `WorldPosition` via `IGameCamera.Camera.WorldToViewportPoint`, calls `TriggerExplosion`) (P1, P2; C-LT-1).
  - Create `GameBackgroundExtensions` with `AddGameBackground()` (PvP/vs-bot) and `AddTutorialBackground()` (or unified `AddGameBackground()` + Tutorial player/turn wiring so Tutorial gets player-side highlight + explosion shockwaves cleanly without missing `MatchEventLoop` dependencies) (P1, P14; C-DI-1).
  - Register in `GamePlayScopeExtensions.Construct` and `TutorialScopeExtensions.Construct`.
- **Check**: `ContainerGenerator.Verify` passes for both PvP and Tutorial scopes; zero polling in any subscriber (P2; C-DI-1).
- **Files**:
  - `client/Assets/GamePlay/Background/Services/GameBackgroundTurnReaction.cs` [new]
  - `client/Assets/GamePlay/Background/Services/GameBackgroundHealthReaction.cs` [new]
  - `client/Assets/GamePlay/Background/Services/GameBackgroundExplosionReaction.cs` [new]
  - `client/Assets/GamePlay/Background/Services/GameBackgroundExtensions.cs` [new]
  - `client/Assets/GamePlay/Loop/GamePlayScopeExtensions.cs`
  - `client/Assets/GamePlay/Tutorial/Services/TutorialScopeExtensions.cs`
- **Depends on**: [3], [4]
- **Blocks**: [6], [7]

### Step [6] — EditMode unit tests for Gameplay background reactions
- **Status**: `[x] done`
- **Goal**: Prove turn highlighting, HP-loss-only filtering (ignoring initial sync & heal), and mine/zipzap explosion forwarding via automated EditMode tests (P10).
- **How**:
  - Create `GameBackgroundReactionsTests` testing:
    - `GameBackgroundTurnReaction`: self turn -> `Self`, opponent turn -> `Opponent`, null/match end -> `None`
    - `GameBackgroundHealthReaction`: initial HP set does NOT trigger damage; HP decrease triggers `TriggerDamage(side)`; HP increase (Medic heal) does NOT trigger damage
    - `GameBackgroundExplosionReaction`: `Board.CellExploded` triggers `TriggerExplosion` with expected side, viewport UV, and `CellExplosionType`
- **Check**: `tools/scripts/run-tests.sh --skip-backend` passes with all new tests green.
- **Files**:
  - `client/Assets/GamePlay/Tests/Background/GameBackgroundReactionsTests.cs` [new]
- **Depends on**: [4], [5]
- **Blocks**: [7]

### Step [7] — Full test gate and Unity GPU visual verification in Lightbox
- **Status**: `[x] done`
- **Goal**: Verify formatting, container generation, all EditMode tests, client analyzers, and visually prove the live Unity GPU animations (turn switch, HP loss hit, mine/zipzap explosion shockwaves) in Lightbox (P10).
- **How**:
  - Run `tools/scripts/run-tests.sh --skip-backend` and verify zero shader warnings in `unity.log` and zero new FWR warnings.
  - Capture a real Unity GPU animated demo video (`Game_Field.unity` + `Game_Overlay.unity`) cycling through: Own Turn -> Mine Explosion shockwave -> Own HP Loss flash -> Opponent Turn -> Opponent ZipZap Explosion -> Opponent HP Loss, and present it in Lightbox via `lightbox-show`.
  - Update `interactive_background_progress.md` and `interactive_background_result.md`.
- **Check**: `ALL TESTS PASSED` from `run-tests.sh --skip-backend`; live Unity GPU video inspected and shown in Lightbox.
- **Files**:
  - `docs/tasks/current/interactive_background/interactive_background_progress.md`
  - `docs/tasks/current/interactive_background/interactive_background_result.md`
- **Depends on**: [1], [2], [5], [6]
- **Blocks**: none
