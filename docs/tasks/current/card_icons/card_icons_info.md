---
task: card_icons
status: completed
phase: completed
created: 2026-12-20
updated: 2026-12-20
total_steps: 10
completed_steps: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
blocked_steps: []
---
## Task: Redraw the full set of card icons

### What I want
Use PixelLab MCP for every active card, including the coin and die on the cards. Make the action clear by silhouette in the hand. Keep related versions recognizable and distinguish Max by shape or detail. Supply labeled before and after sheets and account for every type and surplus source.

### Goal
Preserve sprite keys, GUIDs, bindings, transparency, pixel grid and import settings. Verify the reimported catalogue, deck selection, hand and opponent reveal for old, missing, clipped or blurred art.

### Context
First priority. Leave roll animations, effects and tutorial work independent. Source plan in docs/tasks/plan/card_icons.md. Use the existing Chain Reaction research as visual reference.

## Implementation plan

#### [1] Inventory
- **Status:** [x] completed
- **Goal:** Inventory
- **How:** Trace enum to registry, imported assets and exporter. Classify extras by usage.
- **Check:** Labeled baseline and verified aliases, counts and dimensions.
- **Files:** before.png, inventory.csv, extras.md
- **Depends on:** —
- **Blocks:** 3

#### [2] PixelLab pilot
- **Status:** [x] completed
- **Goal:** PixelLab pilot
- **How:** Generate attack, scouting, resource and related Max examples. Compare at hand size on game backgrounds.
- **Check:** Inspect pilot and record palette, outline, lighting, scale and Max rule.
- **Files:** pilot.png, style.md
- **Depends on:** —
- **Blocks:** 3

#### [3] Full set
- **Status:** [x] completed
- **Goal:** Full set
- **How:** Generate remaining art by effect and replace active sources in place.
- **Check:** Every active image changed, metadata and bindings stable.
- **Files:** client/Assets/Art/Cards/Icons/*.aseprite
- **Depends on:** 1, 2
- **Blocks:** 4

#### [4] Source comparison
- **Status:** [x] completed
- **Goal:** Source comparison
- **How:** Compare final sources and baseline with all bindings.
- **Check:** Labeled comparison, coverage of every type including Max and unchanged import settings.
- **Files:** comparison.png, coverage.md
- **Depends on:** 3
- **Blocks:** —

#### [5] Unity baseline and final UI verification
- **Status:** [x] completed
- **Goal:** Verify actual sprites in Unity.
- **How:** Capture baseline now. After step 3 reimport and check catalogue, deck, hand and opponent reveal.
- **Check:** No missing, stale, clipped or blurred art.
- **Files:** unity.md, UI captures
- **Depends on:** 3 for final pass only
- **Blocks:** —

#### [6] Record icon pitfalls
- **Status:** [x] completed
- **Goal:** Prevent stale export paths and oversized art.
- **How:** Document registry resolution and Unity size checks.
- **Check:** Compare to registry and measured bounds.
- **Files:** .agents/docs/CLAUDE_MISTAKES.md and GAMEPLAY.md
- **Depends on:** 1, 3
- **Blocks:** —

#### [7] Interactive review
- **Status:** [x] completed
- **Goal:** Review four options per card in Lightbox and apply confirmed choices only.
- **How:** Preserve original art when requested. Use 32×21 presentation.
- **Check:** Compare selected pixels and preserved identities.
- **Files:** visualize/, client/Assets/Art/Cards/Icons/
- **Depends on:** 1–6
- **Blocks:** —

#### [8] Reimport user selections
- **Status:** [x] completed
- **Goal:** Verify final selected art.
- **How:** Repeat isolated prefab checks.
- **Check:** 72 identities and 204 prefab bindings.
- **Files:** visualize/unity/
- **Depends on:** 7 for final run
- **Blocks:** —

#### [9] Final review sheet
- **Status:** [x] completed
- **Goal:** Verify chosen icons against Aseprite sources.
- **How:** Resolve decisions and compare rendered pixels.
- **Check:** 68 decisions with preserved import identities.
- **Files:** visualize/comparison.png, visualize/final.csv, visualize/coverage.md
- **Depends on:** 7 for final run
- **Blocks:** —

#### [10] Verify client integration before commit
- **Status:** [x] completed
- **Goal:** Load actual game content in Play Mode.
- **How:** Run the client in a copy with the real generated catalogue.
- **Check:** Match 68 registry sprites to the selected assets.
- **Files:** visualize/unity/play.md
- **Depends on:** 7, 8, 9
- **Blocks:** commit

### Key files
| File | Role |
|---|---|
| shared/Domain/CardType.cs | All types |
| client/Assets/Meta/Registries/Cards/CardsRegistry.cs | Aliases including Devil, CoinFlip, ManaFontain |
| client/Assets/Common/Internal/Editor/Tools/CardIconsExporter.cs | Export contract |

### Docs to read
- .agents/docs/GAMEPLAY.md and .agents/docs/CARD_EFFECTS.md for mechanics
- tools/framework/.claude/docs/CONTENT.md for references

### Risks
Mixed canvas sizes, cost badge overlap and unregistered variants.
