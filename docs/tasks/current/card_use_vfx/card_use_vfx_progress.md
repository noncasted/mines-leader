---
task: card_use_vfx
updated: 2026-12-23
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
| 18 | [x] completed | Direct tiles keep their claw marks. Secondary openings now use the shared outline and normal rupture. | — |
| 19 | [x] completed | Audited all 68 types. ZipZap now highlights the cascade after discharge. Six other reveal handlers already use the common sequence. | — |
| 20 | [x] completed | Five controlled replays verified outline positions and rupture order. All 36 focused EditMode tests passed. Eighteen preview checks left no active effects. | — |
| 21 | [x] completed | User chose D, Heave, in the second Lightbox round after rejecting the moving pickaxe. | — |
| 22 | [x] completed | The 104 reference frames reconstructed from the atlas and study strips match D outside Unity. In play the standard mine animation uses eight frames instead of the nine-frame study export. | — |
| 23 | [x] completed | Five controlled replays verified. 18 preview checks and 43 passing EditMode cases. Client build passed. | — |
| 24 | [x] completed | User chose A, Fresh Mound, in Lightbox from four distinct directions (Mound, Undead Reach, Soul Lantern, Crypt Vault). | — |
| 25 | [x] completed | Packed 50 active frames (96x84, 12 PPU) into Gravedigger.png, wired Gravedigger.prefab (UI order 5000), GravediggerView, GravediggerPosition, CardGravediggerAction.Snapshot and grave-origin CardAdd spawn. | — |
| 26 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 151/151 PASS (including 4 new GravediggerTests), client.slnx build PASS with 0 warnings on touched files. | — |
| 27 | [x] completed | User chose A, Falcon Flyby, in Lightbox from four distinct directions (Falcon Flyby, Sapper Probe, Spyglass Sweep, Scanner Wave). | — |
| 28 | [x] completed | Packed 35 sprites (32x32, 12 PPU) into MinefieldScout.png, wired MinefieldScout.prefab, MinefieldScoutTimeline, MinefieldScoutView and CardMinefieldScoutAction.Snapshot with shared ShowCascade. | — |
| 29 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 154/154 PASS (including 3 new MinefieldScoutTests), client.slnx build PASS with 0 warnings on touched files. | — |
| 30 | [x] completed | User chose A, Core Auger, in Lightbox from four distinct directions (Core Auger, Burrow Moles, Trench Shovel, Seismic Cross). | — |
| 31 | [x] completed | Packed 39 sprites (40x40, 12 PPU) into Excavator.png, wired Excavator.prefab, ExcavatorTimeline, ExcavatorView and CardExcavatorAction.Snapshot with shared ShowCascade. | — |
| 32 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 157/157 PASS (including 3 new ExcavatorTests), client.slnx build PASS with 0 warnings on touched files. | — |
| 33 | [x] completed | User chose B, Radar Sweep, in Lightbox from four distinct directions (Belfry Toll, Radar Sweep, Bat Echo, Tuning Ripple). | — |
| 34 | [x] completed | Packed 11 sprites (12 PPU) into Sonar.png, wired Sonar.prefab, SonarTimeline, SonarView and CardSonarAction.Snapshot with clockwise sweep and dynamic scale. | — |
| 35 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 160/160 PASS (including 3 new SonarTests), client.slnx build PASS with 0 warnings on touched files. | — |
| 36 | [x] completed | User selected all 10 directions across 10 sequential 4-choice Lightbox slides: OpponentBomb B, ThermalVision B, OpponentFlagErase B, OpponentFlagReshuffle B, MineCluster B, CarpetBomb C, DimensionRift C, Smoke C, Frost A, Blackout C. | — |
| 37 | [x] completed | Packed 10 Apollo 12-PPU atlases (231 sprites total), created 10 prefabs, updated GamePlay.asset, GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, and implemented all 10 Timeline/View/Action/Test suites. | — |
| 38 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 183/183 PASS (+23 new tests), client.slnx build PASS (186 game / 13 framework warnings, 0 new warnings). Logs: /tmp/mines-leader-tests/20261223-092123. | — |
| 39 | [x] completed | User selected all 7 remaining board cards across Lightbox slides: FogOfWar C, ChaosFog B, FortuneBlast B, ChaosDiamond D, ChaosScout D, FortuneCookie C, Purge D; rejected Medic/Shield/TrebuchetAimer as non-board cards (deferred to HUD batch). | — |
| 40 | [x] completed | Packed 7 Apollo 12-PPU atlases (111 sprites), created 7 prefabs, updated GamePlay.asset (30 entries), GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, and implemented all 7 Timeline/View/Action sets with post-dice cancellation checks. | — |
| 41 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 196/196 PASS (+13 new tests, CardBoardPlaybackTests updated), client.slnx build PASS (186 game / 13 framework warnings, 0 new warnings). Logs: /tmp/mines-leader-tests/20261223-094933. | — |
| 42 | [x] completed | User selected all 11 player-effect cards across HUD Lightbox Round 1 + Round 2 (Shield R2 A, Adrenaline R2 B): Medic C, Shield R2 A, Adrenaline R2 B, Overclock C (+turn emblem), CoinToss C (5 Turn pips), Lockdown A (centered), Focus C, PowerSurge C, Embargo C (centered), TrebuchetAimer A, SoulLink B. | — |
| 43 | [x] completed | Packed 11 Apollo 12-PPU atlases (178 sprites), created 11 UI-layer prefabs (order 5000), updated GamePlay.asset (41 entries), GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, added PlayerHudAnchor.cs, and implemented all 11 View/Action sets. | — |
| 44 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 198/198 PASS (+2 PlayerBuffVfxTests), client.slnx build PASS (186 game / 13 framework warnings, 0 new warnings). Logs: /tmp/mines-leader-tests/20261223-104018. | — |
| 45 | [x] completed | User selected all 14 remaining playable cards in one Lightbox pass: BloodPact B, DoubleOrNothing A, GamblersRuin C, ManaFountain B, ManaSurge B, Siphon D, CardThief D, HandScramble C, MirrorMatch A, MysticDraw A, Recycler D, SabotageDeck D (no fire), Salvage A, Scavenger A. | — |
| 46 | [x] completed | Packed 14 Apollo 12-PPU atlases (231 sprites), created 14 UI-layer prefabs (order 5000), updated GamePlay.asset (55 entries), GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, and implemented all 14 View/Action sets. | — |
| 47 | [x] completed | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 198/198 PASS, client.slnx build PASS (186 game / 13 framework warnings, 0 new warnings). Logs: /tmp/mines-leader-tests/20261223-111420. | — |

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

- 2026-12-20 10:36 Checking target, cascade and count-only cells separately.

- 2026-12-20 10:37 Step 18. Direct tiles keep their claw marks. Secondary openings now use the shared outline and normal rupture.

- 2026-12-20 10:37 Step 19. Audited all 68 types. ZipZap now highlights the cascade after discharge. Six other reveal handlers already use the common sequence.

- 2026-12-20 10:41 Step 20. Five controlled replays verified outline positions and rupture order. All 36 focused EditMode tests passed. Eighteen preview checks left no active effects.

- 2026-12-20 12:16 ErosionDozer is the next requested card.

- 2026-12-20 12:23 Step 21. User chose D, Heave, in the second Lightbox round after rejecting the moving pickaxe.

- 2026-12-20 12:27 Step 22. The 104 reference frames reconstructed from the atlas and study strips match D outside Unity. In play the standard mine animation uses eight frames instead of the nine-frame study export.

- 2026-12-20 12:31 Step 23. Five controlled replays verified. 18 preview checks and 43 passing EditMode cases. Client build passed.

- 2026-12-23 07:38 Step 24. User chose A, Fresh Mound, in Lightbox from four distinct directions.
- 2026-12-23 07:43 Step 25. Packed 50-frame atlas, prefab, catalogues, GravediggerView/Position/Action and grave-origin draw spawning in CardActionDraws + CardAddSnapshotHandler + CardFactory.
- 2026-12-23 07:45 Step 26. Format, ContainerGenerator.Verify, Unity EditMode (151/151 GamePlay.Tests) and client.slnx build all passed.
- 2026-12-23 07:52 Step 27. User chose A, Falcon Flyby, in Lightbox from four distinct MinefieldScout directions.
- 2026-12-23 07:55 Step 28. Packed 35-sprite falcon atlas, prefab, catalogues, MinefieldScoutTimeline/View/Action supporting horizontal and vertical lines with shared two-stage cascade.
- 2026-12-23 07:59 Step 29. Format, ContainerGenerator.Verify, Unity EditMode (154/154 GamePlay.Tests) and client.slnx build all passed.
- 2026-12-23 08:23 Step 30. User chose A, Core Auger, in Lightbox from four distinct Excavator directions.
- 2026-12-23 08:25 Step 31. Packed 39-sprite auger atlas, prefab, catalogues, ExcavatorTimeline/View/Action supporting full/clipped/Max crosses with shared two-stage cascade.
- 2026-12-23 08:28 Step 32. Format, ContainerGenerator.Verify, Unity EditMode (157/157 GamePlay.Tests) and client.slnx build all passed.
- 2026-12-23 08:44 Step 33. User chose B, Radar Sweep, in Lightbox from four distinct Sonar directions.
- 2026-12-23 08:46 Step 34. Packed 11-sprite radar atlas, prefab, catalogues, SonarTimeline/View/Action with clockwise angular flagging and dynamic scale.
- 2026-12-23 08:48 Step 35. Format, ContainerGenerator.Verify, Unity EditMode (160/160 GamePlay.Tests) and client.slnx build all passed.
- 2026-12-23 09:11 Step 36. Completed 10-card Lightbox selection (10 sequential 4-way slides): OpponentBomb B, ThermalVision B, OpponentFlagErase B, OpponentFlagReshuffle B, MineCluster B, CarpetBomb C, DimensionRift C, Smoke C, Frost A, Blackout C.
- 2026-12-23 09:19 Step 37. Packed 10 atlases, created 10 prefabs + catalogues + DI registrations, implemented all 10 Timeline/View/Card*Action/Tests suites.
- 2026-12-23 09:23 Step 38. Format, ContainerGenerator.Verify, Unity EditMode (183/183 GamePlay.Tests, +23 new) and client.slnx build all passed with 0 new warnings.
- 2026-12-23 09:40 Step 39. Completed batch-20 Lightbox selection: FogOfWar C, ChaosFog B, FortuneBlast B, ChaosDiamond D, ChaosScout D, FortuneCookie C, Purge D; Medic, Shield, TrebuchetAimer deferred to HUD/player-side batch per user feedback.
- 2026-12-23 09:44 Step 40. Packed 7 atlases (111 sprites), created 7 prefabs + catalogues + DI registrations, implemented all 7 Timeline/View/Card*Action sets and 7 test suites.
- 2026-12-23 09:53 Step 41. Updated CardBoardPlaybackTests and added post-dice cancellation guards; format, ContainerGenerator.Verify, Unity EditMode (196/196 GamePlay.Tests, +13 new) and client.slnx build all passed with 0 new warnings.
- 2026-12-23 10:20 Step 42. Completed HUD Lightbox selection for all 11 player-effect cards (Round 1 + Round 2 for Shield and Adrenaline), incorporating user notes for Overclock (+turn emblem), CoinToss (Turn pips), Lockdown (centered) and Embargo (centered).
- 2026-12-23 10:36 Step 43. Packed 11 Apollo 12-PPU atlases (178 sprites), created 11 UI-layer prefabs (order 5000), updated GamePlay.asset (41 entries), GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, added PlayerHudAnchor.cs, and implemented all 11 View/Card*Action sets.
- 2026-12-23 10:42 Step 44. Added PlayerBuffVfxTests; format, ContainerGenerator.Verify, Unity EditMode (198/198 GamePlay.Tests, +2 new) and client.slnx build all passed with 0 new warnings. Logs: /tmp/mines-leader-tests/20261223-104018.
- 2026-12-23 11:06 Step 45. Completed Lightbox selection for all 14 remaining playable cards (6 Resource + 8 Hand/Deck), with user note to remove fire ring from SabotageDeck D.
- 2026-12-23 11:14 Step 46. Packed 14 atlases (231 sprites), created 14 UI-layer prefabs, updated GamePlay.asset (55 entries), GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, and implemented all 14 View/Card*Action sets with 100% GUID and serialized-field cross-check.
- 2026-12-23 11:16 Step 47. Format, ContainerGenerator.Verify, Unity EditMode (198/198 GamePlay.Tests) and client.slnx build all passed with 0 new warnings. Logs: /tmp/mines-leader-tests/20261223-111420. 100% playable card VFX coverage complete.
