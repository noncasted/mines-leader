---
task: coin_dice_visuals
status: completed
phase: completed
created: 2026-12-20
updated: 2026-12-20
total_steps: 6
completed_steps: [1, 2, 3, 4, 5, 6]
blocked_steps: []
---
## Task: Coin and dice visuals

### What I want
Update both throws using PixelLab MCP and Unity. Make ownership, impact and the exact confirmed result readable silently before disappearance. Preserve IGameRandom, both paths and landing point for downstream text. No rules, icons or consequence effects changes.

### Goal
Show a coin arcing through its edge to two distinct faces. Roll and briefly bounce the die, settling on pips 1–6 or a separate exact number without misleading pips. Never mirror numbers or reroll. Cancel motion and hold with caller and object lifetimes, clear the view and allow replay.

### Context
See ../../plan/coin_dice_visuals.md. GameRandom previously sampled by time alone. Use the existing scene service and updater like ZipZapLine.

## Implementation plan
#### [1] Confirm inputs
- **Status:** [x] completed
- **Goal:** Distinguish rolls from affected counts.
- **How:** Trace every call through payload, server and configuration. Correct only proven argument errors.
- **Check:** Source and range table including Mana Fountain and Fortune Cookie.
- **Files:** client/Assets/GamePlay/Cards/Entities/Actions/{Buff,Resource,Hand,Scout,CrossBoard}/Card*Action.cs
- **Depends on:** —
- **Blocks:** 3, 4

#### [2] Art
- **Status:** [x] completed
- **Goal:** Distinct spinning and final frames.
- **How:** Use PixelLab MCP, Apollo palette and Aseprite sources. Maintain sprite references.
- **Check:** Inspect frames and catalogue order.
- **Files:** client/Assets/Art/Game/Field/Game_Action_{Coin_Flip,Dice_Roll}.aseprite and metadata, Assets/Common/Internal/Runtime/Catalogues/Sprites/GameField.asset
- **Depends on:** —
- **Blocks:** 5

#### [3] Motion and outcomes
- **Status:** [x] completed
- **Goal:** Match the confirmed value on both paths and clean up on cancellation.
- **How:** Separate coin and dice choreography with shared movement and hold. Coordinate frame order with 2.
- **Check:** Explicit landing and lifetime cleanup, no new runtime objects.
- **Files:** client/Assets/GamePlay/Cards/Entities/Actions/Random/GameRandom.cs and adjacent helpers in the same Unity assembly as needed.
- **Depends on:** 1
- **Blocks:** 5

#### [4] Write tests
- **Status:** [x] completed
- **Goal:** Cover the existing public contract for each side.
- **How:** Add EditMode tests of final rendered sprite, returned position, cancellation and replay.
- **Check:** Review all 18 cases and cancellation scenarios before running Unity in step 5.
- **Files:** client/Assets/GamePlay/Tests/Cards/GameRandomTests.cs and meta (new, GamePlay.Tests.asmdef).
- **Depends on:** 1
- **Blocks:** 5

#### [5] Verify in Unity
- **Status:** [x] completed
- **Goal:** Record all results for both owners, validate cancellation and replay.
- **How:** Run focused tests and capture imported visuals. Check previews, sequential throws, interrupted flight and hold, landing text and restart.
- **Check:** Inspect captures and test results.
- **Files:** Task evidence.
- **Depends on:** 2, 3, 4
- **Blocks:** —

#### [6] Record the EditMode setup issue
- **Status:** [x] completed
- **Goal:** Prevent repeated EditModePcHelper failures.
- **How:** Document the compiler iterator requirement.
- **Files:** .agents/docs/{CLAUDE_MISTAKES,TESTING}.md
- **Check:** Compare against Unity failure and passing setup.
- **Depends on:** 4
- **Blocks:** —

### Key files
| File | Role |
|---|---|
| GameRandom.cs | Scene service and existing paths |
| GameField.asset | Animation frame references |

### Documentation
- .agents/docs/{GAMEPLAY,CARD_EFFECTS,TESTING}.md for payloads and tests.
- tools/framework/.claude/docs/{ARCHITECTURE_PATTERNS,GAMEPLAY_ARCHITECTURE,COMMON_LIFETIMES,API_DESIGN_FULL,CONTENT}.md for layout, cancellation and sprites.
