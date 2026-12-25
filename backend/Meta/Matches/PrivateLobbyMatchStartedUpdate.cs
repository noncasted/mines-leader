using Meta.Users;
using Shared;

namespace Meta.Matches;

// Sent as a one-time projection to the host of a private lobby when a guest joins and the match is created.
[GenerateSerializer]
public class PrivateLobbyMatchStartedUpdate : IProjectionPayload
{
    [Id(0)] public required string Code { get; init; }
    [Id(1)] public required string OpponentName { get; init; }
    [Id(2)] public required GameMatchType Type { get; init; }
    [Id(3)] public required Guid SessionId { get; init; }
    [Id(4)] public required string ServerUrl { get; init; }
    [Id(5)] public required string Ticket { get; init; }

    public static PrivateLobbyMatchStartedUpdate From(
        string code,
        string opponentName,
        CreatedMatch match,
        Guid userId)
    {
        return new PrivateLobbyMatchStartedUpdate
        {
            Code = code,
            OpponentName = opponentName,
            Type = match.Type,
            SessionId = match.SessionId,
            ServerUrl = match.ServerUrl,
            Ticket = match.Tickets[userId]
        };
    }

    public INetworkContext ToContext()
    {
        return new SharedPrivateLobby.MatchStarted
        {
            Code = Code,
            OpponentName = OpponentName,
            Match = new SharedMatchmaking.MatchResult
            {
                SessionId = SessionId,
                ServerUrl = ServerUrl,
                Type = Type,
                Ticket = Ticket,
                RequestId = Guid.Empty,
                Status = SharedMatchmaking.MatchSearchStatus.Matched
            }
        };
    }
}
