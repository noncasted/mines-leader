using System;
using System.Collections.Generic;
using MemoryPack;

// ReSharper disable UnusedAutoPropertyAccessor.Global

namespace Shared
{
    public partial class SharedBackendUser
    {
        [MemoryPackable]
        public partial class ProfileProjection : INetworkContext
        {
            public Guid Id { get; init; }
            public string Name { get; init; } = string.Empty;
        }

        [MemoryPackable]
        public partial class UserStatsProjection : INetworkContext, IUserStatsState
        {
            public Dictionary<UserStatType, long> Counters { get; init; } = new();
            public Dictionary<CardGroup, long> CardsPlayedByGroup { get; init; } = new();

            public long Get(UserStatType type)
            {
                if (Counters == null)
                    return 0;

                return Counters.TryGetValue(type, out var value) ? value : 0;
            }

            public long GetCardsPlayed(CardGroup group)
            {
                if (CardsPlayedByGroup == null)
                    return 0;

                return CardsPlayedByGroup.TryGetValue(group, out var value) ? value : 0;
            }
        }

        [MemoryPackable]
        public partial class InGameAchievementsProjection : INetworkContext
        {
            public List<UnlockedAchievement> Unlocked { get; init; } = new();

            [MemoryPackable]
            public partial class UnlockedAchievement
            {
                public InGameAchievementType Type { get; init; }
                public int Tier { get; init; }
                public DateTime Date { get; init; }

                /// <summary>The player has already picked the reward, the achievement can no longer be opened.</summary>
                public bool Claimed { get; init; }

                public CardType? RewardCard { get; init; }
            }
        }

        [MemoryPackable]
        public partial class AchievementRewardOptionsRequest : INetworkContext
        {
            public InGameAchievementType Type { get; init; }
            public int Tier { get; init; }
        }

        [MemoryPackable]
        public partial class AchievementRewardOptionsResponse : INetworkContext
        {
            public InGameAchievementType Type { get; init; }
            public int Tier { get; init; }
            public List<CardType> Options { get; init; } = new();
        }

        [MemoryPackable]
        public partial class ClaimAchievementRewardRequest : INetworkContext
        {
            public InGameAchievementType Type { get; init; }
            public int Tier { get; init; }
            public CardType Card { get; init; }
        }

        [MemoryPackable]
        public partial class UpdateDeckRequest : INetworkContext
        {
            public DeckProjection Projection { get; init; }
        }

        [MemoryPackable]
        public partial class DeckProjection : INetworkContext
        {
            public Dictionary<int, Entry> Entries { get; init; }
            public int SelectedIndex { get; init; }

            [MemoryPackable]
            public partial class Entry
            {
                public int DeckIndex { get; init; }
                public IReadOnlyList<CardType> Cards { get; init; }
            }
        }

        [MemoryPackable]
        public partial class Match : INetworkContext
        {
            public Guid Id { get; init; }
            public List<Guid> Participants { get; init; }
            public DateTime Date { get; init; }
            public Guid Winner { get; init; }
            public TimeSpan Time { get; init; }
            public GameMatchType Type { get; init; }

            /// <summary>Filled for the requesting player: the name of the other match participant.</summary>
            public string OpponentName { get; init; } = string.Empty;
        }

        [MemoryPackable]
        public partial class RatingProjection : INetworkContext
        {
            public int Rating { get; init; }
        }

        [MemoryPackable]
        public partial class CardsProjection : INetworkContext
        {
            public List<CardType> OwnedCards { get; init; } = new();
        }

        [MemoryPackable]
        public partial class MatchHistoryRequest : INetworkContext
        {
            public int Count { get; init; }
        }

        [MemoryPackable]
        public partial class MatchHistoryResponse : INetworkContext
        {
            public List<Match> Matches { get; init; } = new();
        }

        [MemoryPackable]
        public partial class MatchDetailsRequest : INetworkContext
        {
            public Guid MatchId { get; init; }
        }

        [MemoryPackable]
        public partial class MatchDetailsResponse : INetworkContext
        {
            public Guid MatchId { get; init; }
            public List<CardType> OpponentCards { get; init; } = new();
            public List<CardType> OwnCards { get; init; } = new();
            public TimeSpan Time { get; init; }
            public int RatingChange { get; init; }
            public bool Won { get; init; }
            public string OpponentName { get; init; } = string.Empty;
            public DateTime Date { get; init; }
            public GameMatchType Type { get; init; }
        }
    }

    [MemoryPackUnion(101, typeof(SharedBackendUser.ProfileProjection))]
    [MemoryPackUnion(1001, typeof(SharedBackendUser.UserStatsProjection))]
    [MemoryPackUnion(1002, typeof(SharedBackendUser.InGameAchievementsProjection))]
    [MemoryPackUnion(1003, typeof(SharedBackendUser.AchievementRewardOptionsRequest))]
    [MemoryPackUnion(1004, typeof(SharedBackendUser.AchievementRewardOptionsResponse))]
    [MemoryPackUnion(1005, typeof(SharedBackendUser.ClaimAchievementRewardRequest))]
    [MemoryPackUnion(1006, typeof(SharedBackendUser.UpdateDeckRequest))]
    [MemoryPackUnion(1007, typeof(SharedBackendUser.DeckProjection))]
    [MemoryPackUnion(1008, typeof(SharedBackendUser.Match))]
    [MemoryPackUnion(1009, typeof(SharedBackendUser.RatingProjection))]
    [MemoryPackUnion(1010, typeof(SharedBackendUser.CardsProjection))]
    [MemoryPackUnion(1011, typeof(SharedBackendUser.MatchHistoryRequest))]
    [MemoryPackUnion(1012, typeof(SharedBackendUser.MatchHistoryResponse))]
    [MemoryPackUnion(1013, typeof(SharedBackendUser.MatchDetailsRequest))]
    [MemoryPackUnion(1014, typeof(SharedBackendUser.MatchDetailsResponse))]
    public partial class NetworkContextUnion
    {
    }
}
