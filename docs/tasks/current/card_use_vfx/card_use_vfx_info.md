---
task: card_use_vfx
status: completed
phase: result
created: 2026-12-20
updated: 2026-12-20
total_steps: 17
completed_steps: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17]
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
