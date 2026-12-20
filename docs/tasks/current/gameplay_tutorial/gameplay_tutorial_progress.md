---
task: gameplay_tutorial
updated: 2026-12-20
---

## Snapshot

| Step | Status | Evidence | Blocker |
|---|---|---|---|
| 1 | [x] completed | Six scenario cases passed with shared projects under /tmp/lessonartifacts, including both Bloodhound sizes. | — |
| 2 | [x] completed | Generated client containers compiled. 12 local tests passed. Tutorial camera fits the authored width on entry. PvP keeps network requests and camera. | — |
| 3 | [x] completed | Traced dedicated tutorial selection and disposal via GamePlayLoader. Menu/Flow diff check passed. Repeat-to-PvP test added. | — |
| 4 | [x] completed | Checked serialized scene and prefab references. Play screenshot confirms neutral framed panel, readable guidance and marker on the expected clue. | — |
| 5 | [x] completed | All 13 tutorial EditMode cases passed. Play mode covered simulated mouse and touch, early exit, fresh replay, both cards, final move and a normal local network match. Overall EditMode results: 871 passed, 47 skipped, 10 failed outside tutorial. | — |
| 6 | [x] completed | Ten steps with separate board, mana, turns and clue interactions. Isolated runner passed seven scenario cases, including inspection gating. | — |
| 7 | [x] completed | Implemented selected D with framed targets and animated arrows. Play mode confirmed separate taps, frame placement and correct text for the board and both resource rows. | — |
| 8 | [x] completed | Unity Play completed all 10 steps and returned to the menu. A separate cancellation preserved Bloodhound, 5 mana and 3 turns. All 16 focused EditMode tests, formatting, generator and client build passed. | — |

## Notes
### [2026-12-20 08:48] First wave
Separate ownership and loader contracts established. Claude context meter cannot locate Codex transcripts.
Codex last_token_usage metrics supply the context check. The normal input reads pointer after buttons and lacks explicit touch flags. Verify first-touch selection and use English like the menu.
### [2026-12-20 08:51] Menu verified
Guidance started on agreed interfaces before implementation finishes. English UI matches Search and Cancel.
### [2026-12-20 08:55] Verification
Scenario and guidance implemented. Reproduced six isolated cases using dotnet run --project /tmp/lessonchecks/Run.csproj --artifacts-path /tmp/lessonartifacts --no-build. Default artifact path held stale Unity assemblies. Started client test snapshot and dedicated editor checks.
### [2026-12-20 08:57] Client gate
Formatting and container generator passed. Explicit MCP CI boot connected isolated editor. Gesture tests added to step 2 scope.
### [2026-12-20 08:58] Local runtime verified
Isolated Roslyn build and 12 checks passed including touch and mouse input. Second snapshot includes gesture tests.
### [2026-12-20 09:00] Visual review
Reopened guidance after a screenshot showed artwork covering the tutorial text. First client build passed. 10 unrelated failures in first snapshot. Mouse replay and complete lesson observed in Play mode.
### [2026-12-20 09:01] Play check
Touch simulation completed with an alternate safe cell. Menu then loaded a normal network match with zero tutorial panels. Reopened step 2 for narrow landscape framing.
### [2026-12-20 09:02] Framing
Neutral panel and clue marker verified at 16:9. TutorialOverlay now fits the authored width on entry and hides only the empty drop background.
### [2026-12-20 09:04] Integration evidence
Mouse and touch were simulated in a disposable editor with the local cluster. Both complete paths and an early exit passed. The normal network match had zero panels. Final narrow framing was replayed in Play mode. Evidence in /home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/tutorial-playcheck.log and Tutorial4Zip.png. The second EditMode snapshot differs only in the two subsequent layout changes to TutorialOverlay.cs and TutorialPanel.prefab.
### [2026-12-20 09:06] Test results
All 13 tutorial cases passed in /tmp/gameplay-tutorial-final/unity-results.xml. Eight GameRandomTests failed inside Unity SetEnumeratorPC during setup. PatternShapesTests and AsepriteAnimationBakerTests saw duplicate CatalogContent binding. Other sessions own those areas. Play copy removed. Manual client build includes both final layout changes.
### [2026-12-20 09:07] Completion
5 steps completed, 5 agents, 0 handoffs, 0 blocked steps. Client build succeeded with 330 warnings and 0 errors. No commits. The full EditMode suite remains red outside the tutorial.
### [2026-12-20 09:35] Interactive tutorial follow-up
Lightbox selection D. Agents 6 and 7 share a settled API. Step 8 prepares an isolated recording harness and waits for both changes before running. Original verification above covers the first version.
### [2026-12-20 09:37] Intro steps
Seven cases passed using /tmp/lessonchecks/Run.csproj with /tmp/lessonartifacts. Turns wording matches HUD.
### [2026-12-20 09:40] First Play frames
Verified against D. Tapping the board, mana and turns did not open cells or consume resources. First intentional opening revealed 44 cells and cost one turn. Tapping the 1 kept the same counts.
### [2026-12-20 09:43] Completed interactive follow-up
8 steps overall, 5 agents reused across steps, 0 handoffs, no blocked steps. First recording missed the second card while it spawned. The next run reached the summary and returned to the menu. Separate cancellation returned the arrow to the hand. The updated video was displayed in Lightbox. No commits.
