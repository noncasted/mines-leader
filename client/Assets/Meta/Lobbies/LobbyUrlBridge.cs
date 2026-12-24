using System;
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
#endif
    }
}
