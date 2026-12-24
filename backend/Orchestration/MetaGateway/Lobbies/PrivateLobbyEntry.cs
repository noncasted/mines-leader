using Shared;

namespace MetaGateway.Lobbies;

public sealed class PrivateLobbyEntry
{
    public PrivateLobbyEntry(string code, Guid hostId, GameMatchType type, DateTime createdAt)
    {
        Code = code;
        HostId = hostId;
        Type = type;
        CreatedAt = createdAt;
    }

    public string Code { get; }
    public Guid HostId { get; }
    public GameMatchType Type { get; }
    public DateTime CreatedAt { get; }
    public bool IsFull { get; private set; }
    public DateTime? MatchedAt { get; private set; }

    public void MarkFull(DateTime at)
    {
        IsFull = true;
        MatchedAt = at;
    }
}
