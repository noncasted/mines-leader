using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    public static partial class SharedCampaign
    {
        [MemoryPackable]
        public partial class Projection : INetworkContext
        {
            public List<int> CompletedStages { get; init; } = new List<int>();
            public List<int> WatchedCutscenes { get; init; } = new List<int>();
            public List<RewardEntry> Rewards { get; init; } = new List<RewardEntry>();
        }

        [MemoryPackable]
        public partial class RewardEntry
        {
            public int StageId { get; init; }
            public bool Claimed { get; init; }
            public CardType? RewardCard { get; init; }
        }

        [MemoryPackable]
        public partial class StartStageRequest : INetworkContext
        {
            public int StageId { get; init; }
        }

        [MemoryPackable]
        public partial class RewardOptionsRequest : INetworkContext
        {
            public int StageId { get; init; }
        }

        [MemoryPackable]
        public partial class RewardOptionsResponse : INetworkContext
        {
            public int StageId { get; init; }
            public List<CardType> Options { get; init; } = new List<CardType>();
        }

        [MemoryPackable]
        public partial class ClaimRewardRequest : INetworkContext
        {
            public int StageId { get; init; }
            public CardType Card { get; init; }
        }

        [MemoryPackable]
        public partial class MarkCutsceneWatchedRequest : INetworkContext
        {
            public int CutsceneId { get; init; }
        }
    }
}
