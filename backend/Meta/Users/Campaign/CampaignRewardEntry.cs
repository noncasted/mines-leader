using Newtonsoft.Json;
using Shared;

namespace Meta.Users;

[GenerateSerializer]
public class CampaignRewardEntry
{
    public CampaignRewardEntry()
    {
    }

    public CampaignRewardEntry(int stageId)
    {
        StageId = stageId;
    }

    [Id(0), JsonProperty] public int StageId { get; private set; }
    [Id(1), JsonProperty] public List<CardType> RewardOptions { get; private set; } = new();
    [Id(2), JsonProperty] public CardType? UnlockedCard { get; private set; }
    [Id(3), JsonProperty] public bool Claimed { get; private set; }

    public void SetOptions(IReadOnlyList<CardType> options)
    {
        RewardOptions = options.ToList();
    }

    public void MarkClaimed(CardType? card)
    {
        UnlockedCard = card;
        Claimed = true;
    }
}
