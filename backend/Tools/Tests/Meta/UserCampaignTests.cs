using Cluster.Configs;
using FluentAssertions;
using Game.GamePlay;
using Game.Session;
using Infrastructure;
using Meta.Users;
using NSubstitute;
using Shared;
using Tests.Fixtures;
using Xunit;

namespace Tests.Meta;

[Collection(nameof(OrleansIntegrationCollection))]
public class UserCampaignTests(OrleansTestClusterFixture fixture)
    : IntegrationTestBase<OrleansTestClusterFixture>(fixture)
{
    private IOrleans OrleansService => GetSiloService<IOrleans>();

    [Fact]
    public void DefaultConfig_Has15ContiguousStagesWithValidDecksAndMilestones()
    {
        var config = CampaignConfigOptions.CreateDefault();
        var cardConfigs = GetSiloService<ICardConfigs>().Value.All;

        config.Stages.Should().HaveCount(15);
        config.Stages.Select(s => s.Id).Should().Equal(Enumerable.Range(1, 15));

        foreach (var stage in config.Stages)
        {
            stage.OpponentName.Should().NotBeNullOrWhiteSpace();
            stage.PortraitKey.Should().NotBeNullOrWhiteSpace();
            stage.Archetype.Should().NotBeNullOrWhiteSpace();
            stage.OpponentHealth.Should().BeInRange(3, 5);
            stage.Deck.Should().HaveCount(6);
            stage.HighlightCards.Should().HaveCount(3);

            foreach (var card in stage.Deck)
                cardConfigs.Should().ContainKey(card);

            foreach (var card in stage.RewardPool)
                cardConfigs.Should().ContainKey(card);
        }

        config.Stages.Where(s => s.HasCardReward).Select(s => s.Id).Should().Equal(2, 4, 7, 9, 12, 14);
        config.Stages.Where(s => s.IsBoss).Select(s => s.Id).Should().Equal(5, 10, 15);
        config.Stages.Where(s => s.CutsceneAfterId > 0).Select(s => (s.Id, s.CutsceneAfterId))
              .Should().Equal((5, 2), (10, 3), (15, 4));
    }

    [Fact]
    public void ConfigJson_LoadsAll15Stages()
    {
        var loaded = ConfigLoader.Load<CampaignConfigOptions>("config.campaign");
        loaded.Stages.Should().HaveCount(15);
        loaded.GetStage(1)!.OpponentName.Should().Be("Bruno the Simple");
        loaded.GetStage(15)!.OpponentName.Should().Be("The Innkeeper");
        loaded.GetStage(15)!.OpponentHealth.Should().Be(5);
    }

    [Fact]
    public async Task NewUser_OnlyStage1IsUnlocked()
    {
        var userId = Guid.NewGuid();
        var user = OrleansService.CreateUserHandle(userId);

        var stage1 = await OrleansService.Transactions.Run(() => user.Campaign.IsStageUnlocked(1));
        var stage2 = await OrleansService.Transactions.Run(() => user.Campaign.IsStageUnlocked(2));
        var stage15 = await OrleansService.Transactions.Run(() => user.Campaign.IsStageUnlocked(15));
        var invalid = await OrleansService.Transactions.Run(() => user.Campaign.IsStageUnlocked(99));

        stage1.Should().BeTrue();
        stage2.Should().BeFalse();
        stage15.Should().BeFalse();
        invalid.Should().BeFalse();
    }

    [Fact]
    public async Task CompleteStage_UnlocksNextStageAndIsIdempotent()
    {
        var userId = Guid.NewGuid();
        var user = OrleansService.CreateUserHandle(userId);

        await OrleansService.Transactions.Run(() => user.Campaign.CompleteStage(1));
        await OrleansService.Transactions.Run(() => user.Campaign.CompleteStage(1));

        var stage2Unlocked = await OrleansService.Transactions.Run(() => user.Campaign.IsStageUnlocked(2));
        var stage3Unlocked = await OrleansService.Transactions.Run(() => user.Campaign.IsStageUnlocked(3));
        var state = await OrleansService.Transactions.Run(() => user.Campaign.GetState());

        stage2Unlocked.Should().BeTrue();
        stage3Unlocked.Should().BeFalse();
        state.CompletedStages.Should().Equal(1);
        state.Rewards.Should().BeEmpty();
    }

    [Fact]
    public async Task MilestoneStage_OffersFixedThreeOptionsAndClaimAddsCardToCollection()
    {
        var userId = Guid.NewGuid();
        var user = OrleansService.CreateUserHandle(userId);

        await OrleansService.Transactions.Run(() => user.Cards.Initialize());
        await OrleansService.Transactions.Run(() => user.Campaign.CompleteStage(2));

        var firstOffer = await OrleansService.Transactions.Run(() => user.Campaign.GetRewardOptions(2));
        var secondOffer = await OrleansService.Transactions.Run(() => user.Campaign.GetRewardOptions(2));

        firstOffer.Should().HaveCount(3);
        firstOffer.Should().OnlyHaveUniqueItems();
        secondOffer.Should().Equal(firstOffer);

        var outsideCard = CardTypeExtensions.All.First(c => c != CardType.Dud && firstOffer.Contains(c) == false);
        var invalidClaim = await OrleansService.Transactions.Run(() => user.Campaign.ClaimReward(2, outsideCard));
        invalidClaim.Should().BeFalse();

        var chosen = firstOffer[0];
        var claimed = await OrleansService.Transactions.Run(() => user.Campaign.ClaimReward(2, chosen));
        claimed.Should().BeTrue();

        var duplicateClaim = await OrleansService.Transactions.Run(() => user.Campaign.ClaimReward(2, chosen));
        duplicateClaim.Should().BeFalse();

        var hasCard = await OrleansService.Transactions.Run(() => user.Cards.HasCard(chosen));
        hasCard.Should().BeTrue();

        var projection = (SharedCampaign.Projection)(await OrleansService.Transactions.Run(() => user.Campaign.GetProjection()))
            .ToContext();

        projection.CompletedStages.Should().Contain(2);
        projection.Rewards.Should().ContainSingle(r => r.StageId == 2 && r.Claimed && r.RewardCard == chosen);
    }

    [Fact]
    public async Task MilestoneStage_FallsBackToUnownedCardsWhenCuratedPoolIsAlreadyOwned()
    {
        var userId = Guid.NewGuid();
        var user = OrleansService.CreateUserHandle(userId);
        var stage2 = GetSiloService<ICampaignConfig>().Value.GetStage(2)!;

        await OrleansService.Transactions.Run(async () => {
            await user.Cards.Initialize();
            foreach (var card in stage2.RewardPool)
                await user.Cards.AddCard(card);
        });

        await OrleansService.Transactions.Run(() => user.Campaign.CompleteStage(2));
        var options = await OrleansService.Transactions.Run(() => user.Campaign.GetRewardOptions(2));

        options.Should().HaveCount(3);
        options.Should().OnlyHaveUniqueItems();
        options.Should().NotIntersectWith(stage2.RewardPool);
    }

    [Fact]
    public async Task MarkCutsceneWatched_PersistsAndProjects()
    {
        var userId = Guid.NewGuid();
        var user = OrleansService.CreateUserHandle(userId);

        await OrleansService.Transactions.Run(() => user.Campaign.MarkCutsceneWatched(1));
        await OrleansService.Transactions.Run(() => user.Campaign.MarkCutsceneWatched(1));
        await OrleansService.Transactions.Run(() => user.Campaign.MarkCutsceneWatched(2));

        var projection = (SharedCampaign.Projection)(await OrleansService.Transactions.Run(() => user.Campaign.GetProjection()))
            .ToContext();

        projection.WatchedCutscenes.Should().Equal(1, 2);
    }

    [Fact]
    public void MatchBotProfile_UsesCampaignBotProfileWhenFixtureUnset()
    {
        var botConfig = Substitute.For<IBotConfig>();
        botConfig.Value.Returns(new BotConfigOptions { CurrentProfile = BotProfile.Medium });

        var options = new MatchCreateOptions
        {
            Type = GameMatchType.LastManStandingTurnBased,
            IsRanked = false,
            Campaign = new CampaignMatchOptions
            {
                StageId = 15,
                BotProfile = BotProfile.Hard,
                OpponentHealth = 5,
                OpponentName = "The Innkeeper"
            }
        };

        MatchBotProfile.Resolve(options, botConfig).Should().Be(BotProfile.Hard);
    }
}
