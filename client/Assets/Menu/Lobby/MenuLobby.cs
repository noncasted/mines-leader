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
            MenuLobbyBanner banner,
            MenuLobbyNotification notification,
            ILog<MenuLobby> log)
        {
            _privateLobby = privateLobby;
            _urlBridge = urlBridge;
            _gameModes = gameModes;
            _banner = banner;
            _notification = notification;
            _log = log;
        }

        private static readonly TimeSpan HostStartNoticeDelay = TimeSpan.FromMilliseconds(1200);
        private static readonly TimeSpan GuestStartNoticeDelay = TimeSpan.FromMilliseconds(900);

        private readonly IPrivateLobby _privateLobby;
        private readonly ILobbyUrlBridge _urlBridge;
        private readonly IGameModesRegistry _gameModes;
        private readonly MenuLobbyBanner _banner;
        private readonly MenuLobbyNotification _notification;
        private readonly ILog _log;

        private readonly ViewableDelegate<GameLoadData> _gameRequested = new();

        private IReadOnlyLifetime _lifetime;
        private bool _isRequestInFlight;
        private bool _isTransitioning;

        public IViewableDelegate<GameLoadData> GameRequested => _gameRequested;
        public bool IsBusy => _isRequestInFlight || _isTransitioning;

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _lifetime = lifetime;

            _banner.CopyButton.ListenClick(lifetime, OnCopyClicked);
            _banner.CancelButton.ListenClick(lifetime, () => CancelLobby(showNotification: true));

            _privateLobby.Active.View(lifetime, OnActiveLobbyChanged);
            _privateLobby.MatchStarted.Advise(lifetime, started => OnHostMatchStarted(started).Forget());
        }

        public void OnMetaSetupCompleted(IReadOnlyLifetime lifetime)
        {
            _urlBridge.PendingCode.View(lifetime, code => {
                if (string.IsNullOrEmpty(code) == true)
                    return;

                _urlBridge.ConsumePendingCode();
                JoinByCodeAsync(code).Forget();
            });
        }

        public async UniTaskVoid CreateLobby(GameMatchType type)
        {
            if (IsBusy == true || _lifetime == null || _lifetime.IsTerminated == true)
                return;

            _isRequestInFlight = true;

            try
            {
                var lobby = await _privateLobby.Create(_lifetime, type);

                if (_lifetime.IsTerminated == true)
                    return;

                SystemClipboard.Copy(lobby.InviteUrl);
                _banner.ShowCopiedFeedback(_lifetime);
                _notification.ShowInfo(_lifetime, "Lobby link copied! Waiting for friend...");
            }
            catch (OperationCanceledException) when (_lifetime.IsTerminated == true)
            {
            }
            catch (Exception e)
            {
                _log.Error(e, "Failed to create private lobby");

                if (_lifetime.IsTerminated == false)
                    _notification.ShowError(_lifetime, "Failed to create lobby");
            }
            finally
            {
                _isRequestInFlight = false;
            }
        }

        public async UniTaskVoid JoinLobby(string rawInput)
        {
            if (IsBusy == true || _lifetime == null || _lifetime.IsTerminated == true)
                return;

            if (LobbyLinkParser.TryExtractCode(rawInput, out var code) == false)
            {
                _notification.ShowError(_lifetime, "Invalid lobby link or code");
                return;
            }

            await JoinByCodeAsync(code);
        }

        public void CancelLobby(bool showNotification = true)
        {
            if (_privateLobby.Active.Value == null || _lifetime == null || _lifetime.IsTerminated == true)
                return;

            CancelLobbyAsync(showNotification).Forget();
        }

        private async UniTaskVoid CancelLobbyAsync(bool showNotification)
        {
            try
            {
                await _privateLobby.Cancel(_lifetime);

                if (showNotification == true && _lifetime.IsTerminated == false)
                    _notification.ShowInfo(_lifetime, "Lobby cancelled", 2.2f);
            }
            catch (OperationCanceledException) when (_lifetime.IsTerminated == true)
            {
            }
            catch (Exception e)
            {
                _log.Error(e, "Failed to cancel private lobby");
            }
        }

        private async UniTask JoinByCodeAsync(string code)
        {
            if (IsBusy == true || _lifetime == null || _lifetime.IsTerminated == true)
                return;

            _isRequestInFlight = true;

            try
            {
                var response = await _privateLobby.Join(_lifetime, code);

                if (_lifetime.IsTerminated == true)
                    return;

                switch (response.Status)
                {
                    case SharedPrivateLobby.JoinStatus.Ok:
                        _isTransitioning = true;
                        var hostName = string.IsNullOrWhiteSpace(response.OpponentName) ? "friend" : response.OpponentName;
                        _notification.ShowPersistent($"Joined {hostName}! Starting match...");
                        await UniTask.Delay(GuestStartNoticeDelay, DelayType.Realtime, cancellationToken: _lifetime.Token);

                        if (_lifetime.IsTerminated == false)
                            _gameRequested.Invoke(new GameLoadData.Match(response.Match));

                        break;
                    case SharedPrivateLobby.JoinStatus.Full:
                        _notification.ShowError(_lifetime, "Lobby is already full");
                        break;
                    case SharedPrivateLobby.JoinStatus.NotFound:
                        _notification.ShowError(_lifetime, "Lobby not found or closed");
                        break;
                    case SharedPrivateLobby.JoinStatus.OwnLobby:
                        _notification.ShowError(_lifetime, "Cannot join your own lobby");
                        break;
                    default:
                        _notification.ShowError(_lifetime, "Failed to start lobby match");
                        break;
                }
            }
            catch (OperationCanceledException) when (_lifetime.IsTerminated == true)
            {
            }
            catch (Exception e)
            {
                _log.Error(e, "Failed to join private lobby {Code}", code);

                if (_lifetime.IsTerminated == false)
                    _notification.ShowError(_lifetime, "Failed to join lobby");
            }
            finally
            {
                _isRequestInFlight = false;
            }
        }

        private async UniTaskVoid OnHostMatchStarted(SharedPrivateLobby.MatchStarted started)
        {
            if (_isTransitioning == true || _lifetime == null || _lifetime.IsTerminated == true)
                return;

            _isTransitioning = true;

            var opponentName = string.IsNullOrWhiteSpace(started.OpponentName) ? "Player" : started.OpponentName;
            _notification.ShowPersistent($"{opponentName} joined! Starting match...");

            try
            {
                await UniTask.Delay(HostStartNoticeDelay, DelayType.Realtime, cancellationToken: _lifetime.Token);
            }
            catch (OperationCanceledException)
            {
                return;
            }

            if (_lifetime.IsTerminated == true)
                return;

            _gameRequested.Invoke(new GameLoadData.Match(started.Match));
        }

        private void OnActiveLobbyChanged(ActivePrivateLobby lobby)
        {
            if (lobby == null)
            {
                _banner.Hide();
                return;
            }

            var modeName = _gameModes.Entries.TryGetValue(lobby.Type, out var definition) == true
                ? definition.Name
                : lobby.Type.ToString();

            _banner.Show(lobby, modeName);
        }

        private void OnCopyClicked()
        {
            var lobby = _privateLobby.Active.Value;

            if (lobby == null || _lifetime == null || _lifetime.IsTerminated == true)
                return;

            SystemClipboard.Copy(lobby.InviteUrl);
            _banner.ShowCopiedFeedback(_lifetime);
            _notification.ShowInfo(_lifetime, "Lobby link copied!", 2f);
        }
    }
}
