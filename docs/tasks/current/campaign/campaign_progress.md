---
task: campaign
status: completed
updated: 2026-12-25 16:07
---

# Campaign Implementation Progress

- [x] Shared configs & protocol (`CampaignAct`, `CampaignStageConfig`, `CampaignConfigOptions`, `SharedCampaign`, `NetworkContextUnion` tags `1055..1061`, `ProtocolHash = 1062be771d082b26`, golden files)
- [x] Backend cluster config (`CampaignConfigState`, `GameConfigs`, `config.campaign.json`)
- [x] Backend Orleans grain (`UserCampaign`, `UserCampaignState`, `CampaignRewardEntry`, `UserCampaignEvents`, `UserHandle.Campaign`)
- [x] Backend campaign bot match flow (`CampaignMatchOptions`, `MatchCreateOptions`, `MatchPayloads`, `BotFactory.AssignDeck` overload, `MatchFactory.CreateCampaignMatch`, `SessionEndpoints`, `MatchBotProfile`, `PlayerFactory`, `LastManStandingTurnBasedRound` boss HP, `GameFlow` stage completion)
- [x] Backend MetaGateway commands (`CampaignCommands`, `UserConnectionEntryPoint`, `MetaHost`)
- [x] Backend integration tests (`UserCampaignTests` + updated `OrleansTestClusterFixture` & `UserConnectionEntryPointTests`)
- [x] Unity art export (`client/Assets/Art/Campaign/Resources/Campaign/`: 16 `68x68` portraits, 12 `256x144` cutscene frames, 3 act tiles, lantern & crown badges with Point-filter Sprite `.meta` files)
- [x] Client Meta layer (`CampaignConfigs`, `CampaignStageStatus`, `CampaignStageState`, `CampaignService`, `BackendEndpoints`, `MetaScopeExtensions`)
- [x] Client Menu UI (`MenuCampaignMap`, `MenuCampaignTowerView`, `MenuCampaignSidebar`, `MenuCampaignCutscenePlayer`, `CampaignRewardSource`, `IMenuRewardSource` reuse in `MenuUnlockSelection`, `MenuPlay` Campaign entry & auto-return, `MenuLoop`, `MenuScopeExtensions`)
- [x] Client EditMode tests (`CampaignServiceTests`: progression/rewards/cutscenes + full art catalog resource verification)
- [x] Full verification (`tools/scripts/run-tests.sh` PASSED: format, 1677 backend tests, ContainerGenerator, 1063 Unity EditMode tests, client.slnx build)
