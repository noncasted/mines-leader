using Shared;

namespace Meta.Users;

public static class UserCampaignEvents
{
    [GenerateSerializer]
    public record StageCompleted(int StageId, bool HasCardReward);

    [GenerateSerializer]
    public record RewardOffered(int StageId, IReadOnlyList<CardType> Options);

    [GenerateSerializer]
    public record RewardClaimed(int StageId, CardType? Card);

    [GenerateSerializer]
    public record CutsceneWatched(int CutsceneId);

    [GenerateSerializer]
    public record Reset;
}
