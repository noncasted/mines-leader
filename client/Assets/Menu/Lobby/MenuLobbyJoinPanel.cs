using System;
using Cysharp.Threading.Tasks;
using Internal;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Lobby
{
    public class MenuLobbyJoinPanel
    {
        public MenuLobbyJoinPanel(
            MenuLobbyJoinPanelBindings bindings,
            IUpdater updater,
            ILobbyUrlBridge urlBridge)
        {
            _updater = updater;
            _urlBridge = urlBridge;
            _root = bindings.GameObject;
            _codeInput = bindings.Window.CodeInput.TMPInputField;
            _pasteButton = bindings.Window.PasteButton.Button;
            _statusView = bindings.Window.StatusBar.MenuLobbyStatusView;
            _backButton = bindings.Window.BackButton.Button;
            _joinButton = bindings.Window.JoinButton.Button;

            _root.SetActive(false);
        }

        private const string DefaultHint = "ENTER CODE OR PASTE INVITE LINK";

        private readonly IUpdater _updater;
        private readonly ILobbyUrlBridge _urlBridge;
        private readonly GameObject _root;
        private readonly TMP_InputField _codeInput;
        private readonly Button _pasteButton;
        private readonly MenuLobbyStatusView _statusView;
        private readonly Button _backButton;
        private readonly Button _joinButton;

        private ILifetime _openLifetime;
        private bool _isPasting;

        public bool IsOpen => _root.activeSelf;

        public void Open(IReadOnlyLifetime parentLifetime, Action<string> onJoinRequested)
        {
            _openLifetime?.Terminate();
            var lifetime = parentLifetime.Child();
            _openLifetime = lifetime;
            _isPasting = false;

            _codeInput.text = string.Empty;
            _statusView.ShowHint(DefaultHint);
            _joinButton.interactable = true;
            _backButton.interactable = true;
            _pasteButton.interactable = true;

            _backButton.ListenClick(lifetime, Close);
            _joinButton.ListenClick(lifetime, () => onJoinRequested(_codeInput.text));
            _pasteButton.ListenClick(lifetime, () => OnPasteClicked(lifetime).Forget());

            void OnSubmit(string value)
            {
                if (_joinButton.interactable == false)
                    return;

                onJoinRequested(value);
            }

            _codeInput.onSubmit.AddListener(OnSubmit);
            lifetime.Listen(() => _codeInput.onSubmit.RemoveListener(OnSubmit));

            ListenPasteAndEscape(lifetime);

            _root.SetActive(true);
            _codeInput.ActivateInputField();
        }

        public void Close()
        {
            _openLifetime?.Terminate();
            _openLifetime = null;
            _isPasting = false;
            _root.SetActive(false);
        }

        public void ShowChecking()
        {
            _statusView.ShowChecking("CHECKING ROOM...");
            _joinButton.interactable = false;
            _pasteButton.interactable = false;
        }

        public void ShowJoined(string hostName)
        {
            _statusView.ShowSuccess($"ROOM FOUND! JOINING {hostName.ToUpperInvariant()}...");
            _joinButton.interactable = false;
            _backButton.interactable = false;
            _pasteButton.interactable = false;
        }

        public void ShowError(string message)
        {
            _statusView.ShowError(message);
            _joinButton.interactable = true;
            _backButton.interactable = true;
            _pasteButton.interactable = true;
        }

        public static string FormatError(SharedPrivateLobby.JoinStatus status)
        {
            return status switch
            {
                SharedPrivateLobby.JoinStatus.Full => "ROOM IS FULL (2/2)",
                SharedPrivateLobby.JoinStatus.NotFound => "ROOM NOT FOUND",
                SharedPrivateLobby.JoinStatus.OwnLobby => "CANNOT JOIN YOUR OWN ROOM",
                _ => "FAILED TO JOIN ROOM"
            };
        }

        private async UniTaskVoid OnPasteClicked(IReadOnlyLifetime lifetime)
        {
            if (_isPasting == true || _pasteButton.interactable == false)
                return;

            _isPasting = true;
            _pasteButton.interactable = false;

            try
            {
                var clipboardText = await _urlBridge.ReadClipboardAsync(lifetime);

                if (lifetime.IsTerminated == true)
                    return;

                if (clipboardText == null)
                {
                    _statusView.ShowError("CLIPBOARD DENIED - USE CTRL+V");
                    return;
                }

                if (string.IsNullOrWhiteSpace(clipboardText) == true)
                {
                    _statusView.ShowError("CLIPBOARD IS EMPTY");
                    return;
                }

                ApplyPastedText(clipboardText);
            }
            catch (OperationCanceledException) when (lifetime.IsTerminated == true)
            {
            }
            finally
            {
                _isPasting = false;

                if (lifetime.IsTerminated == false)
                    _pasteButton.interactable = _joinButton.interactable;
            }
        }

        private void ApplyPastedText(string raw)
        {
            if (LobbyLinkParser.TryExtractCode(raw, out var code) == true)
            {
                _codeInput.text = code;
                _statusView.ShowHint("CODE PASTED - PRESS JOIN");
                return;
            }

            _codeInput.text = raw.Trim();
            _statusView.ShowHint("TEXT PASTED - CHECK CODE");
        }

        private void ListenPasteAndEscape(IReadOnlyLifetime lifetime)
        {
            SystemClipboard.TakePaste();

            _updater.RunUpdateAction(lifetime, _ => {
                if (Input.GetKeyDown(KeyCode.Escape) == true && _backButton.interactable == true)
                {
                    Close();
                    return;
                }

                var pasted = SystemClipboard.TakePaste();

                if (string.IsNullOrEmpty(pasted) == true || _codeInput.isFocused == false)
                    return;

                ApplyPastedText(pasted);
            }).Forget();
        }
    }
}
