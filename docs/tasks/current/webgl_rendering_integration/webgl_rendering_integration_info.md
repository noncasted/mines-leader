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
- **Goal:** Replace high-count per-cell `SpriteRenderer` layers with a reactive, dirty-flagged `QuadMesh` renderer while preserving pixel-identical visuals and all animations/effects.
- **How:** Implement the `QuadMesh` subclass and board mesh presenter wired into `BoardsServicesExtensions` and `Board_Base` / `Board_Local` / `Board_Remote` prefabs (P3: prefab `MeshRenderer` + `_SPRITE_MESH` material, no `new GameObject`/`AddComponent`; P2: rebuild mesh only on cell state/visual change events). Keep animated/special overlay cells cleanly separated or synchronized. Add EditMode/PlayMode tests verifying mesh quad counts, dirty updates, and bounds.
- **Check:** EditMode/PlayMode tests pass; match gameplay renders identically in Editor and WebGL (0 console/WebGL errors).
- **Files:** `client/Assets/GamePlay/Boards/`, `client/Assets/GamePlay/Assets/Prefabs/Boards/`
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

### Risks
- Forgetting `Mesh Advanced Editing API` in `DefaultSubmoduleStrippingSettings.asset` will break `QuadMesh` in stripped WebGL builds.
- Forgetting `#ifdef _SPRITE_MESH` in `Sprite.shader` causes `MeshRenderer` quads to render invisible (`unity_SpriteColor == 0`).
- Per-cell animations (flip, shake, scale in `CellAnimator.cs` / `BoardCellsAnimator.cs`) must either stay animated smoothly or be excluded/layered separately from static batched layers so animations do not regress.
- `QuadMesh` assumes all quads in one mesh share one atlas/material — verify whether cell sprites share a single `SpriteAtlas` before batching.
