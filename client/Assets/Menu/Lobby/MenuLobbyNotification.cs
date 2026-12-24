using System;
using Cysharp.Threading.Tasks;
using Internal;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Lobby
{
    public class MenuLobbyNotification
    {
        public MenuLobbyNotification(MenuLobbyNotificationBindings bindings)
        {
            _root = bindings.GameObject;
            _border = bindings.Image;
            _message = bindings.Message.TextMeshProUGUI;

            _root.SetActive(false);
        }

        private static readonly Color InfoBorderColor = new(0.9098039f, 0.75686276f, 0.4392157f, 1f);
        private static readonly Color ErrorBorderColor = new(0.8509804f, 0.30588236f, 0.30588236f, 1f);

        private readonly GameObject _root;
        private readonly Image _border;
        private readonly TMP_Text _message;

        private ILifetime _displayLifetime;

        public void ShowInfo(IReadOnlyLifetime parentLifetime, string message, float durationSeconds = 3.2f)
        {
            ShowTimed(parentLifetime, message, InfoBorderColor, durationSeconds);
        }

        public void ShowError(IReadOnlyLifetime parentLifetime, string message, float durationSeconds = 4.2f)
        {
            ShowTimed(parentLifetime, message, ErrorBorderColor, durationSeconds);
        }

        public void ShowPersistent(string message)
        {
            _displayLifetime?.Terminate();
            _displayLifetime = null;

            _border.color = InfoBorderColor;
            _message.text = message;
            _root.SetActive(true);
        }

        public void Hide()
        {
            _displayLifetime?.Terminate();
            _displayLifetime = null;
            _root.SetActive(false);
        }

        private void ShowTimed(IReadOnlyLifetime parentLifetime, string message, Color borderColor, float durationSeconds)
        {
            _displayLifetime?.Terminate();
            var lifetime = parentLifetime.Child();
            _displayLifetime = lifetime;

            _border.color = borderColor;
            _message.text = message;
            _root.SetActive(true);

            HideAfterDelay(lifetime, durationSeconds).Forget();
        }

        private async UniTaskVoid HideAfterDelay(ILifetime lifetime, float durationSeconds)
        {
            try
            {
                await UniTask.Delay(TimeSpan.FromSeconds(durationSeconds), DelayType.Realtime, cancellationToken: lifetime.Token);
            }
            catch (OperationCanceledException)
            {
                return;
            }

            if (lifetime.IsTerminated == true)
                return;

            _root.SetActive(false);
            lifetime.Terminate();
        }
    }
}
