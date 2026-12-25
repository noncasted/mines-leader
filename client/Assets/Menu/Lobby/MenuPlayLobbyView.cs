using System;
using Cysharp.Threading.Tasks;
using Internal;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Lobby
{
    public class MenuPlayLobbyView
    {
        public MenuPlayLobbyView(MenuPlayLobbyBindings bindings)
        {
            CreateButton = bindings.CreateButton.Button;
            JoinButton = bindings.JoinButton.Button;
            CodeTileButton = bindings.CodeTile.Button;
            CancelButton = bindings.CodeTile.CancelButton.Button;

            _copiedPopupRoot = bindings.CopiedPopup.GameObject;
            _copiedPopupText = bindings.CopiedPopup.Text.TextMeshProUGUI;
            _codeTileRoot = bindings.CodeTile.GameObject;
            _codeText = bindings.CodeTile.CodeText.TextMeshProUGUI;

            _copiedPopupRoot.SetActive(false);
            _codeTileRoot.SetActive(false);
        }

        private const string DefaultCopiedText = "COPIED!";

        private readonly GameObject _copiedPopupRoot;
        private readonly TMP_Text _copiedPopupText;
        private readonly GameObject _codeTileRoot;
        private readonly TMP_Text _codeText;

        private ILifetime _popupLifetime;
        private ILifetime _tileFlashLifetime;
        private string _activeCode = string.Empty;

        public Button CreateButton { get; }
        public Button JoinButton { get; }
        public Button CodeTileButton { get; }
        public Button CancelButton { get; }

        public void SetCreateEnabled(bool isEnabled)
        {
            CreateButton.interactable = isEnabled;
        }

        public void ShowCodeTile(string code)
        {
            _activeCode = code;
            _tileFlashLifetime?.Terminate();
            _tileFlashLifetime = null;
            _codeText.text = code;
            _codeTileRoot.SetActive(true);
        }

        public void HideCodeTile()
        {
            _activeCode = string.Empty;
            _tileFlashLifetime?.Terminate();
            _tileFlashLifetime = null;
            _codeTileRoot.SetActive(false);
        }

        public void ShowCopiedPopup(IReadOnlyLifetime parentLifetime, string text = DefaultCopiedText)
        {
            _popupLifetime?.Terminate();
            var lifetime = parentLifetime.Child();
            _popupLifetime = lifetime;

            _copiedPopupText.text = text;
            _copiedPopupRoot.SetActive(true);
            HidePopupAfterDelay(lifetime).Forget();
        }

        public void FlashCodeTileCopied(IReadOnlyLifetime parentLifetime)
        {
            if (_codeTileRoot.activeSelf == false || string.IsNullOrEmpty(_activeCode) == true)
                return;

            _tileFlashLifetime?.Terminate();
            var lifetime = parentLifetime.Child();
            _tileFlashLifetime = lifetime;

            _codeText.text = "COPIED!";
            RestoreCodeTextAfterDelay(lifetime).Forget();
        }

        private async UniTaskVoid HidePopupAfterDelay(ILifetime lifetime)
        {
            try
            {
                await UniTask.Delay(TimeSpan.FromSeconds(2.2), DelayType.Realtime, cancellationToken: lifetime.Token);
            }
            catch (OperationCanceledException)
            {
                return;
            }

            if (lifetime.IsTerminated == true)
                return;

            _copiedPopupRoot.SetActive(false);
            lifetime.Terminate();
        }

        private async UniTaskVoid RestoreCodeTextAfterDelay(ILifetime lifetime)
        {
            try
            {
                await UniTask.Delay(TimeSpan.FromSeconds(0.9), DelayType.Realtime, cancellationToken: lifetime.Token);
            }
            catch (OperationCanceledException)
            {
                return;
            }

            if (lifetime.IsTerminated == true)
                return;

            _codeText.text = _activeCode;
            lifetime.Terminate();
        }
    }
}
