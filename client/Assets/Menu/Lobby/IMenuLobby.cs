using Cysharp.Threading.Tasks;
using Internal;
using Menu.Common;
using Shared;

namespace Menu.Lobby
{
    public interface IMenuLobby
    {
        IViewableDelegate<GameLoadData> GameRequested { get; }
        bool IsBusy { get; }

        UniTaskVoid CreateLobby(GameMatchType type);
        void OpenJoinPanel();
        void CancelLobby(bool showNotification = true);
        void SetCreateEnabled(bool isEnabled);
        void SetOnPlayTab(bool isOnPlayTab);
    }
}
