using Cluster.Lobbies;
using Infrastructure;
using Meta.Matches;
using Meta.Users;
using MetaGateway.UserFlow;
using Shared;

namespace MetaGateway.Lobbies;

public class PrivateLobbies : IPrivateLobbies
{
    public PrivateLobbies(
        IMatchFactory matchFactory,
        IConnectedUsers users,
        IMessaging messaging,
        IUserNameLookup userNames,
        ILogger<PrivateLobbies> logger)
    {
        _matchFactory = matchFactory;
        _users = users;
        _messaging = messaging;
        _userNames = userNames;
        _logger = logger;
    }

    // Completed codes are kept so a 3rd player clicking the same link gets Full instead of NotFound.
    private static readonly TimeSpan FullCodeRetention = TimeSpan.FromHours(1);

    private readonly IMatchFactory _matchFactory;
    private readonly IConnectedUsers _users;
    private readonly IMessaging _messaging;
    private readonly IUserNameLookup _userNames;
    private readonly ILogger<PrivateLobbies> _logger;

    private readonly Dictionary<string, PrivateLobbyEntry> _byCode = new(StringComparer.Ordinal);
    private readonly Dictionary<Guid, string> _waitingByHost = new();
    private readonly Lock _lock = new();

    public Task<SharedPrivateLobby.CreateResponse> Create(Guid hostId, GameMatchType type)
    {
        string code;

        lock (_lock)
        {
            PruneLocked(DateTime.UtcNow);
            RemoveWaitingLobbyLocked(hostId);

            code = LobbyCodeGenerator.GenerateUnique(_byCode.ContainsKey);
            var entry = new PrivateLobbyEntry
            {
                Code = code,
                HostId = hostId,
                Type = type,
                CreatedAt = DateTime.UtcNow
            };
            _byCode[code] = entry;
            _waitingByHost[hostId] = code;
        }

        _logger.LogInformation("[PrivateLobbies] {HostId} created lobby {Code} for {Type}", hostId, code, type);

        return Task.FromResult(new SharedPrivateLobby.CreateResponse
        {
            Code = code,
            Type = type
        });
    }

    public Task Cancel(Guid hostId)
    {
        string? removedCode;

        lock (_lock)
            removedCode = RemoveWaitingLobbyLocked(hostId);

        if (removedCode != null)
            _logger.LogInformation("[PrivateLobbies] {HostId} cancelled lobby {Code}", hostId, removedCode);

        return Task.CompletedTask;
    }

    public async Task<SharedPrivateLobby.JoinResponse> Join(Guid guestId, string rawCode)
    {
        var code = LobbyCode.Normalize(rawCode);

        if (LobbyCode.IsValid(code) == false)
        {
            return new SharedPrivateLobby.JoinResponse
            {
                Status = SharedPrivateLobby.JoinStatus.NotFound
            };
        }

        PrivateLobbyEntry? entry;

        lock (_lock)
        {
            var now = DateTime.UtcNow;
            PruneLocked(now);

            if (_byCode.TryGetValue(code, out entry) == false)
            {
                return new SharedPrivateLobby.JoinResponse
                {
                    Status = SharedPrivateLobby.JoinStatus.NotFound
                };
            }

            if (entry.IsFull == true)
            {
                _logger.LogInformation("[PrivateLobbies] {GuestId} rejected from full lobby {Code}", guestId, code);

                return new SharedPrivateLobby.JoinResponse
                {
                    Status = SharedPrivateLobby.JoinStatus.Full
                };
            }

            if (entry.HostId == guestId)
            {
                return new SharedPrivateLobby.JoinResponse
                {
                    Status = SharedPrivateLobby.JoinStatus.OwnLobby
                };
            }

            if (_users.IsConnected(entry.HostId) == false)
            {
                RemoveWaitingLobbyLocked(entry.HostId);

                return new SharedPrivateLobby.JoinResponse
                {
                    Status = SharedPrivateLobby.JoinStatus.NotFound
                };
            }

            // Atomically claim the single guest slot: any subsequent player gets Full.
            entry.MarkFull(now);
            _waitingByHost.Remove(entry.HostId);

            // If the guest had their own waiting lobby open, close it too.
            RemoveWaitingLobbyLocked(guestId);
        }

        CreatedMatch match;
        string hostName;
        string guestName;

        try
        {
            (hostName, guestName) = await _userNames.GetNames(entry.HostId, guestId);
            match = await _matchFactory.Create([entry.HostId, guestId], entry.Type, isRanked: false);
        }
        catch (Exception e)
        {
            _logger.LogError(e, "[PrivateLobbies] Failed to create {Type} match for lobby {Code} ({HostId} vs {GuestId})",
                entry.Type, code, entry.HostId, guestId);

            lock (_lock)
                _byCode.Remove(code);

            return new SharedPrivateLobby.JoinResponse
            {
                Status = SharedPrivateLobby.JoinStatus.Failed
            };
        }

        _logger.LogInformation("[PrivateLobbies] {GuestId} joined lobby {Code} of {HostId}, starting match {MatchId}",
            guestId, code, entry.HostId, match.SessionId);

        var hostUpdate = PrivateLobbyMatchStartedUpdate.From(code, guestName, match, entry.HostId);

        try
        {
            await _messaging.SendOneTimeProjection(entry.HostId, hostUpdate);
        }
        catch (Exception e)
        {
            _logger.LogError(e, "[PrivateLobbies] Failed to notify host {HostId} about lobby {Code} match {MatchId}",
                entry.HostId, code, match.SessionId);
        }

        return new SharedPrivateLobby.JoinResponse
        {
            Status = SharedPrivateLobby.JoinStatus.Ok,
            OpponentName = hostName,
            Match = match.ToResult(guestId, Guid.Empty)
        };
    }

    private string? RemoveWaitingLobbyLocked(Guid hostId)
    {
        if (_waitingByHost.Remove(hostId, out var code) == false)
            return null;

        if (_byCode.TryGetValue(code, out var entry) == true && entry.IsFull == false)
            _byCode.Remove(code);

        return code;
    }

    private void PruneLocked(DateTime now)
    {
        List<string>? toRemove = null;

        foreach (var (code, entry) in _byCode)
        {
            var isExpiredFull = entry.IsFull == true && entry.MatchedAt.HasValue == true
                && now - entry.MatchedAt.Value > FullCodeRetention;
            var isDisconnectedWaiting = entry.IsFull == false && _users.IsConnected(entry.HostId) == false;

            if (isExpiredFull == false && isDisconnectedWaiting == false)
                continue;

            toRemove ??= new List<string>();
            toRemove.Add(code);
        }

        if (toRemove == null)
            return;

        foreach (var code in toRemove)
        {
            if (_byCode.Remove(code, out var entry) == true && entry.IsFull == false)
                _waitingByHost.Remove(entry.HostId);
        }
    }
}
