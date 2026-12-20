---
task: card_use_vfx
updated: 2026-12-20
---
## Snapshot

| Step | Status | Evidence | Blocker |
|---|---|---|---|
| 1 | [x] completed | 68/68 enum values including 16 Max. Verified by set comparison and git diff --check. | — |
| 2 | [x] completed | Seven plays on both sides, ffprobe verified silent 1024x576 clips of 19.27 and 7.57 seconds. | — |
| 3 | [x] completed | One dispatch after landing. Four CardUsePlaybackTests passed. | — |
| 4 | [x] completed | 24 board syncs reviewed. Four board tests passed. ZipZap available after cold menu start. 37/37 preview interruptions cleared highlights and lines. | — |
| 5 | [x] completed | Player-side labels, scaled icons, real hand changes and Purge targets. Two draw tests passed. Reviewed rapid plays and remote Shield in Unity. | — |
| 6 | [x] completed | Unity 881 passed, 47 skipped, 0 failed. All 14 card cases passed. Client build 0 errors, 330 warnings. Rapid plays 115 ms apart, drag cancelled, Play stopped 85 ms after confirmation. | — |
| 7 | [x] completed | Both regressions reproduced on prior sources, then 5/5 passing for DudTests and TrebuchetAimerTests. Schema unchanged. | — |
| 8 | [x] completed | Variant B uses 45 sprites, nine 50 ms frames per transfer and a dedicated prefab. A tie between two impacts goes to the first. | — |
| 9 | [x] completed | Controlled Unity replay on both boards closed 12 tiles across three impacts, retained four flags and released 36 actors. 14 focused tests and three preview cancellations passed. | — |
| 10 | [x] completed | D implemented with a shared final strike. All 22 changed client paths match the tested copy. Six new ZipZap tests passed. | — |
| 11 | [x] completed | Three-target local and remote replay 27 to 36 open cells with three flags retained. Single target 28 to 31. Four preview cancellations and all 20 focused EditMode tests passed. | — |
| 12 | [x] completed | User selected A, Quarry, in chat after reviewing four motion studies. | — |
| 13 | [x] completed | Quarry uses 90 sprites. All 47 reconstructed frames matched A on the reference board outside Unity. Closures use distance to the bounding box center, never hidden mine data. | — |
| 14 | [x] completed | Controlled Unity replay on both boards, boosted and single hits, five preview checks, 26 passing EditMode cases and a successful client build. | — |
| 15 | [x] completed | User chose D, Rake, in the second Lightbox round after rejecting the first four hound animations. | — |
| 16 | [x] completed | All 38 reconstructed frames match the study outside Unity. A single opening per tile and sound per confirmed mine. Menu playback is silent. | — |
| 17 | [x] completed | Both boards, Max and clear area verified. Ten preview interruptions, 32 passing EditMode cases and a successful build. | — |

## Notes
- 2026-12-20 08:47 [1] in_progress Mapping existing effects
- 2026-12-20 08:47 [2] in_progress Preparing Unity snapshot
- 2026-12-20 08:48 [2] in_progress Frozen copy cuv-baseline. Capture independent of edits.
- 2026-12-20 08:48 [3] in_progress Drop states independent of coverage
- 2026-12-20 08:50 [7] pending Dud emits a false confirmation before failure. Added a narrow server correction.
- 2026-12-20 08:50 [1] completed 68/68 enum values including 16 Max. Verified by set comparison and git diff --check.
- 2026-12-20 08:50 [5] in_progress Player effects and hand records
- 2026-12-20 08:51 [7] pending TrebuchetAimer also needs the existing target field populated for correct side attribution.
- 2026-12-20 08:52 [3] completed One dispatch after landing, token checks at both awaits. git diff --check clean. Four EditMode cases pending integration.
- 2026-12-20 08:52 [4] in_progress Checking cell and area results
- 2026-12-20 08:53 [2] completed Seven plays on both sides, ffprobe verified silent 1024x576 clips of 19.27 and 7.57 seconds.
- 2026-12-20 08:53 [7] in_progress Fix two payload errors without a schema change.
- 2026-12-20 08:55 [4] completed 24 board syncs reviewed. Checked chain and post-roll sequencing, git diff --check clean.
- 2026-12-20 08:55 [6] in_progress Preparing isolated replay and running client suite after implementation landed.
- 2026-12-20 08:56 [5] completed 28 files, two queued draw cases. git diff --check clean. Reused existing Floating_Text prefab.
- 2026-12-20 08:57 [7] completed Both regressions reproduced on prior sources, then 5/5 passing for DudTests and TrebuchetAimerTests. Schema unchanged.
- 2026-12-20 08:58 [5] in_progress Frame review of HandScramble and Siphon revealed low contrast over matching board colors. Improving labels.
- 2026-12-20 08:58 [4] in_progress Menu probe found GamePlayAssets unavailable for ZipZap preview. Assigned fix and retest.
- 2026-12-20 08:59 [5] completed Moved cues to player edges, scaled icons independent of text. 31 files. Source checks passed, replay pending.
- 2026-12-20 09:01 [4] completed 24 board syncs reviewed. Added menu asset load for ZipZap and lifetime-bound preview reset. Compiled in isolated Unity copy, retest pending.
- 2026-12-20 09:01 [6] in_progress 72 client files matched the isolated Unity and test snapshots. Rapid pair, cancelled drag and exit exercised. Retesting menu.
- 2026-12-20 09:03 [6] in_progress 37 preview cancellations cleared all highlights and lines. Initial build hit a concurrent tutorial registration removed in the current tree. Retrying clean snapshot.
- 2026-12-20 09:04 [6] in_progress Isolated TestRunnerApi 14/14 passed. Preview sweep 37/37, rapid plays 115 ms apart, cancelled drag, exit after 85 ms. Full client suite queued.
- 2026-12-20 09:10 [6] completed Unity 881 passed, 47 skipped, 0 failed. All 14 card cases passed. Client build 0 errors, 330 warnings. Rapid plays 115 ms apart, drag cancelled, Play stopped 85 ms after confirmation.

## Verification notes

The first rapid sequence was accepted 198 ms apart. The final recording shows the second run at 115 ms. A second visual pass improved contrast and normalized icon height. Cold menu testing exposed a missing options group and cancellation cleanup, both fixed and retested. Full client results are in /tmp/cuv-final/unity-results.xml and /tmp/cuv-final/client-build.log. Focused test logs are /tmp/cuv/tests.log and /tmp/cuv7-evidence.txt. See [recordings](recordings.md) for per-card preview observations.

### 2026-12-20 09:18 ChainReaction

New process from user feedback. One idea, a visual study and a choice in Lightbox before implementation. [B selected](visualize/chain_reaction/README.md).

- 2026-12-20 09:25 Step 8. Variant B uses 45 sprites, nine 50 ms frames per transfer and a dedicated prefab. A tie between two impacts goes to the first.

- 2026-12-20 09:25 Step 9. Controlled Unity replay on both boards closed 12 tiles across three impacts, retained four flags and released 36 actors. 14 focused tests and three preview cancellations passed.

### 2026-12-20 09:34 ZipZap

[Round 1](visualize/zip_zap/zip_zap_variants.gif) · [Round 2](visualize/zip_zap/round2/storm_variants.gif). Accepted D in round 2.

- 2026-12-20 09:40 Step 10. D implemented with a shared final strike. All 22 changed client paths match the tested copy. Six new ZipZap tests passed.

- 2026-12-20 09:41 Step 11. Three-target local and remote replay 27 to 36 open cells with three flags retained. Single target 28 to 31. Four preview cancellations and all 20 focused EditMode tests passed.

### 2026-12-20 09:46 Trebuchet

Four animated choices before implementation. Baseline capture runs in parallel.

- 2026-12-20 10:02 Step 12. User selected A, Quarry, in chat after reviewing four motion studies.

- 2026-12-20 10:07 Step 13. Quarry uses 90 sprites. All 47 reconstructed frames matched A on the reference board outside Unity. Closures use distance to the bounding box center, never hidden mine data.

- 2026-12-20 10:10 Step 14. Controlled Unity replay on both boards, boosted and single hits, five preview checks, 26 passing EditMode cases and a successful client build.

### 2026-12-20 10:13 Bloodhound

Four animated choices before implementation. Baseline capture runs in parallel.

- 2026-12-20 10:24 Step 15. User chose D, Rake, in the second Lightbox round after rejecting the first four hound animations.

- 2026-12-20 10:29 Step 16. All 38 reconstructed frames match the study outside Unity. A single opening per tile and sound per confirmed mine. Menu playback is silent.

- 2026-12-20 10:32 Step 17. Both boards, Max and clear area verified. Ten preview interruptions, 32 passing EditMode cases and a successful build.
