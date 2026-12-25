---
task: webgl_rendering_integration
updated: 2026-12-25
---

## Snapshot

| Step | Status | Evidence | Blocker |
|------|--------|----------|---------|
| 1 | [~] in_progress | `tools/framework` at `v0.29.0`; baseline capture blocked on `Default/index.html` `window.unityInstance` fix (in progress via `perf_gate_integration` 3b) | 3b + quiet host |
| 2 | [x] done | Wired `manifest.json`, `DefaultSubmoduleStrippingSettings.asset`, `Sprite.shader` (`_SPRITE_MESH`), `SpriteMesh.mat`, `GamePlay.asmdef`; compiled & tested (`run-tests.sh --skip-backend` PASS, `Internal.Rendering.Tests` 17/17) | — |
| 3 | [x] done | Architecture audit & plan written and approved (2026-12-25) | — |
| 4 | [x] done | Implemented `BoardCellsQuadMesh`, `BoardCellsMeshView`, `Board.cs`, prefabs, regenerated `PlayerLocalPvPBindings`/`PlayerRemoteBaseBindings` (`HierarchyBindingsValidator` 0 errors), 12 EditMode tests, `run-tests.sh --skip-backend` PASS (1092 passed, 0 failed); Architecture Reviewer: APPROVED — 0 findings | — |
| 5 | [~] in_progress | WebGL build + stand verification running (`017c41ee-7ee4-4f74-b1a8-d239cec7655c`) | — |

## Notes
- 2026-12-25: Task created from framework `webgl_zero_alloc_rendering` completion. Pre-flight check confirmed:
  - `mines-leader` is already on Unity `7000.0.0b2`.
  - 0 custom `IWebRtcPeer`/`IWebRtcChannels`/`WebRtcFraming` callers in `client/Assets` (no breaking migration needed).
  - 0 `TilemapRenderer`s in `client/Assets` (`StaticTilemaps` not needed right now).
  - `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset` has `Mesh Script Bindings` but lacks `Mesh Advanced Editing API`.
  - `client/Assets/Common/Rendering/Sprite.shader:62` uses `unity_SpriteColor` without `_SPRITE_MESH` guard.
