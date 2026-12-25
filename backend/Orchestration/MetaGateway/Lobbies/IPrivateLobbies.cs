using Shared;

namespace MetaGateway.Lobbies;

public interface IPrivateLobbies
{
    Task<SharedPrivateLobby.CreateResponse> Create(Guid hostId, GameMatchType type);
    Task Cancel(Guid hostId);
    Task<SharedPrivateLobby.JoinResponse> Join(Guid guestId, string rawCode);
}
