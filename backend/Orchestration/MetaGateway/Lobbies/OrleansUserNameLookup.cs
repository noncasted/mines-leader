using Infrastructure;
using Meta.Users;

namespace MetaGateway.Lobbies;

public class OrleansUserNameLookup : IUserNameLookup
{
    public OrleansUserNameLookup(IOrleans orleans)
    {
        _orleans = orleans;
    }

    private readonly IOrleans _orleans;

    public async Task<(string First, string Second)> GetNames(Guid firstUserId, Guid secondUserId)
    {
        var states = await _orleans.Transactions.Run(() => Task.WhenAll(
            _orleans.CreateUserHandle(firstUserId).Entity.GetState(),
            _orleans.CreateUserHandle(secondUserId).Entity.GetState()));

        return (states[0].Name, states[1].Name);
    }
}
