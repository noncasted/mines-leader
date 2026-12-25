using System.Collections.Generic;
using Internal;
using Shared;

namespace Meta
{
    public interface ICampaignStageState
    {
        int Id { get; }
        CampaignAct Act { get; }
        string PortraitKey { get; }
        string OpponentName { get; }
        string Archetype { get; }
        string FreedHint { get; }
        BotProfile BotProfile { get; }
        int OpponentHealth { get; }
        bool IsBoss { get; }
        int CutsceneAfterId { get; }
        bool HasCardReward { get; }
        IReadOnlyList<CardType> HighlightCards { get; }
        IViewableProperty<CampaignStageStatus> Status { get; }
        IViewableProperty<bool> HasPendingReward { get; }
        IViewableProperty<bool> RewardClaimed { get; }
        IViewableProperty<CardType?> RewardCard { get; }
    }

    public class CampaignStageState : ICampaignStageState
    {
        public CampaignStageState(CampaignStageConfig config)
        {
            Id = config.Id;
            Act = config.Act;
            PortraitKey = config.PortraitKey;
            OpponentName = config.OpponentName;
            Archetype = config.Archetype;
            FreedHint = config.FreedHint;
            BotProfile = config.BotProfile;
            OpponentHealth = config.OpponentHealth;
            IsBoss = config.IsBoss;
            CutsceneAfterId = config.CutsceneAfterId;
            HasCardReward = config.HasCardReward;
            HighlightCards = config.HighlightCards;
        }

        private readonly ViewableProperty<CampaignStageStatus> _status = new(CampaignStageStatus.Locked);
        private readonly ViewableProperty<bool> _hasPendingReward = new(false);
        private readonly ViewableProperty<bool> _rewardClaimed = new(false);
        private readonly ViewableProperty<CardType?> _rewardCard = new(null);

        public int Id { get; }
        public CampaignAct Act { get; }
        public string PortraitKey { get; }
        public string OpponentName { get; }
        public string Archetype { get; }
        public string FreedHint { get; }
        public BotProfile BotProfile { get; }
        public int OpponentHealth { get; }
        public bool IsBoss { get; }
        public int CutsceneAfterId { get; }
        public bool HasCardReward { get; }
        public IReadOnlyList<CardType> HighlightCards { get; }

        public IViewableProperty<CampaignStageStatus> Status => _status;
        public IViewableProperty<bool> HasPendingReward => _hasPendingReward;
        public IViewableProperty<bool> RewardClaimed => _rewardClaimed;
        public IViewableProperty<CardType?> RewardCard => _rewardCard;

        public void SetStatus(CampaignStageStatus status)
        {
            _status.Set(status);
        }

        public void SetReward(bool hasPending, bool claimed, CardType? rewardCard)
        {
            _hasPendingReward.Set(hasPending);
            _rewardClaimed.Set(claimed);
            _rewardCard.Set(rewardCard);
        }
    }
}
