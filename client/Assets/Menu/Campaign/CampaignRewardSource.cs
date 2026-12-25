using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Menu.Unlocks;
using Meta;
using Shared;

namespace Menu.Campaign;

public sealed class CampaignRewardSource : IMenuRewardSource
{
    public CampaignRewardSource(ICampaign campaign, ICampaignStageState stage)
    {
        _campaign = campaign;
        _stage = stage;
    }

    private readonly ICampaign _campaign;
    private readonly ICampaignStageState _stage;

    public string Label => $"STAGE {_stage.Id} - {_stage.OpponentName.ToUpperInvariant()}";

    public UniTask<IReadOnlyList<CardType>> GetOptions()
    {
        return _campaign.GetRewardOptions(_stage.Id);
    }

    public UniTask<bool> Claim(CardType card)
    {
        return _campaign.ClaimReward(_stage.Id, card);
    }
}
