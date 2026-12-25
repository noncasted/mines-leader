using System;
using System.Collections.Generic;
using MemoryPack;

namespace Shared
{
    [MemoryPackable]
    public partial class GameCompletedRecord : IMoveSnapshotRecord
    {
        public Guid Winner { get; init; }

        /// <summary>Match duration - from the session start to the victory.</summary>
        public TimeSpan Duration { get; init; }

        /// <summary>Results of every participant: rating and in-game statistics of the match.</summary>
        public List<MatchPlayerResult> Players { get; init; } = new();

        /// <summary>
        /// Full states of both boards at the end of the match, mines included. The client
        /// syncs the boards by them and blows up the loser's mines before the results screen.
        /// </summary>
        public List<BoardRevealState> Boards { get; init; } = new();
    }

    [MemoryPackable]
    public partial class BoardRevealState
    {
        public Guid OwnerId { get; init; }
        public List<CellRevealState> Cells { get; init; } = new();
    }

    [MemoryPackable]
    public partial class CellRevealState
    {
        public Position Position { get; init; }
        public bool IsFree { get; init; }
        public int MinesAround { get; init; }
        public bool IsFlagged { get; init; }
        public bool HasMine { get; init; }
    }

    /// <summary>Results of one player for the match. Collected on the session, sent to the client at the finish.</summary>
    [MemoryPackable]
    public partial class MatchPlayerResult
    {
        public Guid PlayerId { get; init; }

        /// <summary>Rating change for this match, signed.</summary>
        public int RatingChange { get; init; }

        /// <summary>Player rating already including <see cref="RatingChange"/>.</summary>
        public int Rating { get; init; }

        public MatchPlayerStats Stats { get; init; } = new();
    }

    /// <summary>Statistics slice of one player for the match.</summary>
    [MemoryPackable]
    public partial class MatchPlayerStats : IUserStatsState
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
    public partial class TimeLimitedRoundRecord : IMoveSnapshotRecord
    {
        public Guid CurrentPlayer { get; init; }
        public Dictionary<Guid, long> SecondsLeft { get; init; }
    }

    [MemoryPackable]
    public partial class LastManStandingRoundRecord : IMoveSnapshotRecord
    {
        public Guid CurrentPlayer { get; init; }
        public int CurrentRound { get; init; }
        public int SecondsLeft { get; init; }
    }
}
