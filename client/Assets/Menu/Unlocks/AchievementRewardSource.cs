using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Meta;
using Shared;

namespace Menu.Unlocks;

public sealed class AchievementRewardSource : IMenuRewardSource
{
    public AchievementRewardSource(IAchievementRewards rewards, IAchievementTier tier)
    {
        _rewards = rewards;
        _tier = tier;
    }

    private readonly IAchievementRewards _rewards;
    private readonly IAchievementTier _tier;

    public string Label => _tier.Description.ToUpperInvariant();

    public UniTask<IReadOnlyList<CardType>> GetOptions()
    {
        return _rewards.GetOptions(_tier);
    }

    public UniTask<bool> Claim(CardType card)
    {
        return _rewards.Claim(_tier, card);
    }
}
