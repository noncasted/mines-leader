using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace Meta
{
    public class PrivateLobby : IPrivateLobby, IScopeSetup
    {
        public PrivateLobby(
            IMetaBackend backend,
            IMetaConnection metaConnection,
            IBackendProjection<SharedPrivateLobby.MatchStarted> matchStartedProjection,
            ILobbyUrlBridge urlBridge,
            ILog<PrivateLobby> log)
        {
            _backend = backend;
            _metaConnection = metaConnection;
            _matchStartedProjection = matchStartedProjection;
            _urlBridge = urlBridge;
            _log = log;
        }

        private readonly IMetaBackend _backend;
        private readonly IMetaConnection _metaConnection;
        private readonly IBackendProjection<SharedPrivateLobby.MatchStarted> _matchStartedProjection;
        private readonly ILobbyUrlBridge _urlBridge;
        private readonly ILog _log;

        private readonly ViewableProperty<ActivePrivateLobby> _active = new(null);
        private readonly ViewableDelegate<SharedPrivateLobby.MatchStarted> _matchStarted = new();

        public IViewableProperty<ActivePrivateLobby> Active => _active;
        public IViewableDelegate<SharedPrivateLobby.MatchStarted> MatchStarted => _matchStarted;

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _matchStartedProjection.Advise(lifetime, OnMatchStarted);
        }

        public async UniTask<ActivePrivateLobby> Create(IReadOnlyLifetime lifetime, GameMatchType type)
        {
            await _metaConnection.EnsureConnected(lifetime);

            var response = await _backend.CreatePrivateLobby(type);
            var url = _urlBridge.BuildInviteUrl(response.Code);
            var lobby = new ActivePrivateLobby
            {
                Code = response.Code,
                Type = response.Type,
                InviteUrl = url
            };

            _active.Set(lobby);
            _log.Info("Created private lobby {Code} for {Type}", lobby.Code, lobby.Type);
            return lobby;
        }

        public async UniTask Cancel(IReadOnlyLifetime lifetime)
        {
            var current = _active.Value;

            if (current == null)
                return;

            _active.Set(null);
            _log.Info("Cancelling private lobby {Code}", current.Code);

            await _metaConnection.EnsureConnected(lifetime);
            await _backend.CancelPrivateLobby();
        }

        public async UniTask<SharedPrivateLobby.JoinResponse> Join(IReadOnlyLifetime lifetime, string code)
        {
            await _metaConnection.EnsureConnected(lifetime);

            var response = await _backend.JoinPrivateLobby(code);

            if (response.Status == SharedPrivateLobby.JoinStatus.Ok)
                _active.Set(null);

            return response;
        }

        private void OnMatchStarted(SharedPrivateLobby.MatchStarted started)
        {
            _log.Info("Private lobby {Code} matched with {Opponent}, starting session {SessionId}",
                started.Code, started.OpponentName, started.Match.SessionId);

            _active.Set(null);
            _matchStarted.Invoke(started);
        }
    }
}
