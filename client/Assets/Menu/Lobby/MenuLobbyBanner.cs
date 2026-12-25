using System;
using Cysharp.Threading.Tasks;
using Internal;
using Meta;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Lobby
{
    public class MenuLobbyBanner
    {
        public MenuLobbyBanner(MenuLobbyBannerBindings bindings)
        {
            _root = bindings.GameObject;
            _statusText = bindings.StatusText.TextMeshProUGUI;
            _copyButton = bindings.CopyButton.Button;
            _copyLabel = bindings.CopyButton.Text.TextMeshProUGUI;
            _cancelButton = bindings.CancelButton.Button;

            _root.SetActive(false);
        }

        private const string CopyDefaultLabel = "COPY";
        private const string CopiedLabel = "COPIED!";

        private readonly GameObject _root;
        private readonly TMP_Text _statusText;
        private readonly Button _copyButton;
        private readonly TMP_Text _copyLabel;
        private readonly Button _cancelButton;

        private ILifetime _feedbackLifetime;

        public Button CopyButton => _copyButton;
        public Button CancelButton => _cancelButton;

        public void Show(ActivePrivateLobby lobby, string modeName)
        {
            _statusText.text = $"LOBBY {lobby.Code}  |  {modeName.ToUpperInvariant()}";
            _copyLabel.text = CopyDefaultLabel;
            _root.SetActive(true);
        }

        public void Hide()
        {
            _feedbackLifetime?.Terminate();
            _feedbackLifetime = null;
            _copyLabel.text = CopyDefaultLabel;
            _root.SetActive(false);
        }

        public void ShowCopiedFeedback(IReadOnlyLifetime parentLifetime)
        {
            _feedbackLifetime?.Terminate();
            var lifetime = parentLifetime.Child();
            _feedbackLifetime = lifetime;

            _copyLabel.text = CopiedLabel;
            ResetCopyLabelAfterDelay(lifetime).Forget();
        }

        private async UniTaskVoid ResetCopyLabelAfterDelay(ILifetime lifetime)
        {
            try
            {
                await UniTask.Delay(TimeSpan.FromSeconds(1.5), DelayType.Realtime, cancellationToken: lifetime.Token);
            }
            catch (OperationCanceledException)
            {
                return;
            }

            if (lifetime.IsTerminated == true)
                return;

            _copyLabel.text = CopyDefaultLabel;
            lifetime.Terminate();
        }
    }
}
