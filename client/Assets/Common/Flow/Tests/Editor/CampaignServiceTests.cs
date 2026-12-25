using System.Collections.Generic;
using Internal;
using Menu.Campaign;
using Meta;
using NUnit.Framework;
using Shared;

namespace Flow.Tests
{
    public sealed class CampaignServiceTests
    {
        [Test]
        public void Progression_Rewards_And_Cutscenes_Track_Projection_State()
        {
            var lifetime = new Lifetime();

            try
            {
                var configs = new CampaignConfigs();
                var projection = new BackendProjection<SharedCampaign.Projection>();
                var service = new CampaignService(configs, projection, null, null, Logs.Of<CampaignService>());
                service.OnSetup(lifetime);

                configs.OnReceived(CampaignConfigOptions.CreateDefault());
                projection.OnReceived(new SharedCampaign.Projection());

                Assert.That(service.Stages.Count, Is.EqualTo(15));
                Assert.That(service.GetStage(1).Status.Value, Is.EqualTo(CampaignStageStatus.Available));
                Assert.That(service.GetStage(2).Status.Value, Is.EqualTo(CampaignStageStatus.Locked));
                Assert.That(service.PendingCutsceneId.Value, Is.EqualTo(CampaignConfigOptions.IntroCutsceneId));

                projection.OnReceived(new SharedCampaign.Projection
                {
                    CompletedStages = new List<int> { 1, 2 },
                    WatchedCutscenes = new List<int> { 1 },
                    Rewards = new List<SharedCampaign.RewardEntry>
                    {
                        new SharedCampaign.RewardEntry { StageId = 2, Claimed = false }
                    }
                });

                Assert.That(service.CompletedCount.Value, Is.EqualTo(2));
                Assert.That(service.HighestUnlockedStageId.Value, Is.EqualTo(3));
                Assert.That(service.GetStage(1).Status.Value, Is.EqualTo(CampaignStageStatus.Completed));
                Assert.That(service.GetStage(2).HasPendingReward.Value, Is.True);
                Assert.That(service.GetStage(3).Status.Value, Is.EqualTo(CampaignStageStatus.Available));
                Assert.That(service.PendingRewardStageId.Value, Is.EqualTo(2));
                Assert.That(service.PendingCutsceneId.Value, Is.EqualTo(0));

                projection.OnReceived(new SharedCampaign.Projection
                {
                    CompletedStages = new List<int> { 1, 2, 3, 4, 5 },
                    WatchedCutscenes = new List<int> { 1 },
                    Rewards = new List<SharedCampaign.RewardEntry>
                    {
                        new SharedCampaign.RewardEntry { StageId = 2, Claimed = true, RewardCard = CardType.Sonar }
                    }
                });

                Assert.That(service.GetStage(2).HasPendingReward.Value, Is.False);
                Assert.That(service.GetStage(2).RewardCard.Value, Is.EqualTo(CardType.Sonar));
                Assert.That(service.PendingCutsceneId.Value, Is.EqualTo(2));
            }
            finally
            {
                lifetime.Terminate();
            }
        }

        [Test]
        public void ArtCatalog_Loads_All_16_Portraits_12_Cutscene_Beats_And_3_Act_Tiles()
        {
            var art = new CampaignArtCatalog();
            var catalog = new CampaignCutsceneCatalog();
            var config = CampaignConfigOptions.CreateDefault();

            foreach (var stage in config.Stages)
                Assert.That(art.GetPortrait(stage.PortraitKey), Is.Not.Null, $"Missing portrait {stage.PortraitKey}");

            Assert.That(art.GetPortrait("mentor"), Is.Not.Null, "Missing mentor portrait");
            Assert.That(art.GetActTile(CampaignAct.TavernHall), Is.Not.Null);
            Assert.That(art.GetActTile(CampaignAct.UpperHall), Is.Not.Null);
            Assert.That(art.GetActTile(CampaignAct.CursedHall), Is.Not.Null);
            Assert.That(art.GetLantern(), Is.Not.Null);
            Assert.That(art.GetCrown(), Is.Not.Null);

            for (var sceneId = 1; sceneId <= 4; sceneId++)
            {
                Assert.That(catalog.TryGetScene(sceneId, out var scene), Is.True);
                Assert.That(scene.Beats.Count, Is.EqualTo(3));

                foreach (var beat in scene.Beats)
                    Assert.That(art.GetCutsceneBeat(beat.SpriteKey), Is.Not.Null, $"Missing beat {beat.SpriteKey}");
            }
        }
    }
}
