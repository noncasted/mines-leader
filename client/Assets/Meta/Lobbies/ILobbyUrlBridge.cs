using Internal;

namespace Meta
{
    public interface ILobbyUrlBridge
    {
        IViewableProperty<string> PendingCode { get; }
        void ConsumePendingCode();
        string BuildInviteUrl(string code);
    }
}
