using System;
using Cysharp.Threading.Tasks;
using Internal;
using Menu.Common;
using Meta;
using Shared;

namespace Menu.Lobby
{
    public class MenuLobby : IMenuLobby, IScopeSetup, IMetaSetupCompleted
    {
        public MenuLobby(
            IPrivateLobby privateLobby,
            ILobbyUrlBridge urlBridge,
            IGameModesRegistry gameModes,
            MenuPlayLobbyView playView,
            MenuLobbyJoinPanel joinPanel,
            MenuLobbyBanner banner,
            MenuLobbyNotification notification,
            ILog<MenuLobby> log)
        {
            _privateLobby = privateLobby;
            _urlBridge = urlBridge;
            _gameModes = gameModes;
            _playView = playView;
            _joinPanel = joinPanel;
            _banner = banner;
            _notification = notification;
            _log = log;
        }

        private const int HostStartNoticeDelayMs = 1200;
        private const int GuestStartNoticeDelayMs = 900;

        private readonly IPrivateLobby _privateLobby;
        private readonly ILobbyUrlBridge _urlBridge;
        private readonly IGameModesRegistry _gameModes;
        private readonly MenuPlayLobbyView _playView;
        private readonly MenuLobbyJoinPanel _joinPanel;
        private readonly MenuLobbyBanner _banner;
        private readonly MenuLobbyNotification _notification;
        private readonly ILog _log;

        private readonly ViewableDelegate<GameLoadData> _gameRequested = new();

        private IReadOnlyLifetime _lifetime;
        private bool _isRequestInFlight;
        private bool _isTransitioning;
        private bool _isOnPlayTab = true;

        public IViewableDelegate<GameLoadData> GameRequested => _gameRequested;
        public bool IsBusy => _isRequestInFlight || _isTransitioning;

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _lifetime = lifetime;

            _playView.CodeTileButton.ListenClick(lifetime, OnCodeTileClicked);
            _playView.CancelButton.ListenClick(lifetime, () => CancelLobby(showNotification: true));
            _banner.CopyButton.ListenClick(lifetime, OnBannerCopyClicked);
            _banner.CancelButton.ListenClick(lifetime, () => CancelLobby(showNotification: true));

            _privateLobby.Active.View(lifetime, RefreshActiveLobbyViews);
            _privateLobby.MatchStarted.Advise(lifetime, started => OnHostMatchStarted(started).Forget());
        }

        public void OnMetaSetupCompleted(IReadOnlyLifetime lifetime)
        {
            _urlBridge.PendingCode.View(lifetime, code => {
                if (string.IsNullOrEmpty(code) == true)
                    return;

                _urlBridge.ConsumePendingCode();
                JoinAsync(code, fromPanel: false).Forget();
            });
        }

        public void SetCreateEnabled(bool isEnabled) => _playView.SetCreateEnabled(isEnabled);

        public void SetOnPlayTab(bool isOnPlayTab)
        {
            _isOnPlayTab = isOnPlayTab;
            RefreshActiveLobbyViews(_privateLobby.Active.Value);
        }

        public void OpenJoinPanel()
        {
            if (_isTransitioning == true || IsAlive() == false)
                return;

            _joinPanel.Open(_lifetime, rawInput => {
                if (LobbyLinkParser.TryExtractCode(rawInput, out var code) == false)
                {
                    _joinPanel.ShowError("INVALID CODE OR LINK");
                    return;
                }

                JoinAsync(code, fromPanel: true).Forget();
            });
        }

        public async UniTaskVoid CreateLobby(GameMatchType type)
        {
            if (IsBusy == true || IsAlive() == false)
                return;

            _isRequestInFlight = true;

            try
            {
                var lobby = await _privateLobby.Create(_lifetime, type);

                if (_lifetime.IsTerminated == true)
                    return;

                SystemClipboard.Copy(lobby.InviteUrl);
                _playView.ShowCopiedPopup(_lifetime);
            }
            catch (OperationCanceledException) when (_lifetime.IsTerminated == true)
            {
            }
            catch (Exception e)
            {
                _log.Error(e, "Failed to create private lobby");

                if (_lifetime.IsTerminated == false)
                    _notification.ShowError(_lifetime, "FAILED TO CREATE LOBBY");
            }
            finally
            {
                _isRequestInFlight = false;
            }
        }

        public void CancelLobby(bool showNotification = true)
        {
            if (_privateLobby.Active.Value != null && IsAlive() == true)
                CancelLobbyAsync(showNotification).Forget();
        }

        private async UniTaskVoid CancelLobbyAsync(bool showNotification)
        {
            try
            {
                await _privateLobby.Cancel(_lifetime);

                if (showNotification == true && _lifetime.IsTerminated == false)
                    _notification.ShowInfo(_lifetime, "LOBBY CANCELLED", 2.2f);
            }
            catch (OperationCanceledException) when (_lifetime.IsTerminated == true)
            {
            }
            catch (Exception e)
            {
                _log.Error(e, "Failed to cancel private lobby");
            }
        }

        private async UniTaskVoid JoinAsync(string code, bool fromPanel)
        {
            if (IsBusy == true || IsAlive() == false)
                return;

            _isRequestInFlight = true;

            if (fromPanel == true)
                _joinPanel.ShowChecking();

            try
            {
                var response = await _privateLobby.Join(_lifetime, code);

                if (_lifetime.IsTerminated == true)
                    return;

                if (response.Status == SharedPrivateLobby.JoinStatus.Ok)
                {
                    var hostName = string.IsNullOrWhiteSpace(response.OpponentName) ? "FRIEND" : response.OpponentName;

                    if (fromPanel == true)
                        _joinPanel.ShowJoined(hostName);
                    else
                        _notification.ShowPersistent($"JOINED {hostName.ToUpperInvariant()}! LOADING MATCH...");

                    await TransitionToMatchAsync(response.Match, GuestStartNoticeDelayMs);
                    return;
                }

                ShowJoinError(fromPanel, MenuLobbyJoinPanel.FormatError(response.Status));
            }
            catch (OperationCanceledException) when (_lifetime.IsTerminated == true)
            {
            }
            catch (Exception e)
            {
                _log.Error(e, "Failed to join private lobby {Code}", code);

                if (_lifetime.IsTerminated == false)
                    ShowJoinError(fromPanel, fromPanel ? "CONNECTION FAILED" : "FAILED TO JOIN ROOM");
            }
            finally
            {
                _isRequestInFlight = false;
            }
        }

        private async UniTaskVoid OnHostMatchStarted(SharedPrivateLobby.MatchStarted started)
        {
            if (_isTransitioning == true || IsAlive() == false)
                return;

            _joinPanel.Close();
            var opponentName = string.IsNullOrWhiteSpace(started.OpponentName) ? "PLAYER" : started.OpponentName;
            _notification.ShowPersistent($"{opponentName.ToUpperInvariant()} JOINED! LOADING MATCH...");
            await TransitionToMatchAsync(started.Match, HostStartNoticeDelayMs);
        }

        private async UniTask TransitionToMatchAsync(SharedMatchmaking.MatchResult match, int delayMs)
        {
            _isTransitioning = true;

            try
            {
                await UniTask.Delay(delayMs, DelayType.Realtime, cancellationToken: _lifetime.Token);
            }
            catch (OperationCanceledException)
            {
                return;
            }

            if (_lifetime.IsTerminated == false)
                _gameRequested.Invoke(new GameLoadData.Match(match));
        }

        private void ShowJoinError(bool fromPanel, string message)
        {
            if (fromPanel == true)
                _joinPanel.ShowError(message);
            else
                _notification.ShowError(_lifetime, message);
        }

        private void RefreshActiveLobbyViews(ActivePrivateLobby lobby)
        {
            if (lobby == null)
            {
                _playView.HideCodeTile();
                _banner.Hide();
                return;
            }

            _playView.ShowCodeTile(lobby.Code);

            if (_isOnPlayTab == true)
            {
                _banner.Hide();
                return;
            }

            var modeName = _gameModes.Entries.TryGetValue(lobby.Type, out var definition) == true
                ? definition.Name
                : lobby.Type.ToString();

            _banner.Show(lobby, modeName);
        }

        private void OnCodeTileClicked()
        {
            if (TryCopyActiveInviteUrl() == false)
                return;

            _playView.ShowCopiedPopup(_lifetime);
            _playView.FlashCodeTileCopied(_lifetime);
        }

        private void OnBannerCopyClicked()
        {
            if (TryCopyActiveInviteUrl() == false)
                return;

            _banner.ShowCopiedFeedback(_lifetime);
            _notification.ShowInfo(_lifetime, "LINK COPIED!", 2f);
        }

        private bool TryCopyActiveInviteUrl()
        {
            var lobby = _privateLobby.Active.Value;

            if (lobby == null || IsAlive() == false)
                return false;

            SystemClipboard.Copy(lobby.InviteUrl);
            return true;
        }

        private bool IsAlive() => _lifetime != null && _lifetime.IsTerminated == false;
    }
}
