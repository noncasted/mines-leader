namespace MetaGateway.Lobbies;

public interface IUserNameLookup
{
    Task<(string First, string Second)> GetNames(Guid firstUserId, Guid secondUserId);
}
