---
task: webgl_rendering_integration
status: pending
phase: brief
created: 2026-12-25
updated: 2026-12-25
total_steps: 5
completed_steps: []
blocked_steps: []
---

## Task: Integrate Framework Zero-Alloc WebGL Core & `client/modules/rendering` (`QuadMesh`) into `mines-leader`

### What I want

Adopt the framework's new WebGL IL2CPP (`Optimize Size`) core/network optimizations and the optional `client/modules/rendering` (`com.noncasted.framework.rendering`) module in `mines-leader`, guided strictly by real WebGL stand measurements (before/after frame time, draw calls, GC/heap allocations, and WASM download size).

Specifically:
1. **Update `tools/framework` submodule** once the framework changes are committed/released, bringing in the zero-alloc WebGL IL2CPP optimizations (`ScopeBuild` -23.1%, `Updater` -21.3%, `EventSource` -29.5%, `ViewableProperty` -48.2% / 0 B alloc, `Lifetime` -65.8%, `WebRtcFraming` -45.3% / -40.4% heap, WASM br -0.66 KiB) and the new `com.noncasted.framework.rendering` module. Note: `mines-leader` has 0 custom `IWebRtcPeer`/`IWebRtcChannels`/`WebRtcFraming` callers, so the `BREAKING:` WebRTC `ReadOnlySpan<byte>` change requires no game-code migration.
2. **Wire `com.noncasted.framework.rendering` & WebGL shader/stripping contracts**:
   - Add `"com.noncasted.framework.rendering": "file:../../tools/framework/client/modules/rendering"` to `client/Packages/manifest.json`.
   - Add `Mesh Advanced Editing API` next to `Mesh Script Bindings` in `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset` (required for `QuadMesh` on WebGL).
   - Add `#pragma multi_compile_local_fragment _ _SPRITE_MESH` (or `#ifdef _SPRITE_MESH` guard bypassing `unity_SpriteColor`, which is `0` on `MeshRenderer`) to `client/Assets/Common/Rendering/Sprite.shader` (line 62).
3. **Profile & batch high-count `SpriteRenderer` board/cell/VFX layers via `QuadMesh`**:
   - Capture a WebGL "before" baseline on the headless Chromium stand (`tools/framework/tools/scripts/web-bench/` / `perf-gate`) covering match board rendering (draw calls, CPU frame time, memory, screenshot reference).
   - Identify the highest-impact `SpriteRenderer` layers on `Board_Base` / `Board_Local` / `Board_Remote` (`Cell_Base`, `Cell_Own`, `Cell_Opponent`, `CellView.cs`, `CellVisuals.cs`, `CellFreeView.cs`, `CellSelectionView.cs`, or mass VFX) where batching static/semi-static cell quads, backgrounds, shadows, or overlays into a single `QuadMesh` (`MeshRenderer` on a prefab template per P3, using `_SPRITE_MESH` material) cuts draw calls and `SpriteRenderer` culling/batching CPU on mobile WebGL.
   - Do **not** pull in `StaticTilemaps` unless tilemaps are added later (`mines-leader` currently has 0 `TilemapRenderer`s in `client/Assets`).
   - Do **not** add manual `-msimd128` flags (Unity `7000.0.0b2` already builds Wasm 2023 with `-msimd128 -msse4.2` unconditionally; see `tools/framework/client/measurements/ANALYSIS.md`).

### Goal

- `mines-leader` runs on the updated `tools/framework` submodule with all core/network WebGL IL2CPP optimizations active and zero build/test regressions.
- `com.noncasted.framework.rendering` is connected, `Sprite.shader` supports `_SPRITE_MESH`, and `DefaultSubmoduleStrippingSettings.asset` preserves `Mesh Advanced Editing API`.
- High-count board/cell (or VFX) `SpriteRenderer` layers are batched via `QuadMesh` with verified visual parity (screenshots before vs after) and measurable WebGL CPU / draw-call reduction on the headless stand / mobile device.

### Context

- Follows framework task `webgl_zero_alloc_rendering` (`tools/framework/docs/tasks/current/webgl_zero_alloc_rendering/`).
- `mines-leader` already targets Unity `7000.0.0b2` (`60b2a45256de`).
- Verified before creating this task:
  - `git grep "IWebRtcPeer|IWebRtcChannels|WebRtcFraming|WebRtcFrameAssembler" -- client/Assets` -> 0 matches.
  - `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset` currently has `Mesh Script Bindings` but is missing `Mesh Advanced Editing API`.
  - `client/Assets/Common/Rendering/Sprite.shader:62` multiplies by `unity_SpriteColor` without a `_SPRITE_MESH` branch.
  - `client/Assets/GamePlay/Boards/Cells/` (`CellView.cs`, `CellVisuals.cs`, `CellFreeView.cs`, `CellSelectionView.cs`) and `Board_*.prefab` / `Cell_*.prefab` drive per-cell `SpriteRenderer`s.

### Folder tree

```text
client/Assets/GamePlay/
  Boards/
    Actions/
    Cells/
      Effects/
      Free/
      Selection/
      State/
      Taken/
    Reveal/
    Root/
      Board.cs
      BoardActions.cs
      BoardCellKind.cs
      BoardCellsMeshView.cs          (new)
      BoardCellsQuadMesh.cs          (new)
      BoardConstructionData.cs
      BoardConstructor.cs
      IBoard.cs
      IBoardActions.cs
    BoardsServicesExtensions.cs
  Tests/
    Boards/
      BoardCellsMeshViewTests.cs     (new)
      BoardCellsQuadMeshTests.cs     (new)
      BoardGeometryTests.cs
      CellEffectsStateTests.cs
      ClosedShapeTests.cs
      FakeBoard.cs
      FakeCell.cs
      FakeFreeState.cs
      FakeTakenState.cs
```

Reason for placement: `BoardCellsQuadMesh` and `BoardCellsMeshView` live in existing `Boards/Root/` alongside `Board`, `BoardConstructor`, and `BoardConstructionData` (no new layer folder such as `Views/`, P12; tests live in existing `Tests/Boards/`).

Approved: pending

## Implementation plan

#### 1. Capture WebGL baseline and update `tools/framework` submodule
- **Status:** [ ] pending
- **Goal:** Record the "before" WebGL performance/visual reference (P10) and update `tools/framework` to the commit/release containing `client/modules/rendering` and the zero-alloc WebGL core optimizations.
- **How:** Capture baseline WebGL stand metrics (draw calls, CPU frame time, WASM/download KiB, match board screenshot). Update `tools/framework` submodule pointer (via `/update-framework` once released, or fast-forward to the framework commit) and verify `mines-leader` builds and passes backend + client tests with 0 regressions.
- **Check:** Baseline metrics and screenshot saved; `tools/scripts/run-tests.sh` (or EditMode/PlayMode + backend tests) passes after submodule update.
- **Files:** `tools/framework` (submodule pointer)
- **Depends on:** —
- **Blocks:** 2, 3

#### 2. Connect `com.noncasted.framework.rendering`, shader `_SPRITE_MESH`, and WebGL stripping
- **Status:** [ ] pending
- **Goal:** Enable `QuadMesh` in `mines-leader` with full WebGL/Safari/Mali shader and submodule-stripping compatibility.
- **How:** Add `"com.noncasted.framework.rendering": "file:../../tools/framework/client/modules/rendering"` to `client/Packages/manifest.json`. Add `Mesh Advanced Editing API` to `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset`. Update `client/Assets/Common/Rendering/Sprite.shader` (around line 62) with `#pragma multi_compile_local_fragment _ _SPRITE_MESH` (skipping `unity_SpriteColor` under `_SPRITE_MESH`) and create the `_SPRITE_MESH` material variant for batched board meshes.
- **Check:** Unity compiles cleanly, `Sprite.shader` compiles for WebGL/GLES3/Metal with 0 shader errors, and existing `SpriteRenderer` visuals are unchanged.
- **Files:** `client/Packages/manifest.json`, `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset`, `client/Assets/Common/Rendering/Sprite.shader`
- **Depends on:** 1
- **Blocks:** 3

#### 3. Audit board/cell `SpriteRenderer` draw calls and design `QuadMesh` batching
- **Status:** [ ] pending
- **Goal:** Identify which board/cell/VFX `SpriteRenderer` layers give the largest WebGL CPU/draw-call win when batched into `QuadMesh`, and lock the exact prefab + class design against P1-P14.
- **How:** Inspect `Board_Base.prefab`, `Board_Local.prefab`, `Board_Remote.prefab`, `Cell_Base.prefab`, `Cell_Own.prefab`, `Cell_Opponent.prefab`, `CellView.cs`, `CellVisuals.cs`, `CellFreeView.cs`, `CellSelectionView.cs`, and `BoardsServicesExtensions.cs`. Measure active `SpriteRenderer` count and draw calls during a full PvP match (own + opponent boards). Design a dedicated `QuadMesh`-backed board layer renderer (using a serialized `MeshRenderer` + `MeshFilter` on the board prefab per P3, updating vertices/UVs/colors only when cell visuals change — subscribe, do not poll per P2). Run `/plan-architecture` on the proposed layout before editing gameplay code.
- **Check:** Architecture design and target folder/file list approved; expected draw-call reduction documented in `_progress.md`.
- **Files:** `client/Assets/GamePlay/Boards/Cells/CellView.cs`, `client/Assets/GamePlay/Boards/Cells/CellVisuals.cs`, `client/Assets/GamePlay/Boards/BoardsServicesExtensions.cs`, `client/Assets/GamePlay/Assets/Prefabs/Boards/Board_Base.prefab`
- **Depends on:** 2
- **Blocks:** 4

#### 4. Implement `QuadMesh` batching for board/cell layers
- **Status:** [ ] pending
- **Goal:** Replace the 512 per-cell `Taken/Sprite` and `Free/Sprite` `SpriteRenderer`s (256 per board in PvP, 64 in `MenuBoard`) with a reactive, dirty-batched `QuadMesh` renderer while preserving pixel-identical visuals and all animations/effects.
- **How:**
  1. Add `BoardCellsQuadMesh : QuadMesh` (`client/Assets/GamePlay/Boards/Root/BoardCellsQuadMesh.cs`): writes 4 vertices, UV0 (`Rect` from `Sprite.textureRect / textureSize`), and `Color32` per cell quad; zero allocations after initial 256-quad capacity; `Add(Vector2 center, float halfSize, Rect uvRect)` (P1, P11, P14).
  2. Add `BoardCellsMeshView : MonoBehaviour` (`client/Assets/GamePlay/Boards/Root/BoardCellsMeshView.cs`): holds serialized `MeshFilter`, `MeshRenderer`, `_takenSprite`, `_freeSprite`; starts with `enabled = false` (0 per-frame polling when idle, P2). `Setup(IReadOnlyLifetime lifetime, IBoardConstructionData layout, IReadOnlyList<IBoardCell> cells)` validates non-null sprites and shared texture (throws on mismatch, P8), binds `_MainTex` once via `MaterialPropertyBlock` (keeps `SpriteMesh.mat` generic), creates `Mesh` + `BoardCellsQuadMesh` (destroying `Mesh` on `lifetime.Listen`), subscribes to `cell.State.Advise(lifetime, _ => MarkDirty())` (C-LT-1), and marks dirty. `MarkDirty()` sets `_dirty = true; enabled = true;`; `LateUpdate()` coalesces all same-frame state changes into one `Flush()` (`Begin` -> write quads for `Taken`/`Free`, skip `null` for `MenuBoard.ResetPreview()` -> `End`) and sets `enabled = false`.
  3. Wire `Board.cs` (`[SerializeField] private BoardCellsMeshView _cellsMesh;`) to call `_cellsMesh.Setup(lifetime, Constructor.ConstructionData, _cells)` in `Board.OnSetup(lifetime)` — works identically for `Board_Local`, `Board_Remote`, and `MenuBoard` (which calls `_board.OnSetup(lifetime)` without DI-injecting `IUpdater` into `Board`).
  4. Prefabs (P3, P9): on `Board_Base.prefab`, add child `CellsMesh` (`MeshFilter`, `MeshRenderer` with `SpriteMesh.mat`, `sortingLayerID = -1319160545`, `sortingOrder = 0`, shadows/probes off, `BoardCellsMeshView` with `_takenSprite = Game_Cells_Own_Taken`, `_freeSprite = Game_Cells_Own_Free`) and assign `_cellsMesh` on `Board`. On `Board_Remote.prefab`, override `_takenSprite = Game_Cells_Opponent_Taken`, `_freeSprite = Game_Cells_Opponent_Free`. Remove dead `Taken/Sprite` and `Free/Sprite` child GameObjects from `Cell_Base.prefab` (and stale sprite overrides from `Cell_Own.prefab` / `Cell_Opponent.prefab`, P13).
  5. Regenerate bindings (`PlayerLocalPvPBindings.g.cs`, `PlayerRemoteBaseBindings.g.cs`) and rescan services / asset map because `Board_Base` hierarchy changed (C-VW-3).
  6. Add EditMode tests in `BoardCellsQuadMeshTests.cs` and `BoardCellsMeshViewTests.cs` covering quad geometry/UVs/bounds, dirty coalescing, `Taken`/`Free`/`null` (`ResetPreview`) transitions, texture-mismatch throw (P8), and lifetime mesh disposal (P10).
- **Check:** EditMode tests pass (`tools/scripts/run-tests.sh --skip-backend`); grep confirms 0 `new GameObject` / `AddComponent` in `Boards/Root/BoardCells*` (P3, C-VW-1); `PlayerLocalPvPBindings` & `PlayerRemoteBaseBindings` compile with filled references; match and `MenuBoard` render identically with 0 console/WebGL errors.
- **Files:** `client/Assets/GamePlay/Boards/Root/BoardCellsQuadMesh.cs`, `client/Assets/GamePlay/Boards/Root/BoardCellsMeshView.cs`, `client/Assets/GamePlay/Boards/Root/Board.cs`, `client/Assets/GamePlay/Assets/Prefabs/Boards/Board_Base.prefab`, `client/Assets/GamePlay/Assets/Prefabs/Boards/Board_Remote.prefab`, `client/Assets/GamePlay/Assets/Prefabs/Boards/Cell_Base.prefab`, `client/Assets/GamePlay/Assets/Prefabs/Boards/Cell_Own.prefab`, `client/Assets/GamePlay/Assets/Prefabs/Boards/Cell_Opponent.prefab`, `client/Assets/GamePlay/Assets/Generated/PlayerLocalPvPBindings.g.cs`, `client/Assets/GamePlay/Assets/Generated/PlayerRemoteBaseBindings.g.cs`, `client/Assets/GamePlay/Tests/Boards/BoardCellsQuadMeshTests.cs`, `client/Assets/GamePlay/Tests/Boards/BoardCellsMeshViewTests.cs`
- **Depends on:** 3
- **Blocks:** 5

#### 5. WebGL stand before/after verification & visual parity check
- **Status:** [ ] pending
- **Goal:** Prove measurable WebGL runtime improvement (draw calls, CPU frame time, allocations) and zero regressions on headless Chromium (and real mobile device if available).
- **How:** Build WebGL (`Optimize Size`) and run the headless Chromium stand / `perf-gate` scenario. Compare draw calls, CPU frame time, WASM/download KiB, and before/after screenshots (shown in Lightbox for visual approval). Record final numbers in `_result.md`.
- **Check:** 0 WebGL/console errors, visual parity approved, and before/after performance table recorded in `_result.md`.
- **Files:** `docs/tasks/current/webgl_rendering_integration/webgl_rendering_integration_result.md`
- **Depends on:** 4
- **Blocks:** —

### Key files

| File | Role in the task |
|------|------------------|
| `tools/framework` | Submodule providing `client/modules/rendering` and zero-alloc WebGL core |
| `client/Packages/manifest.json` | Registers `com.noncasted.framework.rendering` |
| `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset` | Must preserve `Mesh Script Bindings` + `Mesh Advanced Editing API` for `QuadMesh` on WebGL |
| `client/Assets/Common/Rendering/Sprite.shader` | Needs `_SPRITE_MESH` branch (bypasses `unity_SpriteColor` which is 0 for `MeshRenderer`) |
| `client/Assets/GamePlay/Boards/Cells/CellView.cs` | Current per-cell visual presentation |
| `client/Assets/GamePlay/Boards/Cells/CellVisuals.cs` | Current per-cell sprite/color state |
| `client/Assets/GamePlay/Assets/Prefabs/Boards/Board_Base.prefab` | Board prefab root where batched `MeshRenderer` template lives |

### Docs to read
- `tools/framework/.claude/docs/CLIENT_MODULES.md` — `client/modules/rendering` (`QuadMesh`) contract and WebGL stripping requirements
- `tools/framework/.claude/docs/WEBGL_TROUBLESHOOTING.md` — Safari/Mali/WebGL shader (`_SPRITE_MESH`) and mesh traps
- `tools/framework/.claude/docs/ARCHITECTURE_PRINCIPLES.md` — P1–P14 (especially P2 subscribe/dirty-flag, P3 prefab `MeshRenderer`, P10 before/after proof)
- `tools/framework/.claude/docs/ARCHITECTURE_PATTERNS.md` — View & gameplay patterns
- `tools/framework/.claude/docs/GAMEPLAY_ARCHITECTURE.md` — Gameplay assembly layout
- `tools/framework/releases/unreleased.md` — Framework upgrade notes (`com.noncasted.framework.rendering` + WebRTC `BREAKING:`)

### Audit

Area audited: `client/Assets/GamePlay/Boards` (`.claude/skills/code-audit/audit.sh`), `Board_*.prefab`, `Cell_*.prefab`, `Game_Cells.aseprite.meta`, `MenuBoard.cs`, `GamePipeline.cs`.

| File | Lines | Problem | Principle | Step / outside the task |
|------|-------|---------|-----------|-------------------------|
| `Cell_Base.prefab` (`Taken/Sprite`, `Free/Sprite`) | — | 512 active `SpriteRenderer`s in PvP (256/board) + 64 in `MenuBoard`, all using one atlas (`Game_Cells.aseprite`, 12x12 px, PPU 12, pivot 0.5/0.5) and one material (`Sprite.mat`, layer `-1319160545`, order `0`) | P3, P13 | Step [4] (batch into `BoardCellsQuadMesh` and remove the 2 dead `Sprite` child GOs) |
| `IBoardCell.cs`, `ICellState.cs`, `IBoard.cs` | 58 / 25 / 169 | 2–3 top-level types per file (`CellExplosionType`, `BoardCellExtensions`, `ICellFreeState`, `ICellTakenState`, `BoardExtensions`) | P11 | outside the task |
| `CellView.cs:98`, `BoardActions.cs:22,30,38,46` | 132 / 55 | `.Forget()` instead of `.NoAwait()` | C-API-1 | outside the task |
| `Boards/Root` <-> `Boards/Cells` | — | Existing mutual references (`Board` -> `CellView`, `CellView` -> `Board`) | P14 | outside the task (new `BoardCells*` classes depend only downwards) |

Hierarchy:
- **As is:** `Board` (`Boards/Root`) -> `BoardConstructor` -> `CellView` (`Boards/Cells`) -> `CellTakenView` / `CellFreeView` (each with a per-cell `SpriteRenderer`).
- **Planned:** `Board` (`Boards/Root`) -> `BoardCellsMeshView` -> `BoardCellsQuadMesh` (`Global.Rendering.QuadMesh`) renders all base `Taken`/`Free` quads in 1 `MeshRenderer` per board; `BoardCellsMeshView` depends only downwards on `IBoardConstructionData`, `IReadOnlyList<IBoardCell>`, `ICellState`, and `BoardCellsQuadMesh` (never on `Board` or `CellView`). Animated/sparse layers (`FlagAnimator`, `CellAnimator`, `CellVisuals`, `CellSelectionView`, `Explosion`, `CellEffects`) remain on `Cell_Base`.

### Behaviour changes

- None. Visual output is pixel-identical: all 4 sprites (`Game_Cells_Own_Taken`, `Game_Cells_Own_Free`, `Game_Cells_Opponent_Taken`, `Game_Cells_Opponent_Free`) are 12x12 px at PPU 12 with pivot `(0.5, 0.5)` -> exact `1.0 x 1.0` world units matching `BoardConstructionData.CellSize = 1f`, rendered on the same sorting layer `-1319160545` and sorting order `0` through `GamePipeline` (`SortingCriteria.CommonTransparent`).
- `MenuBoard.ResetPreview()` sets `cell.State` to `null` -> `BoardCellsMeshView` emits 0 quads for `null` cells, matching prior inactive `Taken`/`Free` views.
- `BoardConstructor.Create()` editor preview already showed empty cells because `Taken` and `Free` start inactive (`m_IsActive: 0`) in `Cell_Base.prefab`.

### Architecture check

- **P1** — step [4]: `BoardCellsQuadMesh` owns mesh geometry/UVs; `BoardCellsMeshView` owns reactive subscription and dirty-batching; `Board` wires them.
- **P2** — step [4]: subscribes via `cell.State.Advise(lifetime, _ => MarkDirty())`; `BoardCellsMeshView` stays `enabled = false` when idle and self-disarms in `LateUpdate()` after 1 coalesced `Flush()` (0 per-frame polling).
- **P3** — step [4]: `CellsMesh` (`MeshFilter` + `MeshRenderer` with `SpriteMesh.mat` + `BoardCellsMeshView`) lives on `Board_Base.prefab`; no `new GameObject` / `AddComponent` (C-VW-1); bindings regenerated for `PlayerLocalPvPBindings` / `PlayerRemoteBaseBindings` (C-VW-3).
- **P4** — step [4]: sprites are direct asset references serialized on `Board_Base.prefab` / `Board_Remote.prefab` (no string names or indices).
- **P5** — n/a (no network ids or protocol changes).
- **P6** — step [4]: no public setters or mutable fields; `BoardCellsMeshView` exposes intent methods (`Setup`, `MarkDirty`, `Flush`).
- **P7** — n/a (cells are static between moves, not per-frame simulated entities).
- **P8** — step [4]: `BoardCellsMeshView.Setup` throws on null `_takenSprite`/`_freeSprite` or mismatched sprite textures; no silent fallbacks.
- **P9** — step [4]: own vs opponent sprites are configured on `Board_Base.prefab` (`Board_Local`) and `Board_Remote.prefab` respectively — zero `IsMine`/`BoardCellKind` branch in `BoardCellsMeshView`.
- **P10** — steps [1], [4], [5]: baseline captured before edits; EditMode tests verify mesh/UV/dirty/reset behaviour; WebGL stand compares before vs after metrics and screenshots.
- **P11** — step [4]: two small single-responsibility files (`BoardCellsQuadMesh.cs`, `BoardCellsMeshView.cs`), one top-level type per file, well under 300 lines.
- **P12** — step [4]: placed in existing `Boards/Root/` and `Tests/Boards/` (no `Views/` layer folder, no clutter).
- **P13** — step [4]: removes the dead `Taken/Sprite` and `Free/Sprite` GameObjects from `Cell_Base.prefab` (and stale sprite overrides from `Cell_Own.prefab` / `Cell_Opponent.prefab`), saving 1,024 child GameObjects/Transforms per PvP match.
- **P14** — step [4]: `Board` -> `BoardCellsMeshView` -> `BoardCellsQuadMesh` -> `Global.Rendering.QuadMesh`; strictly top-down.

### Risks
- Forgetting `Mesh Advanced Editing API` in `DefaultSubmoduleStrippingSettings.asset` will break `QuadMesh` in stripped WebGL builds (verified kept in Step 2).
- Forgetting `#ifdef _SPRITE_MESH` in `Sprite.shader` causes `MeshRenderer` quads to render invisible (`unity_SpriteColor == 0`) (verified added in Step 2).
- Per-cell animations (`CellAnimator`, `FlagAnimator`, `CellVisuals`) and card effects (`CellEffects`) stay on `Cell_Base` at sorting orders `1`, `4`, `5` above the `order = 0` `CellsMesh` so animations and overlays do not regress.
- `Board_Base.prefab` hierarchy change invalidates `PlayerLocalPvPBindings.g.cs` and `PlayerRemoteBaseBindings.g.cs` — Step 4 must regenerate bindings and rescan services (C-VW-3).
- `MenuBoard.OnSetup` calls `_board.OnSetup(lifetime)` without DI-injecting `IUpdater` into `Board` — using self-disarming `LateUpdate()` instead of `IUpdater` avoids a `NullReferenceException` in `Menu_Board.unity`.
- `MaterialPropertyBlock` (`_MainTex` via `[PerRendererData]`) keeps `SpriteMesh.mat` reusable across future meshes with 0 material-instance allocations; `GamePipeline` renders both `MeshRenderer` and `SpriteRenderer` in one transparent pass sorted by `sortingLayerID` -> `sortingOrder`.

### Questions to the user
1. **(blocks [4])** Approve the `### Folder tree` (`Boards/Root/BoardCellsQuadMesh.cs`, `Boards/Root/BoardCellsMeshView.cs`, `Tests/Boards/BoardCellsQuadMeshTests.cs`, `Tests/Boards/BoardCellsMeshViewTests.cs`)? — **Approved: 2026-12-25**
2. **(blocks [4])** On `Cell_Base.prefab`, remove the now-unused `Taken/Sprite` and `Free/Sprite` child GameObjects (recommended per P13 — also removes 1,024 child GameObjects/Transforms in PvP), or only disable their `SpriteRenderer` components? — **Approved: 2026-12-25 — remove `Taken/Sprite` and `Free/Sprite` from `Cell_Base.prefab` (and stale sprite overrides from `Cell_Own.prefab` / `Cell_Opponent.prefab`)**
