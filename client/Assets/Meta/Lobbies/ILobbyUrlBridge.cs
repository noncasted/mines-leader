using Cysharp.Threading.Tasks;
using Internal;

namespace Meta
{
    public interface ILobbyUrlBridge
    {
        IViewableProperty<string> PendingCode { get; }
        void ConsumePendingCode();
        string BuildInviteUrl(string code);

        // Reads text from the system clipboard from a user click gesture (Paste button).
        // Returns null if clipboard read is unavailable or denied by the browser.
        UniTask<string> ReadClipboardAsync(IReadOnlyLifetime lifetime);
    }
}
