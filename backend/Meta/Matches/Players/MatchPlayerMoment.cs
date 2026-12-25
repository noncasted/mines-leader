using System.Text.Json;
using Game.MatchMetrics;

namespace Meta.Matches;

// An event of a player as it was written: turn.end {number, seconds, cells, cards}, card.play {card, board, cells},
// match.end {result, seconds}. Time - seconds of the match clock, At - the server time.
public sealed record MatchPlayerMoment
{
    public required string Name { get; init; }
    public required float Time { get; init; }
    public required DateTime At { get; init; }
    public required JsonElement Fields { get; init; }

    public static MatchPlayerMoment From(MatchMetricEventInfo info)
    {
        return new MatchPlayerMoment
        {
            Name = info.Name,
            Time = info.Time,
            At = info.At,
            Fields = info.Fields
        };
    }
}
