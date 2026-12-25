using System;
using MemoryPack;

// ReSharper disable UnusedAutoPropertyAccessor.Global

namespace Shared
{
    public static partial class SharedPrivateLobby
    {
        // Answered with CreateResponse: creates a private 2-player waiting lobby for the given mode.
        [MemoryPackable]
        public partial class CreateRequest : INetworkContext
        {
            public required GameMatchType Type { get; init; }
        }

        [MemoryPackable]
        public partial class CreateResponse : INetworkContext
        {
            public required string Code { get; init; }
            public required GameMatchType Type { get; init; }
        }

        // Answered with EmptyResponse: closes the caller's active waiting lobby, if any.
        [MemoryPackable]
        public partial class CancelRequest : INetworkContext
        {
        }

        // Answered with JoinResponse: enters a private lobby by its code (see LobbyCode).
        // The first guest fills the lobby and starts the match; any subsequent guest is rejected with Full.
        [MemoryPackable]
        public partial class JoinRequest : INetworkContext
        {
            public required string Code { get; init; }
        }

        [MemoryPackable]
        public partial class JoinResponse : INetworkContext
        {
            public required JoinStatus Status { get; init; }
            public string OpponentName { get; init; } = string.Empty;
            public SharedMatchmaking.MatchResult Match { get; init; }
        }

        // One-time projection pushed to the host when a guest joins their lobby and the match is created.
        [MemoryPackable]
        public partial class MatchStarted : INetworkContext
        {
            public required string Code { get; init; }
            public required string OpponentName { get; init; }
            public required SharedMatchmaking.MatchResult Match { get; init; }
        }

        public enum JoinStatus
        {
            Ok = 0,
            NotFound = 1,
            Full = 2,
            OwnLobby = 3,
            Failed = 4
        }
    }

    [MemoryPackUnion(1049, typeof(SharedPrivateLobby.CreateRequest))]
    [MemoryPackUnion(1050, typeof(SharedPrivateLobby.CreateResponse))]
    [MemoryPackUnion(1051, typeof(SharedPrivateLobby.CancelRequest))]
    [MemoryPackUnion(1052, typeof(SharedPrivateLobby.JoinRequest))]
    [MemoryPackUnion(1053, typeof(SharedPrivateLobby.JoinResponse))]
    [MemoryPackUnion(1054, typeof(SharedPrivateLobby.MatchStarted))]
    public partial class NetworkContextUnion
    {
    }
}
