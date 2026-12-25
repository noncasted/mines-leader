---
task: campaign
status: completed
updated: 2026-12-25 16:07
---

# Campaign Implementation Result

## Summary
Implemented the complete 15-stage, 3-act single-player campaign **"Cursed Tavern: Prisoners in Cards"** across `shared/`, `backend/`, Unity art assets, and `client/`.

### Shared (`shared/`)
- `shared/Configs/CampaignAct.cs`, `CampaignStageConfig.cs`, `CampaignConfigOptions.cs`: full 15-rival roster across 3 acts (`TavernHall`, `UpperHall`, `CursedHall`), exact 6-card `CardType` decks, 3 highlight cards per rival, HP scaling (3 HP normal, 4 HP Act I/II bosses & Act III rivals, 5 HP Final Boss Innkeeper), 6 curated milestone reward pools (stages 2, 4, 7, 9, 12, 14), and 4 story cutscenes (Intro #1 + post-boss #2, #3, #4).
- `shared/Backend/SharedCampaign.cs`, `shared/Protocol/NetworkContextUnion.cs` (tags `1055..1061`), `shared/Protocol/ProtocolHash.cs` (`1062be771d082b26`), and updated protocol golden files.

### Backend (`backend/`)
- **Config:** `backend/Cluster.Game/Configs/CampaignConfigState.cs`, wired in `GameConfigs.cs`, `UserConnectionEntryPoint.cs`, and `backend/Orchestration/Services/Coordinator/config.campaign.json`.
- **Progression Grain:** `backend/Meta/Users/Campaign/` (`UserCampaign`, `UserCampaignState`, `CampaignRewardEntry`, `UserCampaignEvents`) registered on `UserHandle.Campaign` with `IUserProjectionSource` auto-loading and live projection push. Supports linear stage unlocking, idempotent completion, fixed non-rerollable 1-of-3 milestone card offers with unowned fallback, `IUserCards.AddCard` reward claiming, and cutscene watched flags.
- **Campaign Match Overrides:** `CampaignMatchOptions`, `MatchCreateOptions`, `MatchPayloads.Match.RequestWithBot`, `BotFactory.AssignDeck(botId, cards, name)`, `MatchFactory.CreateCampaignMatch`, `SessionEndpoints`, `MatchBotProfile.Resolve`, `PlayerFactory` rival name, `LastManStandingTurnBasedRound` boss HP override (3/4/5), and server-authoritative `IUserCampaign.CompleteStage` on human win in `GameFlow.Process` (`IsRanked = false`, no rating change).
- **Gateway:** `backend/Orchestration/MetaGateway/UserFlow/CampaignCommands.cs` (`StartStage`, `GetRewardOptions`, `ClaimReward`, `MarkCutsceneWatched`) wired in `MetaHost.cs`.

### Art & Client (`client/Assets/`)
- **Exported Assets:** `client/Assets/Art/Campaign/Resources/Campaign/` — 16 native `68x68` Apollo-palette portraits (`bruno..innkeeper` + `mentor`), 12 native `256x144` cutscene frames (3 storyboard beats x 4 cutscenes), 3 tiled Act tapestries (`act1_tile..act3_tile`), `lantern`, and `crown` sprites with Point-filter uncompressed Sprite `.meta` files.
- **Meta:** `client/Assets/Meta/Campaign/` (`CampaignConfigs`, `CampaignStageStatus`, `CampaignStageState`, `CampaignService`), `BackendEndpoints.cs`, `MetaScopeExtensions.cs`.
- **Menu UI:** `client/Assets/Menu/Campaign/` (`CampaignArtCatalog`, `CampaignCutsceneCatalog`, `CampaignUiFactory`, `CampaignRewardSource`, `MenuCampaignCutscenePlayer`, `MenuCampaignSidebar`, `MenuCampaignTowerView`, `MenuCampaignMap`) + `IMenuRewardSource` / `AchievementRewardSource` refactor of `MenuUnlockSelection` so campaign 1-of-3 rewards reuse the native `MenuPrefabs.MenuUnlocksOption` reveal/claim screen.
- **Entry & Loop:** `"Campaign"` mode card in `MenuPlay` (using Uncle Mentor's portrait), auto-reopening the Campaign Map on return from a campaign match, auto-playing unwatched story cutscenes (#1-#4), and auto-opening pending milestone card rewards.

## Verification
Full repository suite `tools/scripts/run-tests.sh` (`2026-12-25 16:06:31`, logs in `/tmp/mines-leader-tests/20261225-160007/report.md`):
- `format`: **PASS** (3s) — `Formatting OK: client/Assets/ shared/ backend/`
- `backend`: **PASS** (205s) — `total: 1677, failed: 0, succeeded: 1677, skipped: 0` (includes 8 new `UserCampaignTests` + 675 `Tests.Protocol.*`)
- `generator`: **PASS** (26s) — `ALL PASSED`
- `unity`: **PASS** (126s) — `total 1113, passed 1063, failed 0, skipped 50` (includes `Flow.Tests.CampaignServiceTests` 2/2 and `Internal.Content.Tests.ProtocolBytesTests` 1/1)
- `client`: **PASS** (22s) — `0 errors`, `0 FWR002` warnings in client game code

## Untouched Pre-Existing Changes
Pre-existing uncommitted changes on `main` (`client/Assets/GamePlay/Tutorial/...`, `client/Assets/Menu/Assets/Prefabs/Menu_Unlocks_Entry.prefab`, `tools/scripts/webgl_size/...`) were left untouched.
