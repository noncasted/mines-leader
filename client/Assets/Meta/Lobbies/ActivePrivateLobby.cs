using Shared;

namespace Meta
{
    public sealed class ActivePrivateLobby
    {
        public ActivePrivateLobby(string code, GameMatchType type, string inviteUrl)
        {
            Code = code;
            Type = type;
            InviteUrl = inviteUrl;
        }

        public string Code { get; }
        public GameMatchType Type { get; }
        public string InviteUrl { get; }
    }
}
