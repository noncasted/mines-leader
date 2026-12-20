---
task: gameplay_tutorial
status: completed
phase: completed
created: 2026-12-20
updated: 2026-12-20
total_steps: 8
completed_steps: [1,2,3,4,5,6,7,8]
blocked_steps: []
---

## Task: Gameplay tutorial

### What I want
A repeatable menu lesson on a real playable board. Start with an empty hand. Highlight a safe opening, explain the boundary number, have the player deduce and flag a mine with normal controls and open a safe neighbour. Explain mistakes and allow retries. Grant Bloodhound once after success, then ZipZap once after the first effect leaves unflagged mines in range. Show selection, application and changes. Advance from confirmed state independently of animation time. Finish with an unaided action, summary and return to menu.

### Goal
Verify sequence, mistakes, cancelled cards and repeat inputs in client tests. Check mouse, touch, early exit, replay and a normal match free of tutorial cards, restrictions or hints.

### Context
Source docs/tasks/plan/gameplay_tutorial.md. No matchmaking, rating, collection or normal deal changes. Keep CardUse handler, Drop, GameRandom and parallel resources untouched. Use existing icon references, PixelLab MCP for any new art. No dependency on new art or VFX.

### Follow-up request
Walk the player through the board and resources in separate interactive steps. Point to and outline required actions. Compare new panel designs via Lightbox. The user selected D.

## Implementation plan

#### [1] Local lesson and tests
- **Status:** [x] completed
- **Goal:** Local lesson and tests
- **How:** Build a deterministic field, step states and validated open, flag, safe move, Bloodhound and ZipZap effects followed by an unassisted move. Emit confirmed changes and single grants. Compare Scout/Bloodhound.cs and ZipZap.cs in backend/Game/GamePlay/Cards.
- **Check:** Test errors, cancellation, duplicate actions, order, grants, valid targets, replay and finish.
- **Files:** GamePlay/Tutorial/{Definitions/TutorialOptions,States,Services/TutorialScenario} and GamePlay/Tests/Tutorial (new in GamePlay and GamePlay.Tests)
- **Depends on:** —
- **Blocks:** 4

#### [2] Live local gameplay
- **Status:** [x] completed
- **Goal:** Live local gameplay
- **How:** Wire a dedicated root, real player, input, hand, local commands and snapshot effects without a game connection. Provide exit and cleanup.
- **Check:** Check DI, mana, turns, no remote commands and fresh scope.
- **Files:** GamePlay/Tutorial/Services/TutorialScopeExtensions.cs and Tutorial/Services/Session (new in GamePlay), GamePlay/Loop/GamePlayScopeExtensions.cs, Boards/Root/BoardActions.cs, GamePlay/Tests/Tutorial/TutorialInputTests.cs (new)
- **Depends on:** —
- **Blocks:** 4

#### [3] Menu route
- **Status:** [x] completed
- **Goal:** Menu route
- **How:** Add repeatable training entry outside matchmaking and return on exit.
- **Check:** Trace both tutorial and PvP load and unload.
- **Files:** Menu/Play/MenuPlay.cs, Menu/Common/{MenuLoop,GameLoadData}.cs, Common/Flow/Loop/{GameLoop,Loaders/GamePlayLoader}.cs and menu UI
- **Depends on:** —
- **Blocks:** 5

#### [4] Guidance
- **Status:** [x] completed
- **Goal:** Guidance
- **How:** Show lesson, retry, target, card use, summary and leave control using step lifetimes and existing art.
- **Check:** Check feedback, cleanup and no final target.
- **Files:** GamePlay/Tutorial/Services/Guidance and GamePlay/Assets/Prefabs/Tutorial (new in GamePlay)
- **Depends on:** 1, 2 (contracts)
- **Blocks:** 5

#### [5] Integration check
- **Status:** [x] completed
- **Goal:** Integration check
- **How:** Run client checks and exercise mouse, touch, exit, repeat, normal match where available.
- **Check:** Record tests and interaction evidence, identify gaps.
- **Files:** GamePlay/Tests, tools/scripts/run-tests.sh
- **Depends on:** 2, 3, 4
- **Blocks:** —

#### [6] Interactive introductions
- **Status:** [x] completed
- **Goal:** Interactive introductions
- **How:** Extend lesson to ten steps. Require a tap on the board, mana, turns and a boundary number. Explain hand and card costs in context. Keep independent finish.
- **Check:** Reject incorrect targets, spend no resources on introductions, preserve card order.
- **Files:** GamePlay/Tutorial/{Definitions,States,Services/TutorialScenario}, GamePlay/Tests/Tutorial/TutorialScenarioTests.cs
- **Depends on:** 1, 2
- **Blocks:** 8

#### [7] Selected lesson panel and pointers
- **Status:** [x] completed
- **Goal:** Selected lesson panel and pointers
- **How:** Build Lightbox choice D with gold title and green prompt. Outline and point to each live target, following card drag and cancellation.
- **Check:** Compare Play render against D and check input through outlines.
- **Files:** GamePlay/Tutorial/Services/Guidance, GamePlay/Assets/Prefabs/Tutorial
- **Depends on:** 6 (contract)
- **Blocks:** 8

#### [8] Interactive Play verification
- **Status:** [x] completed
- **Goal:** Interactive Play verification
- **How:** Check all ten steps, exit, gesture tests and video evidence in a disposable copy.
- **Check:** Capture all steps through the ordinary input handlers and build client.
- **Files:** GamePlay/Tests/Tutorial and isolated Play copy
- **Depends on:** 6, 7
- **Blocks:** —

### Key files

| File under client/Assets | Role |
|---|---|
| Menu/Decks/Preview/Sync/MenuPreviewGameContext.cs | Local context analogue |
| GamePlay/Loop/GamePlayScopeExtensions.cs | Scope analogue |
| GamePlay/Boards/Actions/CellOpenAction.cs and CellFlagAction.cs | Normal gestures |
| GamePlay/Services/Sync/CardAddSnapshotHandler.cs and CardActionSnapshotHandler.cs | Hand and effects |

### Docs to read
- .agents/docs/{GAMEPLAY,CARD_EFFECTS,TESTING}.md for rules, values and checks
- tools/framework/.claude/docs/{ARCHITECTURE_PATTERNS,GAMEPLAY_ARCHITECTURE,STATE_MACHINES,COMMON_CONTAINER,COMMON_LIFETIMES,COMMON_REACTIVE_BASICS,HIERARCHY_BINDINGS}.md for wiring and UI

### Risks
Concurrent drag, predicted flags, delayed effects and scene disposal can leak state or double grant.
