using Shared;

namespace MetaGateway.Lobbies;

public sealed class PrivateLobbyEntry
{
    public required string Code { get; init; }
    public required Guid HostId { get; init; }
    public required GameMatchType Type { get; init; }
    public required DateTime CreatedAt { get; init; }
    public bool IsFull { get; private set; }
    public DateTime? MatchedAt { get; private set; }

    public void MarkFull(DateTime at)
    {
        IsFull = true;
        MatchedAt = at;
    }
}
