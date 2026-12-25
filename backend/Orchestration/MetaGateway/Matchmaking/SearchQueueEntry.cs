namespace MetaGateway.Matchmaking;

public class SearchQueueEntry
{
    public required Guid UserId { get; init; }

    // N10: SharedMatchmaking.SearchMatch.RequestId, echoed in the search result.
    public required Guid RequestId { get; init; }

    public required DateTime JoinedAt { get; init; }
}
