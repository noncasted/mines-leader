---
task: campaign
updated: 2026-12-25 16:07
---

# Decisions taken without the user

## Session 2026-12-25 15:43
Start: c852b92a (branch main), pre-existing uncommitted Tutorial & Menu_Unlocks_Entry.prefab edits untouched, Unity (mines-leader): none, cluster: no

### Needs attention
<!-- decisions the user is most likely to want to change, and postponed actions; keep at the top -->
- **In-game campaign text language:** Stage names, act titles, and UI labels in `CampaignConfigOptions` and campaign UI are in English to match the rest of the game (`MenuPlay`, `MenuUnlocks`, `InGameAchievementOptions`). If Russian localization is desired later, update `CampaignConfigOptions.CreateDefault()` / `config.campaign.json` and UI label constants.
- **Campaign entry point in Menu:** Added as a selectable mode card `"Campaign"` on the Play screen (alongside PvP modes and `"Tutorial"`) that opens the full-screen 3-act vertical scroll Campaign Map overlay via `IUIStateMachine`, avoiding destructive edits to the existing 5-tab `MenuNavigationBindings` scene hierarchy.
- **Cutscene & portrait asset loading:** Placed crisp native PNGs under `client/Assets/Art/Campaign/Resources/Campaign/` (with `.meta` TextureImporter set to Sprite / Point filter / No compression / PPU 16) so they load cleanly at runtime and in WebGL/EditMode without hand-editing binary SpriteCatalog `.asset` files; can be migrated into a `SpriteCatalog` bundle in the Unity Editor anytime.

### Decisions
| # | Time | Question | Decision | Alternatives | Why | How to roll back |
|---|------|----------|----------|--------------|-----|------------------|
| 1 | 15:48 | In-game campaign names language (English vs Russian) | English for rival names, acts, archetypes, UI labels in `CampaignConfigOptions` and client UI | Russian strings | Every existing in-game screen (`MenuPlay`, `MenuUnlocks`, `InGameAchievementOptions`) uses English | Edit strings in `CampaignConfigOptions.CreateDefault()` and `config.campaign.json` |
| 2 | 15:48 | Protocol union tags for campaign types | Assign tags `1055..1061` in `shared/Protocol/NetworkContextUnion.cs` and update `ProtocolHash` + golden files | Put partial `NetworkContextUnion` inside `SharedCampaign.cs` | Existing tags end at `1054`; declaring in `NetworkContextUnion.cs` also avoids `FWR003` multi-type warnings | Remove tags `1055..1061` and rerun `UPDATE_PROTOCOL_GOLDEN=1` |
| 3 | 15:48 | Campaign bot match HP / profile / deck overrides | Add `CampaignMatchOptions` to `MatchCreateOptions` and `CampaignMatchPayload` to `MatchPayloads.Match.RequestWithBot`; apply bot HP in `LastManStandingTurnBasedRound`, profile in `MatchBotProfile.Resolve`, name in `PlayerFactory`, exact 6-card deck via `IBotFactory.AssignDeck` overload | Reuse `AgentMatchFixture` | Keeps production campaign cleanly separated from debug/agent fixtures and preserves `SnapshotDiffGuard` | Remove `CampaignMatchOptions` fields and revert `PlayerBaseBuffs.Grant` call |
| 4 | 15:48 | Where to record campaign stage completion | Inside `GameFlow.Process` right after `match.OnComplete` succeeds, if winner is human in a campaign match, call `IUserCampaign.CompleteStage(stageId)` in a transaction | Side-effect queue or client-reported win | Server-authoritative, immediate projection push before client leaves match results screen | Move call to a side effect or `IMatch.OnComplete` |
| 5 | 15:48 | Milestone reward pool fallback | Draw up to 3 unowned cards from the stage's curated 6-card `RewardPool`; top up from remaining unowned cards via `AchievementRewardPicker.PickCards` if fewer than 3 remain in the curated pool | Strict curated pool only (could offer 0-2 cards if player already unlocked them via achievements) | Guarantees full 1-of-3 choice whenever >=3 unowned cards exist | Remove top-up block in `UserCampaign.GetRewardOptions` |
| 6 | 15:48 | Campaign UI integration into `Menu` | Add `"Campaign"` entry on `MenuPlay` that opens a dedicated `IUIState` overlay (vertical 3-act scroll map + pinned right Battle Info Sidebar + live 15-stage rail + 1-of-3 card reward picker reusing `MenuPrefabs.MenuUnlocksOption` + 2.5D layered cutscene player) | Add a 6th tab in `Menu.unity` scene and regenerate `MenuCanvasBindings` | Keeps `Menu.unity` untouched/safe (no Unity Editor required to rebind `HierarchyBindings`), reuses existing native prefabs (`MenuPrefabs.GameModeEntry`, `MenuPrefabs.MenuUnlocksOption`) and `IUIStateMachine` | Remove `"Campaign"` mode card from `MenuPlay` and delete `Menu/Campaign/` |

### Incidents
| Time | What crashed / hung | Signs | What was done | Result |
|------|---------------------|-------|---------------|--------|

### Postponed for the user
<!-- actions that are forbidden in auto mode, with the exact command to run -->
- **Visual live PlayMode check in Unity Editor + Aspire cluster:** Start cluster and Unity Editor, open Play -> Campaign, inspect the 3-act vertical scroll map, Scene 1..4 cutscenes, boss HP (4/5), and 1-of-3 milestone card pick in live play.
- **Git commit / split-commit and push** (not committed automatically because pre-existing uncommitted Tutorial & `Menu_Unlocks_Entry.prefab` edits were already present on `main`): review with `git status` and commit campaign files selectively or use `/split-commit`, then `git push`.
- **WebGL client & backend deploy:** Run `/deploy-client` and backend deploy when ready after PlayMode review.
- **Research media cleanup:** Done — cleaned up intermediate files and moved finished campaign research to `docs/media/research/complete/campaign_intro_scene1/`.
