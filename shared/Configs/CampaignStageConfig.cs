using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class CampaignStageConfig
    {
        public int Id { get; init; }
        public CampaignAct Act { get; init; }
        public string PortraitKey { get; init; } = string.Empty;
        public string OpponentName { get; init; } = string.Empty;
        public string Archetype { get; init; } = string.Empty;
        public string FreedHint { get; init; } = string.Empty;
        public BotProfile BotProfile { get; init; } = BotProfile.Easy;
        public int OpponentHealth { get; init; } = 3;
        public bool IsBoss { get; init; }
        public int CutsceneAfterId { get; init; }
        public List<CardType> Deck { get; init; } = new List<CardType>();
        public List<CardType> HighlightCards { get; init; } = new List<CardType>();
        public List<CardType> RewardPool { get; init; } = new List<CardType>();

        [MemoryPackIgnore]
        public bool HasCardReward => RewardPool != null && RewardPool.Count > 0;
    }
}
