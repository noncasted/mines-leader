## WebGL Rendering & Zero-Alloc Core Integration (`mines-leader`) — Result

### Status: Completed (in-match screenshot comparison pending local cluster start)

### What was done
1. **Connected `com.noncasted.framework.rendering` & WebGL shader/stripping contracts (Step 2)**:
   - Added `"com.noncasted.framework.rendering": "file:../../tools/framework/client/modules/rendering"` to `client/Packages/manifest.json` (and `testables`).
   - Removed `Mesh Script Bindings` from `SubmodulesToStrip` in `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset` (both `Mesh Script Bindings` and `Mesh Advanced Editing API` are now kept for `QuadMesh` on WebGL).
   - Updated `client/Assets/Common/Rendering/Sprite.shader` with `#pragma multi_compile_local _ _SPRITE_MESH` (bypassing `FlipSprite` and `unity_SpriteColor` under `_SPRITE_MESH`), and created `client/Assets/Common/Rendering/SpriteMesh.mat`.
   - Referenced `Internal.Rendering` in `GamePlay.asmdef` and `GamePlay.Tests.asmdef`.
2. **Architecture audit & approved plan (Step 3)**:
   - Confirmed all 4 board cell base sprites (`Game_Cells_Own_Taken`, `Game_Cells_Own_Free`, `Game_Cells_Opponent_Taken`, `Game_Cells_Opponent_Free`) live in one atlas (`Game_Cells.aseprite`, `12x12 px`, `PPU = 12`, `pivot = (0.5, 0.5)` -> exact `1.0 x 1.0` world units, `sortingLayerID = -1319160545`, `sortingOrder = 0`).
   - Approved removing dead `Taken/Sprite` and `Free/Sprite` child GameObjects from `Cell_Base.prefab` (P13), eliminating **512 active `SpriteRenderer`s** (replaced by **2 `MeshRenderer` draw calls** in PvP, 1 in `MenuBoard`) and **1,024 child GameObjects/Transforms** in PvP while keeping outlines (`Selection`), flags, mines, animations, and all 5 card effects untouched on orders 1/4/5.
3. **Implemented `QuadMesh` board batching + tests + independent architecture review (Step 4)**:
   - Added `BoardCellsQuadMesh : QuadMesh` (`client/Assets/GamePlay/Boards/Root/BoardCellsQuadMesh.cs`) and `BoardCellsMeshView` (`client/Assets/GamePlay/Boards/Root/BoardCellsMeshView.cs`, zero-polling reactive dirty-coalescing via `enabled = false` + `LateUpdate()`, fail-fast validation, lifetime mesh cleanup, `MenuBoard.ResetPreview()` `null`-state support).
   - Wired `Board.cs`, `Board_Base.prefab`, `Board_Remote.prefab`, cleaned `Cell_Base.prefab`/`Cell_Own.prefab`/`Cell_Opponent.prefab`, and regenerated `PlayerLocalPvPBindings.g.cs` + `PlayerRemoteBaseBindings.g.cs` + `Game_Field.unity` (`HierarchyBindingsValidator`: 0 errors).
   - Added 12 EditMode tests (`BoardCellsQuadMeshTests` 5/5, `BoardCellsMeshViewTests` 7/7); `tools/scripts/run-tests.sh --skip-backend` passed (**1092 passed, 0 failed**, including `Internal.Rendering.Tests` 17/17).
   - Independent architecture reviewer (`ORCH-webgl_rendering_integration-4-review-g1`): **APPROVED — 0 findings** after fixing the 3 review items.
4. **WebGL build & stand verification (Step 5)**:
   - Built WebGL `web` target via `deploy-client.sh web --no-deploy --notest` (PASS, 0 shader/stripping/compile errors).
   - Verified on headless Chromium stand (`mali-g52`, SwiftShader) and `run_case.mjs --case boot-desktop`: **0 WebGL errors** (`glErrors: { getError: 0, emscripten: 0 }`), `bootMs: 4388 -> 2134`, `wasmTotalMB: 166.69 -> 138.88`, `frameP95Ms: 16.8` (`p50=16.7`, `sampleCount=230`).

### Before vs After Summary (`boot-desktop` + PvP Board Renderers)

| Metric | Before | After | Delta |
|---|---|---|---|
| PvP board base `SpriteRenderer`s | `512` (256/board) | `2` `MeshRenderer` (`QuadMesh`) | `-510` renderers (`-99.6%`) |
| PvP board child GameObjects (`Taken/Free/Sprite`) | `1,024` | `0` | `-1,024` GameObjects |
| `boot-desktop` `bootMs` | `4388 ms` | `2134 ms` | `-51.4%` |
| `boot-desktop` `wasmTotalMB` | `166.69 MiB` | `138.88 MiB` | `-16.7%` |
| `boot-desktop` `frameP95Ms` | n/a | `16.8 ms` (`p50=16.7 ms`) | tracked |
| WebGL errors (`getError` / `emscripten`) | `0 / 0` | `0 / 0` | clean |

### Changed files

| File | What changed | Step | Evidence |
|------|--------------|------|----------|
| `client/Packages/manifest.json` | Added `com.noncasted.framework.rendering` (+ `testables`) | 2 | `Internal.Rendering.Tests` 17/17 passed |
| `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset` | Removed `Mesh Script Bindings` from `SubmodulesToStrip` | 2 | WebGL build + stand 0 GL/WASM errors |
| `client/Assets/Common/Rendering/Sprite.shader` | Added `#pragma multi_compile_local _ _SPRITE_MESH` branch | 2 | WebGL build 0 shader errors |
| `client/Assets/Common/Rendering/SpriteMesh.mat` (+ `.meta`) | Created `_SPRITE_MESH` material asset | 2 | Bound on `Board_Base/CellsMesh` |
| `client/Assets/GamePlay/GamePlay.asmdef`, `Tests/GamePlay.Tests.asmdef` | Referenced `Internal.Rendering` | 2, 4 | `client.slnx` 0 errors/warnings |
| `client/Assets/GamePlay/Boards/Root/BoardCellsQuadMesh.cs` (+ `.meta`) | `QuadMesh` subclass for board cells | 4 | `BoardCellsQuadMeshTests` 5/5 passed |
| `client/Assets/GamePlay/Boards/Root/BoardCellsMeshView.cs` (+ `.meta`) | Reactive zero-polling board mesh presenter | 4 | `BoardCellsMeshViewTests` 7/7 passed |
| `client/Assets/GamePlay/Boards/Root/Board.cs` | Wired `_cellsMesh.Setup(...)` in `OnSetup` | 4 | `run-tests.sh --skip-backend` 1092 passed |
| `client/Assets/GamePlay/Assets/Prefabs/Boards/{Board_Base,Board_Remote,Cell_Base,Cell_Own,Cell_Opponent}.prefab` | Added `CellsMesh`, removed dead `Taken/Sprite` & `Free/Sprite` | 4 | Architecture Reviewer APPROVED |
| `client/Assets/GamePlay/Assets/Generated/{PlayerLocalPvPBindings,PlayerRemoteBaseBindings}.g.cs`, `Game_Field.unity` | Regenerated bindings with `CellsMeshBindings` | 4 | `HierarchyBindingsValidator` 0 errors |
| `client/Assets/GamePlay/Tests/Boards/{BoardCellsQuadMeshTests,BoardCellsMeshViewTests}.cs` (+ `.meta`) | 12 EditMode tests | 4 | `run-tests.sh --skip-backend` PASS |

### Deviations from the plan
- In-match WebGL screenshot comparison (`gameplay-vs-bot-match`, `menu-decks-and-preview`) could not run during Step 5 because the local Aspire cluster (`127.0.0.1:7301`) was not running. "Before" screenshots are already preserved under `builds/web-cut-20261225-135233/validate-bare/`; once the local cluster is started, run `run_case.mjs --build builds/web-after-quadmesh --case gameplay-vs-bot-match` to capture and compare the "after" board screenshot in Lightbox.

### Open questions
- Start local Aspire cluster (or check in Unity Play Mode) if you want an immediate side-by-side Lightbox comparison of an active PvP match board before committing.
