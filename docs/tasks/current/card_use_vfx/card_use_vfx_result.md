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
