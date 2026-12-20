## Gameplay tutorial — Result

### Status: Done

### What was done
Six scenario cases passed with shared projects under /tmp/lessonartifacts, including both Bloodhound sizes.
Generated client containers compiled. 12 local tests passed. Tutorial camera fits the authored width on entry. PvP keeps network requests and camera.
Traced dedicated tutorial selection and disposal via GamePlayLoader. Menu/Flow diff check passed. Repeat-to-PvP test added.
Checked serialized scene and prefab references. Play screenshot confirms neutral framed panel, readable guidance and marker on the expected clue.
All 13 tutorial EditMode cases passed. Play mode covered simulated mouse and touch, early exit, fresh replay, both cards, final move and a normal local network match. Overall EditMode results: 871 passed, 47 skipped, 10 failed outside tutorial.
Ten steps with separate board, mana, turns and clue interactions. Isolated runner passed seven scenario cases, including inspection gating.
Implemented selected D with framed targets and animated arrows. Play mode confirmed separate taps, frame placement and correct text for the board and both resource rows.
Unity Play completed all 10 steps and returned to the menu. A separate cancellation preserved Bloodhound, 5 mana and 3 turns. All 16 focused EditMode tests, formatting, generator and client build passed.

### Changed files

| File | What changed | Step | Evidence |
|---|---|---|---|
| GamePlay/Tutorial/{Definitions/TutorialOptions,States,Services/TutorialScenario} and GamePlay/Tests/Tutorial (new in GamePlay and GamePlay.Tests) | Local lesson and tests | 1 | Six scenario cases passed with shared projects under /tmp/lessonartifacts, including both Bloodhound sizes. |
| GamePlay/Tutorial/Services/{TutorialScopeExtensions,Session/}, Services/{GameActionRequests,GamePlayServicesExtensions}, Boards/{BoardsServicesExtensions,Root/BoardActions}, Cards/Entities/States/Local/Drag/CardLocalDrag, Loop/GamePlayScopeExtensions, Tests/Tutorial/TutorialInputTests and metadata | Live local gameplay | 2 | Generated client containers compiled. 12 local tests passed. Tutorial camera fits the authored width on entry. PvP keeps network requests and camera. |
| Menu/{Play/MenuPlay,Play/MenuPlaySearchView,Common/MenuLoop,Common/GameLoadData,Assets/Scenes/Menu.unity,Assets/Prefabs/Menu_Tutorial_Button.prefab + meta}, Common/Flow/{Loop/GameLoop,Loop/Loaders/GamePlayLoader,Tests/Editor/GameLoopTelemetryTests} | Menu route | 3 | Traced dedicated tutorial selection and disposal via GamePlayLoader. Menu/Flow diff check passed. Repeat-to-PvP test added. |
| GamePlay/Tutorial/Services/Guidance/{TutorialGuidance,TutorialPanel,TutorialPanelHost}.cs, Assets/Prefabs/Tutorial/TutorialPanel.prefab, Assets/Scenes/Game_Overlay.unity and metadata, .agents/docs/{GAMEPLAY,CLAUDE_MISTAKES}.md | Guidance | 4 | Checked serialized scene and prefab references. Play screenshot confirms neutral framed panel, readable guidance and marker on the expected clue. |
| No runtime edits. Play evidence at /home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/tutorial-playcheck.log | Integration check | 5 | All 13 tutorial EditMode cases passed. Play mode covered simulated mouse and touch, early exit, fresh replay, both cards, final move and a normal local network match. Overall EditMode results: 871 passed, 47 skipped, 10 failed outside tutorial. |
| GamePlay/Tutorial/{Definitions/TutorialFocus,Definitions/TutorialOptions,States,Services/TutorialScenario}, Tests/Tutorial/TutorialScenarioTests and .agents/docs/GAMEPLAY.md | Interactive introductions | 6 | Ten steps with separate board, mana, turns and clue interactions. Isolated runner passed seven scenario cases, including inspection gating. |
| GamePlay/Tutorial/Services/Guidance/{TutorialGuidance,TutorialPointer,TutorialPanel}, GamePlay/Assets/Prefabs/Tutorial/TutorialPanel.prefab, visualize/guidance | Selected lesson panel and pointers | 7 | Implemented selected D with framed targets and animated arrows. Play mode confirmed separate taps, frame placement and correct text for the board and both resource rows. |
| Verification logs, video and comparison linked below | Interactive Play verification | 8 | Unity Play completed all 10 steps and returned to the menu. A separate cancellation preserved Bloodhound, 5 mana and 3 turns. All 16 focused EditMode tests, formatting, generator and client build passed. |

### Deviations from the plan
Direct CardFactory creation and spawn audio avoid network snapshot dependencies introduced by concurrent CardAdd changes. No new art needed. The input implementation maps a 450 ms hold to flag in this lesson. Play mode used simulated input in an isolated copy with a local cluster. No physical device was used. The camera fits at lesson entry and does not track resizing mid-lesson. The second test wrapper exited with signal 15 while Unity continued and produced XML. The remaining client build was launched separately.

### Open questions
No pending design decisions. The original full suite had ten failures outside the tutorial. The follow-up ran the focused client tests.


### Verification of the ten-step tour

- [Video](/home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/Gameplay-Tutorial-Tour.mp4) and [before and after](/home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/Tutorial-before-after.png). Captured in Unity with simulated mouse input, menu stills and project audio mixed in post.
- [Play log](/home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/tutorial-steps.log) and [cancel check](/home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/cancel-steps.log).
- [Client report](/home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/report.md) and [16 focused tests](/home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/tour-results.xml). The touch tests use simulated gestures. No physical device testing.
- Original [full EditMode run](/home/nndd/.codex/visualizations/2026/12/20/01a2918e-9535-7462-afc7-07c316953ada/unity-results.xml) with failures in GameRandomTests, PatternShapesTests and AsepriteAnimationBakerTests.
