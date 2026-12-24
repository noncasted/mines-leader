using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace Meta
{
    public interface IPrivateLobby
    {
        IViewableProperty<ActivePrivateLobby> Active { get; }
        IViewableDelegate<SharedPrivateLobby.MatchStarted> MatchStarted { get; }

        UniTask<ActivePrivateLobby> Create(IReadOnlyLifetime lifetime, GameMatchType type);
        UniTask Cancel(IReadOnlyLifetime lifetime);
        UniTask<SharedPrivateLobby.JoinResponse> Join(IReadOnlyLifetime lifetime, string code);
    }
}
