using System;
using System.Collections.Generic;
using Shared;

namespace Meta
{
    // An expanded match: the decks of both sides, the time and the rating change.
    public class ProfileMatchDetails
    {
        public required Guid Id { get; init; }
        public required GameMatchType Type { get; init; }
        public required string OpponentName { get; init; }
        public required bool Won { get; init; }
        public required TimeSpan Time { get; init; }
        public required int RatingChange { get; init; }
        public required IReadOnlyList<CardType> OwnCards { get; init; }
        public required IReadOnlyList<CardType> OpponentCards { get; init; }
    }
}
