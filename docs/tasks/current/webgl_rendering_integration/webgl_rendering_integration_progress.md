---
task: webgl_rendering_integration
updated: 2026-12-25
---

## Snapshot

| Step | Status | Evidence | Blocker |
|------|--------|----------|---------|
| 1 | [ ] | — | Waiting for `tools/framework` commit/release |
| 2 | [ ] | — | 1 |
| 3 | [ ] | — | 2 |
| 4 | [ ] | — | 3 |
| 5 | [ ] | — | 4 |

## Notes
- 2026-12-25: Task created from framework `webgl_zero_alloc_rendering` completion. Pre-flight check confirmed:
  - `mines-leader` is already on Unity `7000.0.0b2`.
  - 0 custom `IWebRtcPeer`/`IWebRtcChannels`/`WebRtcFraming` callers in `client/Assets` (no breaking migration needed).
  - 0 `TilemapRenderer`s in `client/Assets` (`StaticTilemaps` not needed right now).
  - `client/Assets/Settings/DefaultSubmoduleStrippingSettings.asset` has `Mesh Script Bindings` but lacks `Mesh Advanced Editing API`.
  - `client/Assets/Common/Rendering/Sprite.shader:62` uses `unity_SpriteColor` without `_SPRITE_MESH` guard.
