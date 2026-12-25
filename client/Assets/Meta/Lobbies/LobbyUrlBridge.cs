using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;
#if UNITY_WEBGL && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Meta
{
    public class LobbyUrlBridge : ILobbyUrlBridge
    {
        public LobbyUrlBridge()
        {
            var initialUrl = ReadInitialUrl();
            _baseUrl = string.IsNullOrWhiteSpace(initialUrl) == false
                ? initialUrl
                : LobbyLinkParser.DefaultBaseUrl;

            if (TryReadInitialCode(initialUrl, out var code) == true)
                _pendingCode.Set(code);
        }

        private const string CliArgPrefix = "--lobby=";

        private readonly string _baseUrl;
        private readonly ViewableProperty<string> _pendingCode = new(null);

        public IViewableProperty<string> PendingCode => _pendingCode;

        public void ConsumePendingCode()
        {
            _pendingCode.Set(null);

#if UNITY_WEBGL && !UNITY_EDITOR
            WebLobbyClearParam();
#endif
        }

        public string BuildInviteUrl(string code)
        {
            return LobbyLinkParser.BuildUrl(_baseUrl, code);
        }

        public async UniTask<string> ReadClipboardAsync(IReadOnlyLifetime lifetime)
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            WebLobbyRequestClipboardRead();

            var deadline = Time.realtimeSinceStartup + 2f;

            while (lifetime.IsTerminated == false && Time.realtimeSinceStartup < deadline)
            {
                var state = WebLobbyGetClipboardReadState();

                if (state == 1)
                    return WebLobbyTakeClipboardReadText() ?? string.Empty;

                if (state < 0)
                    return null;

                await UniTask.Yield(PlayerLoopTiming.Update, lifetime.Token);
            }

            return null;
#else
            await UniTask.CompletedTask;
            return GUIUtility.systemCopyBuffer ?? string.Empty;
#endif
        }

        private static string ReadInitialUrl()
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            return WebLobbyGetUrl();
#else
            return Application.absoluteURL;
#endif
        }

        private static bool TryReadInitialCode(string url, out string code)
        {
            if (LobbyLinkParser.TryExtractCode(url, out code) == true)
                return true;

            foreach (var arg in Environment.GetCommandLineArgs())
            {
                if (arg.StartsWith(CliArgPrefix, StringComparison.OrdinalIgnoreCase) == false)
                    continue;

                var value = arg.Substring(CliArgPrefix.Length);

                if (LobbyLinkParser.TryExtractCode(value, out code) == true)
                    return true;
            }

            code = string.Empty;
            return false;
        }

#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")]
        private static extern string WebLobbyGetUrl();

        [DllImport("__Internal")]
        private static extern void WebLobbyClearParam();

        [DllImport("__Internal")]
        private static extern void WebLobbyRequestClipboardRead();

        [DllImport("__Internal")]
        private static extern int WebLobbyGetClipboardReadState();

        [DllImport("__Internal")]
        private static extern string WebLobbyTakeClipboardReadText();
#endif
    }
}
