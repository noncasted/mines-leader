using System;
using System.Collections.Generic;
using Shared;

namespace GamePlay.Loop
{
    public class MatchCompletedData
    {
        public required MatchResultType Type { get; init; }
        public TimeSpan Duration { get; init; } = TimeSpan.Zero;
        public int RatingChange { get; init; }
        public int CurrentRating { get; init; }

        // Stats of the local player in the match. Empty when the match ended without results.
        public IUserStatsState Stats { get; init; } = new MatchPlayerStats();

        public Guid LoserId { get; init; } = Guid.Empty;

        // Server states of both boards at the end of the match. Empty when the match ended without results.
        public IReadOnlyList<BoardRevealState> Boards { get; init; } = Array.Empty<BoardRevealState>();

        // A match that ended without results (a leave, a broken sync): no duration, rating, stats or boards.
        public static MatchCompletedData WithoutResults(MatchResultType type)
        {
            return new MatchCompletedData { Type = type };
        }
    }
}