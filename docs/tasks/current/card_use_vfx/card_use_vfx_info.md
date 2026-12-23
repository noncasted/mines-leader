---
task: card_use_vfx
status: completed
phase: completed
created: 2026-12-20
updated: 2026-12-23
total_steps: 47
completed_steps: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47]
blocked_steps: []
---
## Task: Make card plays legible

### What I want
From docs/tasks/plan/card_use_vfx.md. Show who played which card, when it took effect, where and what changed without sound or logs. Cover Max variants and distinguish sides through position and motion.

### Goal
Connect confirmed reveal and action in one short accent. Preserve snapshot order, once-only delivery and supported previews. Reuse effects, remove duplicates. Use separate prefabs for new effects with Lifetime cleanup. Await IGameRandom before showing results without timing assumptions.

### Context
Keep existing icon references. Only PixelLab MCP for new art. Exclude icon redraws, tutorial, vfx_pools, PlayCoinFlip and PlayDiceRoll calls and GameRandom internals. Paths below relative to client/Assets/GamePlay or Cards/Entities inside it. Unity imports new files via GamePlay.asmdef (GamePlay.csproj).

## Implementation plan

#### [1] Coverage
- **Status:** [x] completed
- **Goal:** All enum names covered.
- **How:** Map source, targets, visible outcome and variants from shared/Domain/CardType.cs and Actions/*/Card*Action.cs into coverage.md.
- **Check:** All enum names covered.
- **Files:** coverage.md, .claude/docs/{GAMEPLAY,CLAUDE_MISTAKES}.md
- **Depends on:** —
- **Blocks:** 3,4,5

#### [2] Baseline
- **Status:** [x] completed
- **Goal:** Playable clips with both perspectives.
- **How:** Capture silent local and remote examples in an isolated Unity copy before edits.
- **Check:** Playable clips with both perspectives.
- **Files:** before_local.mp4, before_remote.mp4
- **Depends on:** —
- **Blocks:** 3,4,5

#### [3] Confirmed use
- **Status:** [x] completed
- **Goal:** One accent after reveal, none on drag cancellation.
- **How:** Trace Services/Sync/CardActionSnapshotHandler.cs and States/{Local/Drop/CardLocalDrop,Remote/Drop/CardRemoteDrop}.cs. Accent the visible card at dispatch following CardDropMotion.
- **Check:** One accent after reveal, none on drag cancellation.
- **Files:** Card{Local,Remote}DropOptions.asset, CardDropMotion.cs, Card{Local,Remote}Drop.cs, CardActionSnapshotHandler.cs, CardUsePlayback.cs, CardUsePlaybackTests.cs, matching metas, GamePlay.Tests.asmdef
- **Depends on:** 2 (baseline frozen)
- **Blocks:** 6

#### [4] Board
- **Status:** [x] completed
- **Goal:** Readable numbers and flags, ordered results including random outcomes.
- **How:** Inspect Actions/{Scout,CrossBoard,ZipZap}/Card*Action.cs and reuse ZipZap and CardVfxFactory patterns for cell, area and chain.
- **Check:** Readable numbers and flags, ordered results including random outcomes.
- **Files:** Actions/{Scout,ZipZap,CrossBoard except Aimer}/Card*Action.cs, Common/CardBoardPlayback.cs, Tests/Cards/CardBoardPlaybackTests.cs and metas, MenuScopeExtensions.cs, MenuCardPreviewPlayer.cs, gameplay and mistakes docs
- **Depends on:** 1,2 (baseline frozen)
- **Blocks:** 6

#### [5] Player and hand
- **Status:** [x] completed
- **Goal:** Visible accurate signed amounts, hand and status targets on either side.
- **How:** Connect Actions/{Hand,Buff,Resource}/Card*Action.cs to affected cards and player indicators using Common/CardResourceFloatingText.cs as analogue.
- **Check:** Visible accurate signed amounts, hand and status targets on either side.
- **Files:** Actions/{Buff,Resource,Hand,Common/CardResourceFloatingText,CrossBoard/CardTrebuchetAimer}, CardFactory.cs, Card{Add,Remove}SnapshotHandler.cs, CardActionDrawsTests.cs, Services/FloatingText/GameFloatingText{View,Builder,Request}.cs and metas
- **Depends on:** 1,2 (baseline frozen)
- **Blocks:** 6

#### [6] Integration
- **Status:** [x] completed
- **Goal:** No stuck or repeated effects, no early reveal. Clips cover area, chain, resource, hand, status, random and both sides.
- **How:** Verify Unity compilation, rapid uses, cancelled drag, exit, supported preview interruption via client/Assets/Menu/Decks/Preview/MenuCardPreviewPlayer.cs. Capture silent results.
- **Check:** No stuck or repeated effects, no early reveal. Clips cover area, chain, resource, hand, status, random and both sides.
- **Files:** after_local.mp4, after_remote.mp4, cancelled_drag.mp4, recordings.md, files.md
- **Depends on:** 3,4,5
- **Blocks:** —

#### [7] Confirmation payloads
- **Status:** [x] completed
- **Goal:** No confirmation on rejected Dud. Aimer identifies its owner.
- **How:** Remove false CardUse in backend/Game/GamePlay/Cards/Hand/Dud.cs and set the existing TargetPlayer field in CrossBoard/TrebuchetAimer.cs to the invoker. Test both in backend/Tools/Tests/Game/PlayerCardTests.cs.
- **Check:** No confirmation on rejected Dud. Aimer identifies its owner.
- **Files:** backend/Game/GamePlay/Cards/{Hand/Dud,CrossBoard/TrebuchetAimer}.cs, backend/Tools/Tests/Game/PlayerCardTests.cs
- **Depends on:** 1
- **Blocks:** —

### Key files

| File | Role |
|---|---|
| Actions/Common/CardActionSyncDispatcher.cs | Shared with previews and nested effects |
| Actions/Common/CardVfxFactory.cs | Lifetime-bound prefab instance |

### Docs to read
- .agents/docs/GAMEPLAY.md and CARD_EFFECTS.md for snapshots and values.
- tools/framework/.claude/docs/ ARCHITECTURE_PATTERNS, GAMEPLAY_ARCHITECTURE, COMMON_LIFETIMES, COMMON_CONTAINER, HIERARCHY_BINDINGS and API_DESIGN_FULL for client design, prefabs and cancellation.

### Risks
Preview contexts lack live cards. A nested action must not replay a reveal.

### Follow-up: design one card at a time

The user rejected the broad visual pass and requested a unique idea followed by visual alternatives in Lightbox. The first card is ChainReaction. The user chose B, Jumping ember, from four animated options. The previous pass remains the baseline. Limit this round to this card.

#### [8] Jumping ember
- **Status:** [x] completed
- **Goal:** Match the arc, flame ring and closing motion of the approved B study.
- **How:** Use the existing factory, a dedicated prefab and the PixelLab parts under visualize/chain_reaction. Animate the ordered targets and newly closed tiles. Do not mark hidden spawned mines.
- **Files:** client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/CardChainReactionAction.cs, associated prefab and tests under GamePlay/Tests/Cards/CardBoardPlaybackTests.cs.
- **Check:** Compare against B, test cancellation and updates.
- **Depends on:** 4, Lightbox choice B
- **Blocks:** 9 final replay

#### [9] Record and verify
- **Status:** [x] completed
- **Goal:** Show the change in Unity, including two flights between three targets.
- **How:** Isolate the editor, capture before, then replay after syncing step 8.
- **Files:** visualize/chain_reaction
- **Check:** Verify the clips, preview cancellation and focused EditMode tests.
- **Depends on:** 8 for after footage
- **Blocks:** —

### Follow-up: ZipZap

After the first card the user asked to proceed with ZipZap. First round A and D were the direction, with a stronger impact requested. Round two D (Overload) was selected in Lightbox.

#### [10] Overload
- **Status:** [x] completed
- **Goal:** Match the selected second-round D with a rapid chain, persistent live arcs and a single final strike from above.
- **How:** Adapt the existing card-specific line and prefab. Keep lifetime ownership and actual payload order, short chains and cancellation.
- **Files:** client/Assets/GamePlay/Cards/Entities/Actions/ZipZap, corresponding assets and GamePlay/Tests/Cards.
- **Check:** Match visualize/zip_zap/round2/D_overload, verify focused tests and outcome.
- **Depends on:** 9, Lightbox choice D
- **Blocks:** 11 final replay

#### [11] Replay and validate
- **Status:** [x] completed
- **Goal:** Capture equivalent before/after game snapshots.
- **How:** Freeze a separate Unity copy before production changes. Exercise gameplay, single-target strikes, cancellation and EditMode tests.
- **Files:** visualize/zip_zap/round2
- **Check:** Compare recorded motion and board outcome. No residual actors after interruption.
- **Depends on:** 10 for after footage
- **Blocks:** —

### Follow-up: Trebuchet

The user accepted Trebuchet as the next card in the one-at-a-time process. Concept: Siege stamp. The shadow meets the incoming boulder at impact. Show the affected diamond and keep hidden mines concealed.

#### [12] Visual studies
- **Status:** [x] completed
- **Goal:** Four alternatives in Lightbox for a user choice.
- **How:** PixelLab MCP, Apollo palette and actual board tiles. Compare trajectory, projectile, impact and closure.
- **Files:** visualize/trebuchet
- **Check:** Review at native resolution and enlarged. Record the choice.
- **Depends on:** 11
- **Blocks:** 13

#### [13] Selected Trebuchet
- **Status:** [x] completed
- **Goal:** Match the approved motion in Unity.
- **How:** Existing prefab factory, action dispatcher, cancellation and cell updates.
- **Files:** client/Assets/GamePlay/Cards/Entities/Actions/CrossBoard/CardTrebuchetAction.cs and associated views, assets and tests
- **Check:** Payload order, cancellation, affected tiles, no hidden mine locations.
- **Depends on:** 12
- **Blocks:** 14 final replay

#### [14] Verify and compare
- **Status:** [x] completed
- **Goal:** Record both sides and run tests.
- **How:** Freeze the baseline separately before production edits. Capture again after selection.
- **Files:** visualize/trebuchet
- **Check:** Compare real Unity captures and confirm clean cancellation and build.
- **Depends on:** 13 for final capture
- **Blocks:** —

### Follow-up: Bloodhound

The user accepted Bloodhound as the next card in the one-at-a-time process. Concept: On the scent. A chestnut hound tracks a mine and springs clear before the blast. Show the opened area and updated counts.

#### [15] Visual studies
- **Status:** [x] completed
- **Goal:** Four alternatives in Lightbox for a user choice.
- **How:** PixelLab MCP, Apollo palette and actual board tiles. Compare search, signal, detonation and reveal.
- **Files:** visualize/bloodhound
- **Check:** Review at native resolution and enlarged. Record the choice.
- **Depends on:** 14
- **Blocks:** 16

#### [16] Selected Bloodhound
- **Status:** [x] completed
- **Goal:** Match the approved motion in Unity.
- **How:** Existing prefab factory, action dispatcher, cancellation and cell updates.
- **Files:** client/Assets/GamePlay/Cards/Entities/Actions/Scout/CardBloodhoundAction.cs and associated views, assets and tests
- **Check:** Payload order, cancellation, affected tiles, only reported detonations.
- **Depends on:** 15
- **Blocks:** 17 final replay

#### [17] Verify and compare
- **Status:** [x] completed
- **Goal:** Record both sides and run tests.
- **How:** Freeze the baseline separately before production edits. Capture again after selection.
- **Files:** visualize/bloodhound
- **Check:** Compare real Unity captures and confirm clean cancellation and build.
- **Depends on:** 16 for final capture
- **Blocks:** —

### All card effects — preserve the two selection stages

Direct targets must be legible. A dedicated cue such as claws can stand in for the primary highlight. All subsequently opened tiles get the secondary highlight before normal rupture. Count-only neighbours do not participate.

#### [18] Share secondary highlight and restore normal rupture for Bloodhound spill
- **Status:** [x] completed
- **Goal:** Share secondary highlight and restore normal rupture for Bloodhound spill.
- **How:** Follow the existing cell selection and opening path.
- **Files:** CardBoardPlayback, Bloodhound and tests
- **Check:** Direct, secondary and count-only tiles stay distinct, including on cancellation.
- **Depends on:** 17
- **Blocks:** 20

#### [19] Audit every card and connect other missing secondary highlights
- **Status:** [x] completed
- **Goal:** Audit every card and connect other missing secondary highlights.
- **How:** Follow the existing cell selection and opening path.
- **Files:** Other card actions, tests and gameplay guidance
- **Check:** Direct, secondary and count-only tiles stay distinct, including on cancellation.
- **Depends on:** 17
- **Blocks:** 20

#### [20] Replay both sides, Max, empty search and preview cancellation
- **Status:** [x] completed
- **Goal:** Replay both sides, Max, empty search and preview cancellation.
- **How:** Follow the existing cell selection and opening path.
- **Files:** visualize/bloodhound/wave
- **Check:** Direct, secondary and count-only tiles stay distinct, including on cancellation.
- **Depends on:** 18, 19 for final capture
- **Blocks:** —

### ErosionDozer — Follow the vein

The card pickaxe hits a tile. A fracture travels across the direct targets, then the common outline and rupture show the additional openings. Use actual payload coordinates. Client Max configuration selects five cells while the current server action always reads the normal size.

#### [21] Study four pickaxe and fracture treatments in Lightbox
- **Status:** [x] completed
- **Goal:** Study four pickaxe and fracture treatments in Lightbox.
- **How:** Preserve shared cell cues and use real board sprites.
- **Files:** visualize/erosion_dozer
- **Check:** Direct, secondary and count-only tiles stay distinct, including on cancellation.
- **Depends on:** 20
- **Blocks:** 22

#### [22] Implement only the selected ErosionDozer treatment
- **Status:** [x] completed
- **Goal:** Implement only the selected ErosionDozer treatment.
- **How:** Preserve shared cell cues and use real board sprites.
- **Files:** ErosionDozer action, assets and tests
- **Check:** Direct, secondary and count-only tiles stay distinct, including on cancellation.
- **Depends on:** 21
- **Blocks:** 23

#### [23] Capture and check targets, secondary outline and rupture
- **Status:** [x] completed
- **Goal:** Capture and check targets, secondary outline and rupture.
- **How:** Preserve shared cell cues and use real board sprites.
- **Files:** visualize/erosion_dozer
- **Check:** Direct, secondary and count-only tiles stay distinct, including on cancellation.
- **Depends on:** 22 for final capture
- **Blocks:** —

### Gravedigger — Fresh Mound

Four distinct directions in Lightbox (Fresh Mound, Undead Reach, Soul Lantern, Crypt Vault) on the real 12-PPU game backdrop. User chose A, Fresh Mound. The mound and tombstone rise at the player's side of the center lane, the shovel digs twice throwing Apollo earth clods, the actual recovered card spawns directly out of the dug trench into the player's hand (face-up for local, face-down card back for opponent), and the mound settles back into dust on a child lifetime.

#### [24] Study four distinct Gravedigger directions in Lightbox
- **Status:** [x] completed
- **Goal:** Four meaningfully different visual directions on the real game backdrop at 12 PPU in Apollo palette.
- **How:** Compose 56-frame animations (25 fps) in `visualize/gravedigger` with real `Game_Cards.aseprite` sprites and existing PixelLab VFX sheets remapped to Apollo.
- **Files:** visualize/gravedigger
- **Check:** Review key frames and composed sheet, record Lightbox selection.
- **Depends on:** 23
- **Blocks:** 25

#### [25] Pack atlas, prefab and implement Fresh Mound with grave-origin card recovery
- **Status:** [x] completed
- **Goal:** Match the approved A study cleanly in Unity with Lifetime cleanup and grave-origin card spawning.
- **How:** Pack 50 active frames (`Dig_0..19`, `Settle_0..29`) into `Gravedigger.png`, create `Gravedigger.prefab` on the `UI` overlay layer (`order = 5000`), register in `GamePlayPrefabs`, implement `GravediggerPosition`, `GravediggerView`, `CardGravediggerAction.Snapshot`, and wire `CardActionDraws` + `CardAddSnapshotHandler` + `CardFactory` to spawn Gravedigger/MirrorMatch-copied draws from the grave anchor.
- **Files:** client/Assets/Art/Game/Vfx/Gravedigger.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/Gravedigger.prefab, client/Assets/GamePlay/Cards/Entities/Actions/Hand/{GravediggerPosition,GravediggerView,CardGravediggerAction,CardActionDraws}.cs, CardFactory.cs, CardAddSnapshotHandler.cs, CardActionSyncRegistrationExtensions.cs, GamePlay.asset, GamePlayPrefabs.cs
- **Check:** Zero stuck sprites on cancellation or rapid repeat plays, opponent card remains face-down, ordinary draws unchanged.
- **Depends on:** 24
- **Blocks:** 26

#### [26] Verify formatting, container generator, Unity EditMode tests and client build
- **Status:** [x] completed
- **Goal:** Add focused EditMode tests and pass `run-tests.sh --skip-backend`.
- **How:** Add `GravediggerTests.cs` covering local/remote/preview grave positions, `CardActionDraws` grave tagging (including `MirrorMatch`), and cancelled-lifetime safety. Run `check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/Tests/Cards/GravediggerTests.cs
- **Check:** All 151 `GamePlay.Tests` passing, container generator verified, zero warnings on touched files.
- **Depends on:** 25
- **Blocks:** —

### MinefieldScout — Falcon Flyby

Four distinct directions in Lightbox (Falcon Flyby, Sapper Probe, Spyglass Sweep, Scanner Wave) on the real 12-PPU board with shared primary selection and mandatory secondary cascade outline + rupture. User chose A, Falcon Flyby. The white scout falcon swoops along horizontal or vertical lines of any length (including Max and gaps), kicking up feathers as safe tiles open and flashing a golden ring + star as mines flag, followed by the shared secondary cascade highlight and rupture.

#### [27] Study four distinct MinefieldScout directions in Lightbox
- **Status:** [x] completed
- **Goal:** Four meaningfully different visual directions on the real 12-PPU board in Apollo palette, preserving two-stage reveal.
- **How:** Render 88-frame (50 fps) studies in `visualize/minefield_scout` with unmodified `Highlight_Select`, `Flag_Show`, `Highlight_Show`, `Open`, and remapped Apollo PixelLab sheets.
- **Files:** visualize/minefield_scout
- **Check:** Self-check frames and sheet, record Lightbox selection.
- **Depends on:** 26
- **Blocks:** 28

#### [28] Pack falcon atlas, prefab and implement MinefieldScout flyby with shared cascade
- **Status:** [x] completed
- **Goal:** Match approved A in Unity for horizontal and vertical lines of any length, both boards and menu previews.
- **How:** Pack 35 sprites (`32×32`, 12 PPU) into `MinefieldScout.png`, create `MinefieldScout.prefab`, register in `GamePlayPrefabs`, implement `MinefieldScoutTimeline`, `MinefieldScoutView` and `CardMinefieldScoutAction.Snapshot` keeping `ShowTargets` -> flyby open/flag -> `ShowCascade` -> `OpenCells`.
- **Files:** client/Assets/Art/Game/Vfx/MinefieldScout.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/MinefieldScout.prefab, client/Assets/GamePlay/Cards/Entities/Actions/Scout/{MinefieldScoutTimeline,MinefieldScoutView,CardMinefieldScoutAction}.cs, CardActionSyncRegistrationExtensions.cs, GamePlay.asset, GamePlayPrefabs.cs
- **Check:** Horizontal/vertical rotation, gaps, two-stage cascade outline, clean Lifetime cancellation.
- **Depends on:** 27
- **Blocks:** 29

#### [29] Add focused MinefieldScout tests and verify build
- **Status:** [x] completed
- **Goal:** Cover horizontal/vertical lines, gaps, cascade separation, and mid-flight cancellation, and pass full client gate.
- **How:** Add `MinefieldScoutTests.cs` and run `check-format.sh` + `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/Tests/Cards/MinefieldScoutTests.cs
- **Check:** 154/154 `GamePlay.Tests` passing, ContainerGenerator verified, 0 new FWR warnings.
- **Depends on:** 28
- **Blocks:** —

### Excavator — Core Auger

Four distinct directions in Lightbox (Core Auger, Burrow Moles, Trench Shovel, Seismic Cross) on the real 12-PPU board with shared primary selection and mandatory secondary cascade outline + rupture. User chose A, Core Auger. A spinning iron auger plunges into the cross center throwing earth debris, driving churning soil crests outward along each active arm — opening safe cells with dust and sparking with metallic clinks before flagging mines, followed by the shared secondary cascade highlight and rupture.

#### [30] Study four distinct Excavator directions in Lightbox
- **Status:** [x] completed
- **Goal:** Four meaningfully different cross-clearance directions on the real 12-PPU board in Apollo palette, preserving two-stage reveal.
- **How:** Render 90-frame (50 fps) studies in `visualize/excavator` with unmodified `Highlight_Select`, `Flag_Show`, `Highlight_Show`, `Open`, and remapped Apollo PixelLab sheets.
- **Files:** visualize/excavator
- **Check:** Self-check key frames and sheet, record Lightbox selection.
- **Depends on:** 29
- **Blocks:** 31

#### [31] Pack auger atlas, prefab and implement Excavator radial drill with shared cascade
- **Status:** [x] completed
- **Goal:** Match approved A in Unity for full, clipped, missing-center and Max crosses, both boards and menu previews.
- **How:** Pack 39 sprites (`40×40`, 12 PPU) into `Excavator.png`, create `Excavator.prefab`, register in `GamePlayPrefabs`, implement `ExcavatorTimeline`, `ExcavatorView` and `CardExcavatorAction.Snapshot` keeping `ShowTargets` -> radial drill/flag/open -> `ShowCascade` -> `OpenCells`.
- **Files:** client/Assets/Art/Game/Vfx/Excavator.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/Excavator.prefab, client/Assets/GamePlay/Cards/Entities/Actions/Scout/{ExcavatorTimeline,ExcavatorView,CardExcavatorAction}.cs, CardActionSyncRegistrationExtensions.cs, GamePlay.asset, GamePlayPrefabs.cs
- **Check:** Mode center inference, active arm reaches, two-stage cascade outline, clean Lifetime cancellation.
- **Depends on:** 30
- **Blocks:** 32

#### [32] Add focused Excavator tests and verify build
- **Status:** [x] completed
- **Goal:** Cover full cross, clipped/Max cross without center, cascade separation, and mid-drill cancellation, and pass full client gate.
- **How:** Add `ExcavatorTests.cs` and run `check-format.sh` + `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/Tests/Cards/ExcavatorTests.cs
- **Check:** 157/157 `GamePlay.Tests` passing, ContainerGenerator verified, 0 new FWR warnings.
- **Depends on:** 31
- **Blocks:** —

### Sonar — Radar Sweep

Four distinct directions in Lightbox (Belfry Toll, Radar Sweep, Bat Echo, Tuning Ripple) on the real 12-PPU board. User chose B, Radar Sweep. A circular phosphor-lime tactical radar grid scales over the bounding box of discovered mines while a 360° clockwise beam sweeps from 12 o'clock, locking each detected mine with corner reticle brackets, a phosphor blip, and standard `Flag_Show`, followed by count-only neighbour updates.

#### [33] Study four distinct Sonar directions in Lightbox
- **Status:** [x] completed
- **Goal:** Four meaningfully different mine-detection directions on the real 12-PPU board in Apollo palette.
- **How:** Render 76-frame (50 fps) studies in `visualize/sonar` with unmodified tiles and `Flag_Show`, plus remapped Apollo PixelLab sheets.
- **Files:** visualize/sonar
- **Check:** Self-check key frames and sheet, record Lightbox selection.
- **Depends on:** 32
- **Blocks:** 34

#### [34] Pack radar atlas, prefab and implement Sonar clockwise sweep
- **Status:** [x] completed
- **Goal:** Match approved B in Unity for any cluster or single mine, both boards and menu previews.
- **How:** Pack 11 sprites (96×96 grid & beam + 24×24 brackets & blips, 12 PPU) into `Sonar.png`, create `Sonar.prefab`, register in `GamePlayPrefabs`, implement `SonarTimeline`, `SonarView` and `CardSonarAction.Snapshot`.
- **Files:** client/Assets/Art/Game/Vfx/Sonar.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/Sonar.prefab, client/Assets/GamePlay/Cards/Entities/Actions/Scout/{SonarTimeline,SonarView,CardSonarAction}.cs, CardActionSyncRegistrationExtensions.cs, GamePlay.asset, GamePlayPrefabs.cs
- **Check:** Clockwise angular ordering from north, dynamic scale, zero false openings, clean Lifetime cancellation.
- **Depends on:** 33
- **Blocks:** 35

#### [35] Add focused Sonar tests and verify build
- **Status:** [x] completed
- **Goal:** Cover clockwise flagging order, single-mine center/scale, neighbour count updates, and mid-sweep cancellation, and pass full client gate.
- **How:** Add `SonarTests.cs` and run `check-format.sh` + `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/Tests/Cards/SonarTests.cs
- **Check:** 160/160 `GamePlay.Tests` passing, ContainerGenerator verified, 0 new FWR warnings.
- **Depends on:** 34
- **Blocks:** —

### Batch-10 Board Cards (16 CardType enum values with Max)

Ten sequential 4-choice Lightbox studies covering OpponentBomb (B), ThermalVision (B), OpponentFlagErase (B), OpponentFlagReshuffle (B), MineCluster (B), CarpetBomb (C), DimensionRift (C), Smoke (C), Frost (A), and Blackout (C).

#### [36] Study four distinct directions for 10 board cards in Lightbox
- **Status:** [x] completed
- **Goal:** Present 10 sequential 4-option Lightbox slides (40 animated 12-PPU Apollo studies) for direct click selection.
- **How:** Render 48-frame studies under `visualize/{opponent_bomb,thermal_vision,opponent_flag_erase,opponent_flag_reshuffle,mine_cluster,carpet_bomb,dimension_rift,smoke,frost,blackout}` and record all 10 selections.
- **Files:** docs/tasks/current/card_use_vfx/visualize/*
- **Check:** Visual self-check on all 10 sheets and all 10 Lightbox answers captured cleanly.
- **Depends on:** 35
- **Blocks:** 37

#### [37] Pack 10 atlases, prefabs and implement all 10 card VFX in Unity
- **Status:** [x] completed
- **Goal:** Implement all 10 approved directions in Unity with Apollo 12-PPU atlases, Field-layer prefabs, Menu-safe Snapshot dependencies, Lifetime cleanup, dual-axis CarpetBomb, dual-board DimensionRift, and shared ShowCascade on OpponentBomb.
- **How:** Pack 231 sprites across 10 atlases, create 10 prefabs, update `GamePlay.asset`, `GamePlayPrefabs.cs`, `CardActionSyncRegistrationExtensions.cs`, and write 10 `*Timeline.cs`, `*View.cs`, and `Card*Action.cs` sets.
- **Files:** client/Assets/Art/Game/Vfx/*.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/*.prefab, client/Assets/GamePlay/Cards/Entities/Actions/{CrossBoard,Scout}/*, GamePlay.asset, GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs
- **Check:** GUID/sprite cross-check 100%, formatting clean, Menu-safe DI.
- **Depends on:** 36
- **Blocks:** 38

#### [38] Add 10 EditMode test suites and pass client verification gate
- **Status:** [x] completed
- **Goal:** Cover all 10 new timelines (ordering, dual-axis/dual-board/cascade/empty cases, Lifetime cancellation) and pass format, ContainerGenerator, EditMode and client build.
- **How:** Add 10 `*Tests.cs` files (+23 tests) and run `check-format.sh` + `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/Tests/Cards/{OpponentBomb,ThermalVision,OpponentFlagErase,OpponentFlagReshuffle,MineCluster,CarpetBomb,DimensionRift,Smoke,Frost,Blackout}Tests.cs
- **Check:** 183/183 `GamePlay.Tests` PASS, ContainerGenerator.Verify PASS, client.slnx PASS with 0 new warnings.
- **Depends on:** 37
- **Blocks:** —

### Batch-20 Remaining Board Cards (7 card families, completing 100% of board cards)

Ten sequential 4-choice Lightbox studies presented. User selected all 7 board cards — FogOfWar (C), ChaosFog (B), FortuneBlast (B), ChaosDiamond (D), ChaosScout (D), FortuneCookie (C), Purge (D) — and rejected 3 non-board buff cards (Medic, Shield, TrebuchetAimer) because they apply to player/HUD rather than the board tiles (deferred to a dedicated UI/HUD study batch).

#### [39] Study 10 batch-20 cards in Lightbox
- **Status:** [x] completed
- **Goal:** Present 10 sequential 4-choice Lightbox slides covering all 7 remaining board cards plus 3 buffs.
- **How:** Render 48-frame studies under `visualize/{fog_of_war,chaos_fog,fortune_blast,chaos_diamond,chaos_scout,fortune_cookie,purge,medic,shield,trebuchet_aimer}` and capture all 10 Lightbox answers.
- **Files:** docs/tasks/current/card_use_vfx/visualize/*
- **Check:** All 7 board selections recorded; 3 non-board cards deferred per user feedback.
- **Depends on:** 38
- **Blocks:** 40

#### [40] Pack 7 atlases, prefabs and implement all 7 remaining board cards in Unity
- **Status:** [x] completed
- **Goal:** Implement FogOfWar (C), ChaosFog (B), FortuneBlast (B), ChaosDiamond (D), ChaosScout (D), FortuneCookie (C), and Purge (D) with Apollo 12-PPU atlases, Field-layer prefabs, preserved PlayDiceRoll + post-dice cancellation guard, dual-axis ChaosScout, and shared ShowCascade on ChaosDiamond and ChaosScout.
- **How:** Pack 111 sprites across 7 atlases, create 7 prefabs, update `GamePlay.asset`, `GamePlayPrefabs.cs`, `CardActionSyncRegistrationExtensions.cs`, and write 7 `*Timeline.cs`, `*View.cs`, and `Card*Action.cs` sets.
- **Files:** client/Assets/Art/Game/Vfx/*.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/*.prefab, client/Assets/GamePlay/Cards/Entities/Actions/{CrossBoard,Scout,Buff}/*, GamePlay.asset, GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs
- **Check:** GUID/sprite cross-check 100%, formatting clean, Menu-safe DI.
- **Depends on:** 39
- **Blocks:** 41

#### [41] Add 7 EditMode test suites, update CardBoardPlaybackTests and pass client gate
- **Status:** [x] completed
- **Goal:** Cover all 7 new timelines (ordering, dual-axis, two-stage cascade, null/empty cells, cancellation) and pass format, ContainerGenerator, EditMode and client build.
- **How:** Add 7 `*Tests.cs` files (+13 tests), update `CardBoardPlaybackTests.cs` for `CardChaosDiamondAction.Snapshot`'s `ICardVfxFactory`, and run `check-format.sh` + `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/Tests/Cards/{FogOfWar,ChaosFog,FortuneBlast,ChaosDiamond,ChaosScout,FortuneCookie,Purge}Tests.cs, CardBoardPlaybackTests.cs
- **Check:** 196/196 `GamePlay.Tests` PASS, ContainerGenerator.Verify PASS, client.slnx PASS with 0 new warnings.
- **Depends on:** 40
- **Blocks:** —

### Batch-Buffs Player-Effect Cards (11 card families, 13 CardType values with Max)

Sequential 4-choice Lightbox studies on the real 12-PPU HUD strip (`backdrop_512.png`), plus Round 2 studies for `Shield` and `Adrenaline`. User approved all 11 player-effect cards: Medic (C), Shield (R2 A), Adrenaline/_Max (R2 B), Overclock (C + turn-plus emblem), CoinToss (C + 5 visual Turn pips), Lockdown (A centered above hand), Focus (C), PowerSurge (C), Embargo (C centered above hand), TrebuchetAimer/_Max (A center-to-Buffs arc), and SoulLink (B crimson-violet chain between both Kings).

#### [42] Study all 11 player-effect cards on the real HUD strip in Lightbox
- **Status:** [x] completed
- **Goal:** Present 4 distinct HUD/player-side directions per card (Round 1: 11 cards, Round 2: Shield and Adrenaline) at 12 PPU in Apollo palette.
- **How:** Render 48-frame studies over the real 512x288 HUD backdrop under `visualize/{medic,shield,adrenaline,overclock,coin_toss,lockdown,focus,power_surge,embargo,trebuchet_aimer,soul_link}` and record all Lightbox selections and notes.
- **Files:** docs/tasks/current/card_use_vfx/visualize/*
- **Check:** All 11 selections and user notes captured cleanly (centered Lockdown/Embargo, turn-plus Overclock, Turn-pip CoinToss, R2 Shield & Adrenaline).
- **Depends on:** 41
- **Blocks:** 43

#### [43] Pack 11 HUD atlases, prefabs and implement all 11 player-effect VFX in Unity
- **Status:** [x] completed
- **Goal:** Implement all 11 approved player-effect cards on the UI overlay layer (`order = 5000`, same layer as Gravedigger) with shared `PlayerHudAnchor`, pooled child Lifetime cleanup, Menu-safe Snapshot dependencies, preserved `_floatingText.Show(...)`, and preserved `PlayCoinFlip` + post-flip cancellation guard on `CoinToss`.
- **How:** Pack 11 atlases (178 sprites total), create 11 UI-layer prefabs, update `GamePlay.asset` (41 entries), `GamePlayPrefabs.cs`, `CardActionSyncRegistrationExtensions.cs`, add `PlayerHudAnchor.cs`, and write 11 `*View.cs` + `Card*Action.cs` sets.
- **Files:** client/Assets/Art/Game/Vfx/*.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/*.prefab, client/Assets/GamePlay/Cards/Entities/Actions/{Common/PlayerHudAnchor,Buff/*,Resource/*,CrossBoard/TrebuchetAimer*}.cs, GamePlay.asset, GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs
- **Check:** GUID/sprite/catalogue cross-check 100%, formatting clean, Menu-safe DI.
- **Depends on:** 42
- **Blocks:** 44

#### [44] Add PlayerBuffVfxTests and pass client verification gate
- **Status:** [x] completed
- **Goal:** Cover `PlayerHudAnchor` match and Menu shared-board preview geometry and pass format, ContainerGenerator, EditMode and client build.
- **How:** Add `PlayerBuffVfxTests.cs` (+2 tests) and run `check-format.sh` + `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/Tests/Cards/PlayerBuffVfxTests.cs
- **Check:** 198/198 `GamePlay.Tests` PASS, ContainerGenerator.Verify PASS, client.slnx PASS (186 game / 13 framework FWR warnings, 0 new warnings).
- **Depends on:** 43
- **Blocks:** —

### Batch-Final Resource & Hand/Deck Cards (14 playable card families — 100% full-game coverage)

Sequential 4-choice Lightbox studies covering all remaining 6 Resource cards and 8 playable Hand/Deck cards (`Dud` is unplayable and injected by `SabotageDeck`). User selected all 14/14 in one pass: BloodPact (B), DoubleOrNothing (A), GamblersRuin (C), ManaFountain (B), ManaSurge (B), Siphon (D), CardThief (D), HandScramble (C), MirrorMatch (A), MysticDraw (A), Recycler (D), SabotageDeck (D without fire ring), Salvage (A), and Scavenger (A).

#### [45] Study all 14 remaining Resource and Hand/Deck cards in Lightbox
- **Status:** [x] completed
- **Goal:** Present 14 sequential 4-option Lightbox slides over real 12-PPU HUD strips (and full screen for Siphon and CardThief).
- **How:** Render 40-frame studies under `visualize/{blood_pact,double_or_nothing,gamblers_ruin,mana_fountain,mana_surge,siphon,card_thief,hand_scramble,mirror_match,mystic_draw,recycler,sabotage_deck,salvage,scavenger}` and capture all 14 Lightbox answers.
- **Files:** docs/tasks/current/card_use_vfx/visualize/*
- **Check:** All 14 selections and user note on SabotageDeck (no fire) recorded cleanly.
- **Depends on:** 44
- **Blocks:** 46

#### [46] Pack 14 UI-layer atlases, prefabs and implement all 14 VFX in Unity
- **Status:** [x] completed
- **Goal:** Complete 100% playable card VFX coverage on the UI overlay layer (`order = 5000`) with pooled Lifetime cleanup, Menu-safe DI, preserved `_floatingText.Show(...)`, post-random cancellation guards on `DoubleOrNothing`/`GamblersRuin`/`ManaFountain`/`MysticDraw`, snappy pre-copy mirror flash on `MirrorMatch`, `ChosenIndex` highlighting on `Salvage`, and smoke-only snap (no fire) on `SabotageDeck`.
- **How:** Pack 14 atlases (231 sprites total), create 14 UI-layer prefabs, update `GamePlay.asset` (55 entries), `GamePlayPrefabs.cs`, `CardActionSyncRegistrationExtensions.cs`, and write 14 `*View.cs` + `Card*Action.cs` sets.
- **Files:** client/Assets/Art/Game/Vfx/*.png, client/Assets/GamePlay/Assets/Prefabs/Vfx/*.prefab, client/Assets/GamePlay/Cards/Entities/Actions/{Resource/*,Hand/*}.cs, GamePlay.asset, GamePlayPrefabs.cs, CardActionSyncRegistrationExtensions.cs
- **Check:** 100% prefab/GUID/serialized-field cross-check across 1358 project meta files.
- **Depends on:** 45
- **Blocks:** 47

#### [47] Pass full client verification gate for all 14 final cards
- **Status:** [x] completed
- **Goal:** Pass formatting, ContainerGenerator.Verify, Unity EditMode tests, and client.slnx build with zero new warnings.
- **How:** Run `check-format.sh` and `UNITY_TEST_FILTER="GamePlay.Tests" tools/scripts/run-tests.sh --skip-backend`.
- **Files:** client/Assets/GamePlay/*
- **Check:** Format PASS, ContainerGenerator.Verify PASS, Unity EditMode 198/198 PASS, client.slnx PASS (186 game / 13 framework FWR warnings, 0 new warnings).
- **Depends on:** 46
- **Blocks:** —
