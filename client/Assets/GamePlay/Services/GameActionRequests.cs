using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace GamePlay.Services
{
    public interface IGameActionRequests
    {
        UniTask<EmptyResponse> Request(INetworkContext action);
    }

    public sealed class GameActionRequests : IGameActionRequests
    {
        public GameActionRequests(INetworkConnection connection)
        {
            _connection = connection;
        }

        private readonly INetworkConnection _connection;

        public UniTask<EmptyResponse> Request(INetworkContext action)
        {
            return _connection.Request(action);
        }
    }
}
