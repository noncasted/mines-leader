using Shared;

namespace Meta.Matches;

public sealed record MatchSetup
{
    public required GameMatchType Type { get; init; }
    public required DateTime StartDate { get; init; }
    public required IReadOnlyList<Guid> Participants { get; init; }
    public required Dictionary<Guid, IReadOnlyList<CardType>> ParticipantDecks { get; init; }
    public required Dictionary<Guid, string> Nicknames { get; init; }
    public bool IsRanked { get; init; } = true;
}
