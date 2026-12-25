using Shared;

namespace Meta
{
    public sealed class ActivePrivateLobby
    {
        public required string Code { get; init; }
        public required GameMatchType Type { get; init; }
        public required string InviteUrl { get; init; }
    }
}
