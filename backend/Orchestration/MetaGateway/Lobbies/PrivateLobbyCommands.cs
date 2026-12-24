using MetaGateway.Matchmaking;
using MetaGateway.UserFlow.Commands;
using MetaGateway.UserFlow.Connection;
using Shared;

namespace MetaGateway.Lobbies;

public class PrivateLobbyCommands
{
    public class Create : UserCommand<SharedPrivateLobby.CreateRequest>
    {
        public Create(IPrivateLobbies lobbies, IMatchmaking matchmaking)
        {
            _lobbies = lobbies;
            _matchmaking = matchmaking;
        }

        private readonly IPrivateLobbies _lobbies;
        private readonly IMatchmaking _matchmaking;

        protected override async Task<INetworkContext> Execute(
            IUserSession session,
            SharedPrivateLobby.CreateRequest request)
        {
            await _matchmaking.CancelMatchSearch(session.UserId);
            return await _lobbies.Create(session.UserId, request.Type);
        }
    }

    public class Cancel : UserCommand<SharedPrivateLobby.CancelRequest>
    {
        public Cancel(IPrivateLobbies lobbies)
        {
            _lobbies = lobbies;
        }

        private readonly IPrivateLobbies _lobbies;

        protected override Task<INetworkContext> Execute(
            IUserSession session,
            SharedPrivateLobby.CancelRequest request)
        {
            return _lobbies.Cancel(session.UserId).FromResult();
        }
    }

    public class Join : UserCommand<SharedPrivateLobby.JoinRequest>
    {
        public Join(IPrivateLobbies lobbies, IMatchmaking matchmaking)
        {
            _lobbies = lobbies;
            _matchmaking = matchmaking;
        }

        private readonly IPrivateLobbies _lobbies;
        private readonly IMatchmaking _matchmaking;

        protected override async Task<INetworkContext> Execute(
            IUserSession session,
            SharedPrivateLobby.JoinRequest request)
        {
            var response = await _lobbies.Join(session.UserId, request.Code);

            if (response.Status == SharedPrivateLobby.JoinStatus.Ok)
                await _matchmaking.CancelMatchSearch(session.UserId);

            return response;
        }
    }
}
