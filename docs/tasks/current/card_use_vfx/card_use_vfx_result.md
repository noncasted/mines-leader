## Card use VFX — Result

### Status: Done

[Coverage](coverage.md) · [Clips and preview checks](recordings.md) · [File list](files.md)

### Initial pass
- 68/68 enum values including 16 Max. Verified by set comparison and git diff --check.
- Seven plays on both sides, ffprobe verified silent 1024x576 clips of 19.27 and 7.57 seconds.
- One dispatch after landing. Four CardUsePlaybackTests passed.
- 24 board syncs reviewed. Four board tests passed. ZipZap available after cold menu start. 37/37 preview interruptions cleared highlights and lines.
- Player-side labels, scaled icons, real hand changes and Purge targets. Two draw tests passed. Reviewed rapid plays and remote Shield in Unity.
- Unity 881 passed, 47 skipped, 0 failed. All 14 card cases passed. Client build 0 errors, 330 warnings. Rapid plays 115 ms apart, drag cancelled, Play stopped 85 ms after confirmation.
- Both regressions reproduced on prior sources, then 5/5 passing for DudTests and TrebuchetAimerTests. Schema unchanged.

### Changed files

| File | What changed | Step | Evidence |
|---|---|---|---|
| coverage.md, .claude/docs/{GAMEPLAY,CLAUDE_MISTAKES}.md | Coverage | 1 | 68/68 enum values including 16 Max. Verified by set comparison and git diff --check. |
| before_local.mp4, before_remote.mp4 | Baseline | 2 | Seven plays on both sides, ffprobe verified silent 1024x576 clips of 19.27 and 7.57 seconds. |
| Card{Local,Remote}DropOptions.asset, CardDropMotion.cs, Card{Local,Remote}Drop.cs, CardActionSnapshotHandler.cs, CardUsePlayback.cs, CardUsePlaybackTests.cs, matching metas, GamePlay.Tests.asmdef | Confirmed use | 3 | One dispatch after landing. Four CardUsePlaybackTests passed. |
| Actions/{Scout,ZipZap,CrossBoard except Aimer}/Card*Action.cs, Common/CardBoardPlayback.cs, Tests/Cards/CardBoardPlaybackTests.cs and metas, MenuScopeExtensions.cs, MenuCardPreviewPlayer.cs, gameplay and mistakes docs | Board | 4 | 24 board syncs reviewed. Four board tests passed. ZipZap available after cold menu start. 37/37 preview interruptions cleared highlights and lines. |
| Actions/{Buff,Resource,Hand,Common/CardResourceFloatingText,CrossBoard/CardTrebuchetAimer}, CardFactory.cs, Card{Add,Remove}SnapshotHandler.cs, CardActionDrawsTests.cs, Services/FloatingText/GameFloatingText{View,Builder,Request}.cs and metas | Player and hand | 5 | Player-side labels, scaled icons, real hand changes and Purge targets. Two draw tests passed. Reviewed rapid plays and remote Shield in Unity. |
| after_local.mp4, after_remote.mp4, cancelled_drag.mp4, recordings.md, files.md | Integration | 6 | Unity 881 passed, 47 skipped, 0 failed. All 14 card cases passed. Client build 0 errors, 330 warnings. Rapid plays 115 ms apart, drag cancelled, Play stopped 85 ms after confirmation. |
| backend/Game/GamePlay/Cards/{Hand/Dud,CrossBoard/TrebuchetAimer}.cs, backend/Tools/Tests/Game/PlayerCardTests.cs | Confirmation payloads | 7 | Both regressions reproduced on prior sources, then 5/5 passing for DudTests and TrebuchetAimerTests. Schema unchanged. |
| ChainReactionView, IChainReactionAnimation, ChainReactionAnimation, CardChainReactionAction, prefab, atlas, catalogues, registration and CardBoardPlaybackTests | ChainReaction | 8 | Variant B uses 45 sprites, nine 50 ms frames per transfer and a dedicated prefab. A tie between two impacts goes to the first. |
| visualize/chain_reaction | ChainReaction | 9 | Controlled Unity replay on both boards closed 12 tiles across three impacts, retained four flags and released 36 actors. 14 focused tests and three preview cancellations passed. |
| ZipZap actions, registrations, sprites, prefab and ZipZapPlaybackTests | ZipZap | 10 | D implemented with a shared final strike. All 22 changed client paths match the tested copy. Six new ZipZap tests passed. |
| visualize/zip_zap/round2 | ZipZap | 11 | Three-target local and remote replay 27 to 36 open cells with three flags retained. Single target 28 to 31. Four preview cancellations and all 20 focused EditMode tests passed. |
| visualize/trebuchet | Trebuchet | 12 | User selected A, Quarry, in chat after reviewing four motion studies. |
| Trebuchet prefab, sprite atlas, view, timeline, animation, action, registration, catalogues and tests | Trebuchet | 13 | Quarry uses 90 sprites. All 47 reconstructed frames matched A on the reference board outside Unity. Closures use distance to the bounding box center, never hidden mine data. |
| visualize/trebuchet | Trebuchet | 14 | Controlled Unity replay on both boards, boosted and single hits, five preview checks, 26 passing EditMode cases and a successful client build. |
| visualize/bloodhound/round2 | Bloodhound | 15 | User chose D, Rake, in the second Lightbox round after rejecting the first four hound animations. |
| Bloodhound action, view, art, timing, feedback, prefab, registration, catalogues, cell opening option and tests | Bloodhound | 16 | All 38 reconstructed frames match the study outside Unity. A single opening per tile and sound per confirmed mine. Menu playback is silent. |
| visualize/bloodhound | Bloodhound | 17 | Both boards, Max and clear area verified. Ten preview interruptions, 32 passing EditMode cases and a successful build. |
| CardBoardPlayback and Bloodhound | Card reveals | 18 | Direct tiles keep their claw marks. Secondary openings now use the shared outline and normal rupture. |
| ZipZap, playback tests and gameplay guidance | Card reveals | 19 | Audited all 68 types. ZipZap now highlights the cascade after discharge. Six other reveal handlers already use the common sequence. |
| visualize/bloodhound/wave | Card reveals | 20 | Five controlled replays verified outline positions and rupture order. All 36 focused EditMode tests passed. Eighteen preview checks left no active effects. |
| visualize/erosion_dozer/round2 | ErosionDozer | 21 | User chose D, Heave, in the second Lightbox round after rejecting the moving pickaxe. |
| ErosionDozer action, view, timeline, art, prefab, registration, catalogues and tests | ErosionDozer | 22 | The 104 reference frames reconstructed from the atlas and study strips match D outside Unity. In play the standard mine animation uses eight frames instead of the nine-frame study export. |
| visualize/erosion_dozer | ErosionDozer | 23 | Five controlled replays verified. 18 preview checks and 43 passing EditMode cases. Client build passed. |
| visualize/gravedigger | Gravedigger | 24 | User chose A, Fresh Mound, in Lightbox from four distinct directions. |
| Gravedigger atlas, prefab, GravediggerPosition, GravediggerView, CardGravediggerAction, CardActionDraws, CardAddSnapshotHandler, CardFactory, catalogues and registration | Gravedigger | 25 | 50 active frames (20 dig + 30 settle) on UI layer order 5000; recovered cards spawn straight out of the dug grave trench (face-down for opponent). |
| GravediggerTests | Gravedigger | 26 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 151/151 PASS, client.slnx build PASS (0 warnings on touched files). |
| visualize/minefield_scout | MinefieldScout | 27 | User chose A, Falcon Flyby, in Lightbox from four distinct directions. |
| MinefieldScout atlas, prefab, MinefieldScoutTimeline, MinefieldScoutView, CardMinefieldScoutAction, catalogues and registration | MinefieldScout | 28 | 35 sprites (32x32, 12 PPU); horizontal/vertical falcon swoop with feathers on safe opens, golden ring + star on flagged mines, then shared ShowCascade. |
| MinefieldScoutTests | MinefieldScout | 29 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 154/154 PASS, client.slnx build PASS (0 warnings on touched files). |
| visualize/excavator | Excavator | 30 | User chose A, Core Auger, in Lightbox from four distinct directions. |
| Excavator atlas, prefab, ExcavatorTimeline, ExcavatorView, CardExcavatorAction, catalogues and registration | Excavator | 31 | 39 sprites (40x40, 12 PPU); spinning center auger + active-arm soil crests, safe arm dust, mine metallic clink sparks, then shared ShowCascade. |
| ExcavatorTests | Excavator | 32 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 157/157 PASS, client.slnx build PASS (0 warnings on touched files). |
| visualize/sonar | Sonar | 33 | User chose B, Radar Sweep, in Lightbox from four distinct directions. |
| Sonar atlas, prefab, SonarTimeline, SonarView, CardSonarAction, catalogues and registration | Sonar | 34 | 11 sprites (96x96 grid & rotating 12-o'clock beam + 24x24 brackets & lime blips, 12 PPU); clockwise angular flagging and count-only neighbour updates. |
| SonarTests | Sonar | 35 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 160/160 PASS, client.slnx build PASS (0 warnings on touched files). |
| visualize/{opponent_bomb,thermal_vision,opponent_flag_erase,opponent_flag_reshuffle,mine_cluster,carpet_bomb,dimension_rift,smoke,frost,blackout} | Batch-10 studies | 36 | User selected 10 directions across 10 sequential 4-option Lightbox slides (covering 16 CardType enum values with Max variants). |
| 10 VFX atlases, 10 prefabs, GamePlay.asset, GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, 10 Timeline/View/Card*Action sets | Batch-10 implementation | 37 | All 10 cards implemented with Apollo 12-PPU pixel art, pooled Lifetime cleanup, Menu-safe Snapshot dependencies, dual-axis CarpetBomb, dual-board DimensionRift, and shared ShowCascade on OpponentBomb. |
| 10 card EditMode test suites (+23 tests) | Batch-10 verification | 38 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 183/183 PASS, client.slnx build PASS with 0 new warnings. Logs: /tmp/mines-leader-tests/20261223-092123. |
| visualize/{fog_of_war,chaos_fog,fortune_blast,chaos_diamond,chaos_scout,fortune_cookie,purge,medic,shield,trebuchet_aimer} | Batch-20 studies | 39 | User selected all 7 remaining board cards (FogOfWar C, ChaosFog B, FortuneBlast B, ChaosDiamond D, ChaosScout D, FortuneCookie C, Purge D); deferred Medic/Shield/TrebuchetAimer as non-board cards. |
| 7 VFX atlases, 7 prefabs, GamePlay.asset, GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, 7 Timeline/View/Card*Action sets | Batch-20 implementation | 40 | Completes 100% of board-targeting cards in Unity with Apollo 12-PPU art, preserved PlayDiceRoll + post-dice cancellation guards, dual-axis ChaosScout, and shared ShowCascade. |
| 7 card EditMode test suites (+13 tests) + CardBoardPlaybackTests | Batch-20 verification | 41 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 196/196 PASS, client.slnx build PASS with 0 new warnings. Logs: /tmp/mines-leader-tests/20261223-094933. |
| visualize/{medic,shield,adrenaline,overclock,coin_toss,lockdown,focus,power_surge,embargo,trebuchet_aimer,soul_link} | Batch-Buffs HUD studies | 42 | User selected all 11 player-effect cards on the real 12-PPU HUD strip (Round 1 + Round 2 for Shield and Adrenaline) with notes on Overclock, CoinToss, Lockdown and Embargo. |
| 11 UI-layer VFX atlases, 11 prefabs, PlayerHudAnchor.cs, GamePlay.asset (41 entries), GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, 11 View/Card*Action sets | Batch-Buffs implementation | 43 | All 11 player-effect cards (13 CardType values with Max) implemented on UI layer order 5000 with pooled Lifetime cleanup, Menu-safe DI, preserved _floatingText and CoinToss PlayCoinFlip guard. |
| PlayerBuffVfxTests.cs (+2 tests) | Batch-Buffs verification | 44 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 198/198 PASS, client.slnx build PASS (186 game / 13 framework warnings, 0 new warnings). Logs: /tmp/mines-leader-tests/20261223-104018. |
| visualize/{blood_pact,double_or_nothing,gamblers_ruin,mana_fountain,mana_surge,siphon,card_thief,hand_scramble,mirror_match,mystic_draw,recycler,sabotage_deck,salvage,scavenger} | Batch-Final HUD studies | 45 | User selected all 14 remaining playable cards in one Lightbox pass (with no-fire note on SabotageDeck D). |
| 14 UI-layer VFX atlases, 14 prefabs, GamePlay.asset (55 entries), GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs, 14 View/Card*Action sets | Batch-Final implementation | 46 | Completes 100% playable card VFX coverage across the entire game (51/51 playable families, 67/67 playable CardType values; Dud is unplayable). |
| Full client verification gate | Batch-Final verification | 47 | Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 198/198 PASS, client.slnx build PASS (186 game / 13 framework warnings, 0 new warnings). Logs: /tmp/mines-leader-tests/20261223-111420. |

### Decisions and deviations

- In the initial pass we reused the existing prefab effects and icons. No new artwork or pool changes. Local resource text can slightly overlap HUD foliage at 1024 × 576.
- Corrected two server records required to identify confirmed plays and targets. Deploy the server correction alongside the client. The local recording cluster used the earlier server and the clips do not exercise Dud or TrebuchetAimer. Both were tested separately against the corrected server code.
- The menu loads the gameplay options group for ZipZap. Tested the player directly because hover registration is disabled in the existing UI. No change to hover behavior.
- The first test snapshot caught a concurrent tutorial registration issue. It was absent from the fresh snapshot. The second shell wrapper exited with signal 15 during import. Unity finished the full EditMode run. Verified XML and ran the same remaining client build command on that snapshot. Formatting and container generator passed. Backend tests were scoped to DudTests and TrebuchetAimerTests.
- The capture copy was removed. The shared local cluster remains running.

### Open questions

None.

### ChainReaction follow-up

[Four synchronized alternatives](visualize/chain_reaction/chain_reaction_variants.gif). The user chose B, Jumping ember. The videos of the first pass serve as historical evidence.

[Before and after](visualize/chain_reaction/comparison.mp4) · [Local play](visualize/chain_reaction/chain_reaction_after.mp4) · [Remote play](visualize/chain_reaction/chain_reaction_remote.mp4)

The final videos use the same controlled three-seed payload in the normal CardUse handler of a local Unity match. The replay isolates the client effect and does not issue a server command. The first-pass full test count above predates the new effect. The follow-up ran the focused card tests and the current Unity-generated solution build.

The extra check with --skip-unity used the stale client.sln and failed. The Unity SDK build of client.slnx in the isolated editor copy returned 0 errors and 338 warnings.

### ZipZap follow-up

[Round 1](visualize/zip_zap/zip_zap_variants.gif) · [Round 2](visualize/zip_zap/round2/storm_variants.gif). Selected D, Overload.

[Comparison](visualize/zip_zap/round2/comparison.mp4) · [Local play](visualize/zip_zap/round2/capture_after.mp4) · [Remote play](visualize/zip_zap/round2/capture_after_remote.mp4) · [Single mine](visualize/zip_zap/round2/capture_single.mp4)

The Unity captures use controlled CardUse records through the normal handler. Opening waits for the last sparks to disappear at 1.65 s for three targets. An even-length chain strikes the second of the central pair. The existing prefab now renders the selected PixelLab sprite sequence. The card icons and randomizer are unchanged by this follow-up.

Current Unity SDK build of client.slnx after removing capture code passed with 0 errors and 331 warnings. TestRunnerApi logs: /tmp/zzplay/tests.log, preview observations: /tmp/zzplay/preview.

### Trebuchet follow-up

Visual studies and baseline capture under visualize/trebuchet.

[Study](visualize/trebuchet/trebuchet_variants.gif) · [Comparison](visualize/trebuchet/comparison.mp4) · [Local play](visualize/trebuchet/after.mp4) · [Remote play](visualize/trebuchet/after_remote.mp4) · [Boost](visualize/trebuchet/boost.mp4) · [Single tile](visualize/trebuchet/single.mp4)

The user chose A, Quarry. Replayed controlled CardUse snapshots through the client handler. Both sides closed 4 then 8 tiles, updated 20 counts and retained all 4 flags. The boosted shot closed 24 tiles and the single shot closed one. All effect instances were released. Preview checks at five offsets showed no remaining objects. The comparison holds the last baseline frame after the shorter clip ends.

The snapshot has no aim point. Impact is centered on the bounds of the actual affected tiles, including clipped patterns. The catalogue generator updated serialized field names to the current framework schema. No server changes for this follow-up.

All 18 client files matched the isolated copy. EditMode passed 26/26 including six Trebuchet cases. After removing the capture harness, client.slnx built with 331 warnings and 0 errors. Logs in /tmp/trebplay.

### Bloodhound follow-up

Visual studies and baseline capture under visualize/bloodhound.

[First studies](visualize/bloodhound/bloodhound_variants.gif) · [Round 2](visualize/bloodhound/round2/bloodhound_variants.gif) · [Comparison](visualize/bloodhound/comparison.mp4) · [Own](visualize/bloodhound/after.mp4) · [Opponent](visualize/bloodhound/after_remote.mp4) · [Max](visualize/bloodhound/max.mp4) · [Clear](visualize/bloodhound/clear.mp4)

The user chose D, Rake, in round 2. Controlled Unity replays through the game handler had 1, 1, 3 and 0 detonations respectively. All four flags remained intact. The comparison holds the last baseline frame after the shorter clip ends. Activated tiles use their own opening sequence via EnsureFree(animate: false). Existing neighbour counts reuse the Trebuchet digit sprites. The server and tutorial are unchanged for this follow-up.

All 25 files matched the isolated client. Ten preview interruptions left no active effects. EditMode passed 32/32 including six new cases. After removing the capture harness, client.slnx built with 331 warnings and 0 errors. Logs in /tmp/houndplay.

### Common secondary opening cue

Direct targets use the standard selection or a per-cell effect that identifies them, such as claws or electric arcs. The secondary highlight uses the distinct difference between OpenedCells and TargetCells, never UpdatedFreeCells. Only after that highlight finishes can those extra tiles play GameCellsOpen.

The eight server calls to Revealer.Reveal map to Bloodhound, ZipZap, ErosionDozer, OpponentBomb, MinefieldScout, Excavator, ChaosDiamond and ChaosScout. All now use ShowCascade, six via ShowReveal. Max variants use the same handlers. DimensionRift swaps cells inside the marked footprint. Trebuchet and ChainReaction close cells. A changed count, flag or cell effect is not a secondary opening. The following clips supersede the earlier Bloodhound and ZipZap results for secondary openings.

[Before and after](visualize/bloodhound/wave/comparison.mp4) · [One-third speed](visualize/bloodhound/wave/slow.mp4) · [Bloodhound](visualize/bloodhound/wave/after.mp4) · [Opponent](visualize/bloodhound/wave/after_remote.mp4) · [Max](visualize/bloodhound/wave/max.mp4) · [Clear](visualize/bloodhound/wave/clear.mp4) · [ZipZap](visualize/bloodhound/wave/zip.mp4)

In the controlled Unity replay, Bloodhound outlined only four diagonal tiles on frames 68–75 and ruptured those tiles on frames 76–78. The same coordinates were verified for the opponent and the clear area. Max had one secondary opening. ZipZap outlined six additional cells after its three contacts, then ruptured all nine. No flags changed. Eighteen preview cancellations left no active objects. All 36 focused EditMode tests passed. The 28 client paths matched the isolated copy. The clean client.slnx build reported 331 warnings and 0 errors. Logs in /tmp/waveplay.

### ErosionDozer follow-up

[First studies](visualize/erosion_dozer/erosion_dozer_variants.gif) · [Round 2](visualize/erosion_dozer/round2/erosion_dozer_variants.gif) · [Comparison](visualize/erosion_dozer/comparison.mp4) · [Own](visualize/erosion_dozer/after.mp4) · [Opponent](visualize/erosion_dozer/after_remote.mp4) · [Five targets](visualize/erosion_dozer/max.mp4) · [Clear](visualize/erosion_dozer/clear.mp4) · [Edge](visualize/erosion_dozer/edge.mp4)

The user chose D, Heave. Controlled Unity playback on the own board selected three tiles on frames 46–55. Soil motion began on frames 56, 58 and 61. The mine exploded on frames 71–86. Only the six additional openings were outlined on frames 87–96 and ruptured on frames 97–100. Four flags stayed put. The red field uses a red tile surface and the shared opening particles remain green. The trailing still of the study does not delay the next action.

The five-target clip uses a synthetic snapshot matching the Max client configuration. The server action currently reads ErosionDozer_Normal.Size for both types. The visual follows actual targets. No server changes were made.

All 14 client paths matched. 18 preview checks, 43 focused EditMode cases passed. Clean client.slnx build with 331 warnings and 0 errors. Logs in /tmp/dozerplay.

### Gravedigger follow-up

[Four directions](visualize/gravedigger/gravedigger_variants.gif) · [Summary sheet](visualize/gravedigger/gravedigger_variants.png). The user chose A, Fresh Mound.

`Gravedigger.png` packs 50 active 96×84 sprites (12 PPU, Apollo palette): 20 dig frames (0.80 s — mound + tombstone rise, two shovel scoops with flying earth clods and dust) followed by 30 settle frames (1.20 s — debris scatter, mound/tombstone sink into landing dust) that play concurrently on a child lifetime while the actual recovered card spawns directly at `GravediggerPosition.Resolve` via `CardActionDraws` + `CardAddSnapshotHandler` + `CardFactory`. Opponent recoveries use `RemoteCard` (card back only) at the opponent's top-center grave spot; local recoveries use `LocalCard` at the bottom-center grave spot. Rapid repeat plays cleanly terminate any previous settle, and match teardown terminates all active effects immediately.

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 151/151 passed (including 4 new `GravediggerTests`), `client.slnx` build PASS with zero warnings on touched files. Logs in `/tmp/mines-leader-tests/20261223-074404`.

### MinefieldScout follow-up

[Four directions](visualize/minefield_scout/minefield_scout_variants.gif) · [Summary sheet](visualize/minefield_scout/minefield_scout_variants.png). The user chose A, Falcon Flyby.

`MinefieldScout.png` packs 35 crisp 32×32 sprites (12 PPU, Apollo palette): 4-frame flapping white scout falcon, ground shadow, 4-frame wind slipstream, 8-frame golden mine-sight ring, 6-frame golden star glint, and 12-frame fluttering feathers. `MinefieldScoutTimeline` infers horizontal (`0°`) or vertical (`90°`) orientation from actual `TargetCells` (supporting Max length and gaps), runs `ShowTargets` primary yellow selection, sweeps the falcon along the line triggering per-cell safe opens (`EnsureFree(animate: true)`) and mine flags (`FlagCell`) in exact flyover order, and then runs the shared secondary `ShowCascade` white outline and `OpenCells` rupture on `OpenedCells \ TargetCells`.

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 154/154 passed (including 3 new `MinefieldScoutTests`), `client.slnx` build PASS with zero warnings on touched files. Logs in `/tmp/mines-leader-tests/20261223-075705`.

### Excavator follow-up

[Four directions](visualize/excavator/excavator_variants.gif) · [Summary sheet](visualize/excavator/excavator_variants.png). The user chose A, Core Auger.

`Excavator.png` packs 39 crisp 40×40 sprites (12 PPU, Apollo palette): 4-frame spinning steel auger with T-handle, churning soil crest, 12-frame center earth debris burst, 8-frame arm dust kick, 8-frame metallic spark burst and 6-frame mine contact hit star. `ExcavatorTimeline` resolves the cross center via coordinate mode (supporting clipped edge crosses, missing-center crosses, and Max radius 3+), computes exact reaches for each active arm, runs `ShowTargets` primary yellow selection, drives radial ring-by-ring opens (`EnsureFree(animate: true)`) and mine flags (`FlagCell`), and then runs the shared secondary `ShowCascade` white outline and `OpenCells` rupture on `OpenedCells \ TargetCells`.

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 157/157 passed (including 3 new `ExcavatorTests`), `client.slnx` build PASS with zero warnings on touched files. Logs in `/tmp/mines-leader-tests/20261223-082613`.

### Sonar follow-up

[Four directions](visualize/sonar/sonar_variants.gif) · [Summary sheet](visualize/sonar/sonar_variants.png). The user chose B, Radar Sweep.

`Sonar.png` packs 11 crisp sprites (12 PPU, Apollo palette): 96×96 circular phosphor-lime radar grid, 96×96 12-o'clock sweep beam with 45° fading trailing wedge, 3 locking corner bracket stages (`24×24`), and 6 phosphor-lime blip frames (`24×24`). `SonarTimeline` computes the bounding-box midpoint and dynamic radar scale of `FlaggedCells`, orders discovered mines clockwise from north (`+Y`), flags each mine via `FlagCell` at the exact beam sweep frame with brackets and blip, and refreshes count-only `UpdatedFreeCells` via `OpenCells` without opening any closed tiles.

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 160/160 passed (including 3 new `SonarTests`), `client.slnx` build PASS with zero warnings on touched files. Logs in `/tmp/mines-leader-tests/20261223-084609`.

### Batch-10 board cards follow-up (16 CardType values with Max)

Ten sequential 4-direction studies presented in Lightbox, covering 10 card families (16 `CardType` enum values):

1. `OpponentBomb` — **B, Falling Bomb** (`OpponentBomb.png`, 24 sprites): cast-iron bomb drops onto the target cell, explodes mines (`ExplodeMines`) or opens safe cells with shared two-stage `ShowCascade` + `OpenCells`.
2. `ThermalVision` / `_Max` — **B, Thermal Scan** (`ThermalVision.png`, 9 sprites): horizontal cyan/amber scanner bar sweeps top-to-bottom across `TargetCells`, illuminating mines with frames, glow bursts and `CellEffectType.MineHighlight`.
3. `OpponentFlagErase` / `_Max` — **B, Flag Scorch** (`OpponentFlagErase.png`, 24 sprites): staggered sparks, fire tongues and dark smoke burn away `UnflaggedCells`, with fallback burst when no flags were present.
4. `OpponentFlagReshuffle` / `_Max` — **B, Dust Twister** (`OpponentFlagReshuffle.png`, 26 sprites): swirling dark smoke cloud, dust ring and orbiting puffs unflag old positions mid-spin and plant new flags as the twister settles.
5. `MineCluster` / `_Max` — **B, Cluster Mortar** (`MineCluster.png`, 20 sprites): central mortar shell lands with dust, splits into arcing sub-bombs along active cross arms, closes `TakenCells` outward by ring via `EnsureTaken`.
6. `CarpetBomb` / `_Max` — **C, Stone Roller** (`CarpetBomb.png`, 23 sprites): spinning stone roller detects horizontal (`0 deg`) or vertical (`90 deg`) backend line orientation, kicks earth debris and dust while closing `TakenCells`.
7. `DimensionRift` — **C, Twin Vortices** (`DimensionRift.png`, 37 sprites): counter-rotating arcane sigil vortices spin simultaneously on both `OwnerPlayer` and `TargetPlayer` boards, synchronizing the swap (`EnsureTaken`, `UnflagCell`, `FlagCell`, `OpenCells`) on `SwapFrame` with void ring, flash and star.
8. `Smoke` / `_Max` — **C, Ground Vent** (`Smoke.png`, 18 sprites): grey ground puffs and rising smoke plumes erupt outward ring-by-ring across `AffectedCells`, applying `CellEffectType.Smoke`.
9. `Frost` / `_Max` — **A, Ice Spikes** (`Frost.png`, 33 sprites): central ice spikes and shatter mist erupt while per-cell growing crystals and frost flashes expand outward across `AffectedCells`, applying `CellEffectType.Frost`.
10. `Blackout` / `_Max` — **C, Shadow Swarm** (`Blackout.png`, 21 sprites): imploding void ring and curving violet shadow wisps converge onto `AffectedCells` with void smoke puffs, applying `CellEffectType.Blackout` (safely handling null/empty `AffectedCells`).

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 183/183 passed (+23 new tests across 10 test suites), `client.slnx` build PASS (186 game / 13 framework FWR warnings, 0 new warnings). Logs in `/tmp/mines-leader-tests/20261223-092123`.

### Batch-20 remaining board cards follow-up (100% board-card coverage)

Ten sequential 4-direction studies presented in Lightbox. All 7 remaining board-targeting cards were approved and implemented; 3 non-board cards (`Medic`, `Shield`, `TrebuchetAimer`) were deferred per user feedback because they apply to the player/HUD rather than board tiles:

1. `FogOfWar` / `_Max` — **C, Seam Mist** (`FogOfWar.png`, 18 sprites): pale ground wisps and rising seam mist expand ring-by-ring across `AffectedCells`, applying `CellEffectType.Fog`.
2. `ChaosFog` — **B, Chaotic Breaches** (`ChaosFog.png`, 16 sprites): after `PlayDiceRoll`, irregular arcane breaches erupt into dark smoke across `AffectedCells`, applying `CellEffectType.Smoke`.
3. `FortuneBlast` — **B, Jackpot Coins** (`FortuneBlast.png`, 16 sprites): after `PlayDiceRoll`, spinning gold coins drop onto `TakenCells` with golden hit stars and sparks, closing cells via `EnsureTaken` before `OpenCells`.
4. `ChaosDiamond` — **D, Prism Pulse** (`ChaosDiamond.png`, 15 sprites): after `PlayDiceRoll`, an expanding cyan/white diamond prism outline + ice flash sweeps outward from center, flagging mines and opening direct safe cells before shared two-stage `ShowCascade` + `OpenCells`.
5. `ChaosScout` — **D, Rolling Die** (`ChaosScout.png`, 18 sprites): after `PlayDiceRoll`, a bouncing spinning die rolls along horizontal or vertical `TargetCells`, kicking earth dust on safe opens and gold sparks on flagged mines before shared `ShowCascade` + `OpenCells`.
6. `FortuneCookie` — **C, Golden Pillars** (`FortuneCookie.png`, 7 sprites): after `PlayDiceRoll`, staggered warm golden light shafts + impact stars illuminate each mine in `AffectedCells` with `CellEffectType.MineHighlight`.
7. `Purge` — **D, Emerald Cleanse** (`Purge.png`, 21 sprites): an emerald shockwave ring and flash expand from the center of debuffed cells with lime cleanse stars over each affected cell (or a center board pulse if no debuffs are active).

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 196/196 passed (+13 new tests + updated `CardBoardPlaybackTests`), `client.slnx` build PASS (186 game / 13 framework FWR warnings, 0 new warnings). Logs in `/tmp/mines-leader-tests/20261223-094933`.

### Batch-Buffs player-effect cards follow-up (11 card families, 13 CardType values with Max)

All 11 player-effect / buff / debuff cards studied over the real 512x288 HUD backdrop (`backdrop_512.png`, 12 PPU) across sequential 4-direction Lightbox slides (Round 1 + Round 2 for `Shield` and `Adrenaline`) and implemented on the `UI` overlay layer (`order = 5000`, matching `Gravedigger`) using shared `PlayerHudAnchor` geometry:

1. `Medic` — **C, Heart Beacon above hand** (`Medic.png`, 16 sprites): crimson-red heart emblem pulses above the player's hand inside expanding emerald rings and golden heal crosses alongside `_floatingText.Show`.
2. `Shield` — **Round 2 A, Knight Shield + Spark Deflection** (`Shield.png`, 23 sprites): steel knight heater shield with gold rim rises above hand, deflecting incoming yellow impact sparks off its rim inside a cyan shield ring.
3. `Adrenaline` / `_Max` — **Round 2 B, Shattered Flask -> 3 Turn Pips** (`Adrenaline.png`, 16 sprites): crimson vial shatters above hand, scattering glass shards and fanning 3 glowing gold Turn pips upward.
4. `Overclock` — **C, Cyan Overdrive + Turn-Plus Emblem** (`Overclock.png`, 23 sprites): cyan overdrive rings and sparks accelerate around a rising gold `TurnPlus_0` emblem (`Turn` pip + `+` badge), clearly signaling extra turn time/actions.
5. `CoinToss` — **C, Golden Turn-Pip Salute** (`CoinToss.png`, 26 sprites): after `PlayCoinFlip` (with post-flip cancellation guard), fans 5 glowing gold Turn pips with golden ring/sparks on heads or 5 dimmed Turn pips with smoke ring on tails.
6. `Lockdown` — **A, Handcuffs centered above hand** (`Lockdown.png`, 10 sprites): steel handcuffs snap shut over a dimmed Turn pip centered above the opponent's hand with flash and impact ring.
7. `Focus` — **C, Focus Lens above hand** (`Focus.png`, 8 sprites): converging amber-cyan crosshair aperture locks onto the hand center with golden spark bursts.
8. `PowerSurge` — **C, Glowing Card Fan above hand** (`PowerSurge.png`, 15 sprites): five glowing fan cards unfurl above hand with crimson-gold surge ring and sparks.
9. `Embargo` — **C, Crimson Wax Seal centered above hand** (`Embargo.png`, 15 sprites): crimson wax seal stamped with a golden `X` slams down into a fiery ember ring centered above the opponent's hand.
10. `TrebuchetAimer` / `_Max` — **A, Reticle above hand -> Buffs slot** (`TrebuchetAimer.png`, 8 sprites): golden siege reticle locks above hand and arcs cleanly to `PlayerHudAnchor.Buffs` with a landing burst.
11. `SoulLink` — **B, Crimson-Violet Chain between Kings** (`SoulLink.png`, 16 sprites): undulating 16-link crimson-violet arcane chain spans `PlayerHudAnchor.King(caster)` to `PlayerHudAnchor.King(target)` with void shockwave rings and arcane bursts on both Kings.

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 198/198 passed (+2 `PlayerBuffVfxTests`), `client.slnx` build PASS (186 game / 13 framework FWR warnings, 0 new warnings). Logs in `/tmp/mines-leader-tests/20261223-104018`.

### Batch-Final Resource & Hand/Deck cards follow-up (100% playable card VFX coverage)

All 14 remaining playable cards (6 Resource + 8 Hand/Deck; `Dud` is unplayable and injected by `SabotageDeck`) approved across 14 sequential 4-option Lightbox slides and implemented on the `UI` overlay layer (`order = 5000`, 12 PPU, Apollo palette):

1. `BloodPact` — **B, Split Heart -> Resources** (`BloodPact.png`, 13 sprites): heart shivers and splits into left/right halves with fire sparks while 3 mana orbs and 2 Turn pips orbit upward.
2. `DoubleOrNothing` — **A, Mana Crystal Split x2 / Shatter x0** (`DoubleOrNothing.png`, 26 sprites): after `PlayCoinFlip` (with cancellation guard), splits a swelling crystal into 2 bright crystals inside cyan ring + gold sparks on heads, or shatters into dimmed shards + smoke ring on tails.
3. `GamblersRuin` — **C, Golden Roulette Wheel** (`GamblersRuin.png`, 20 sprites): after `PlayCoinFlip` (with cancellation guard), spins a golden roulette wheel that bursts into 3 gold cards + 2 mana orbs on heads, or smoke ring + 2 falling dim cards on tails.
4. `ManaFountain` — **B, Arcane Well Ripples -> 1..5 Crystals** (`ManaFountain.png`, 15 sprites): after `PlayDiceRoll` (with cancellation guard), opens dual cyan well ripples and lifts `RolledAmount` (clamped 1..5) mana crystals.
5. `ManaSurge` — **B, Triple Mana Crystal Triad** (`ManaSurge.png`, 15 sprites): expands cyan shockwave ring + ice star while 3 mana crystals rise in a triad.
6. `Siphon` — **D, King-to-King Mana Drain Arc** (`Siphon.png`, 19 sprites): violet-cyan arched siphon wave with 3 travelling mana orbs drains from `PlayerHudAnchor.King(victim)` (void ring) to `PlayerHudAnchor.King(recipient)` (cyan ring).
7. `CardThief` — **D, Twin Shadow Portals** (`CardThief.png`, 16 sprites): shadow portal at opponent's hand swallows a red card and a second shadow portal at caster's hand pops out a glowing gold card with star burst.
8. `HandScramble` — **C, Chaos Scatter & Snap Back** (`HandScramble.png`, 15 sprites): violet chaos ring scatters 5 spinning cards above opponent's hand and snaps them back with a void hit star.
9. `MirrorMatch` — **A, Vertical Cyan Mirror Beam** (`MirrorMatch.png`, 9 sprites): snappy 0.5 s vertical cyan mirror beam reflects a red card into a blue card with an ice flash right before dispatching `payload.CopiedAction` (with cancellation guard).
10. `MysticDraw` — **A, Mystic Portal** (`MysticDraw.png`, 24 sprites): after `PlayCoinFlip` (with cancellation guard), opens a violet portal emitting 2 golden cards + star on heads or pulling 2 dimmed cards into smoke on tails.
11. `Recycler` — **D, Renewal Bloom** (`Recycler.png`, 16 sprites): old dim card tumbles away left while a lime ring blooms and 2 fresh lime cards pop up right.
12. `SabotageDeck` — **D, Deck Slip (no fire)** (`SabotageDeck.png`, 10 sprites): opponent's red deck parts sideways, skull `Dud` card slides into the gap, and the deck snaps shut with a subtle dark smoke ring (no flames per user note).
13. `Salvage` — **A, 3-Card Selection Fan** (`Salvage.png`, 16 sprites): 3 cards fan out above hand; the card at `payload.ChosenIndex` flares gold with star + cyan ring and rises while the other 2 fade.
14. `Scavenger` — **A, Sparkling Card Fan** (`Scavenger.png`, 17 sprites): blue/lime/red card fan opens inside a golden ring with twin golden hit-star sparkles.

`tools/scripts/check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend` passed cleanly: format PASS, ContainerGenerator.Verify PASS, Unity EditMode 198/198 passed, `client.slnx` build PASS (186 game / 13 framework FWR warnings, 0 new warnings). Logs in `/tmp/mines-leader-tests/20261223-111420`.
