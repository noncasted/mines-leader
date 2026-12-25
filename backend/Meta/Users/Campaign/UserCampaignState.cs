using Common;
using Infrastructure.State;
using Newtonsoft.Json;
using Shared;

namespace Meta.Users;

[GenerateSerializer]
[GrainEventState(State = "user_campaign", Lookup = "UserCampaign", Key = GrainKeyType.Guid)]
public class UserCampaignState : IEventStateValue, IProjectionPayload
{
    [Id(0), JsonProperty] public string Id { get; set; } = string.Empty;
    [Id(1), JsonProperty] public List<int> CompletedStages { get; private set; } = new();
    [Id(2), JsonProperty] public List<int> WatchedCutscenes { get; private set; } = new();
    [Id(3), JsonProperty] public List<CampaignRewardEntry> Rewards { get; private set; } = new();

    public int Version => 0;

    public void Apply(UserCampaignEvents.StageCompleted e)
    {
        if (CompletedStages.Contains(e.StageId) == false)
            CompletedStages.Add(e.StageId);

        if (e.HasCardReward && FindReward(e.StageId) == null)
            Rewards.Add(new CampaignRewardEntry(e.StageId));
    }

    public void Apply(UserCampaignEvents.RewardOffered e)
    {
        var reward = FindReward(e.StageId);
        reward?.SetOptions(e.Options);
    }

    public void Apply(UserCampaignEvents.RewardClaimed e)
    {
        var reward = FindReward(e.StageId);
        reward?.MarkClaimed(e.Card);
    }

    public void Apply(UserCampaignEvents.CutsceneWatched e)
    {
        if (WatchedCutscenes.Contains(e.CutsceneId) == false)
            WatchedCutscenes.Add(e.CutsceneId);
    }

    public void Apply(UserCampaignEvents.Reset e)
    {
        CompletedStages.Clear();
        WatchedCutscenes.Clear();
        Rewards.Clear();
    }

    public CampaignRewardEntry? FindReward(int stageId)
    {
        foreach (var entry in Rewards)
        {
            if (entry.StageId == stageId)
                return entry;
        }

        return null;
    }

    public bool IsStageCompleted(int stageId) => CompletedStages.Contains(stageId);

    public bool IsStageUnlocked(int stageId)
    {
        if (stageId <= 1)
            return stageId == 1;

        return CompletedStages.Contains(stageId - 1);
    }

    public INetworkContext ToContext() => new SharedCampaign.Projection
    {
        CompletedStages = CompletedStages.OrderBy(id => id).ToList(),
        WatchedCutscenes = WatchedCutscenes.OrderBy(id => id).ToList(),
        Rewards = Rewards
                  .OrderBy(entry => entry.StageId)
                  .Select(entry => new SharedCampaign.RewardEntry
                  {
                      StageId = entry.StageId,
                      Claimed = entry.Claimed,
                      RewardCard = entry.UnlockedCard
                  })
                  .ToList()
    };
}
