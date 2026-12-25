using System;
using Shared;

namespace Meta
{
    // One row of the match history. Rows come in a batch on request, without reactive updates: the history changes
    // only between visits of the profile screen.
    public class ProfileMatchEntry
    {
        public required Guid Id { get; init; }
        public required GameMatchType Type { get; init; }
        public required string OpponentName { get; init; }
        public required bool Won { get; init; }
        public required DateTime Date { get; init; }
        public required TimeSpan Time { get; init; }
    }
}
