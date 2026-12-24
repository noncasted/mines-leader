using System;
using Shared;

namespace Meta
{
    public static class LobbyLinkParser
    {
        public const string QueryParameter = "lobby";
        public const string DefaultBaseUrl = "https://play.minesleader.xyz/";

        public static bool TryExtractCode(string raw, out string code)
        {
            code = string.Empty;

            if (string.IsNullOrWhiteSpace(raw) == true)
                return false;

            var trimmed = raw.Trim();
            var direct = LobbyCode.Normalize(trimmed);

            if (LobbyCode.IsValid(direct) == true)
            {
                code = direct;
                return true;
            }

            if (TryExtractFromQuery(trimmed, out var extracted) == true)
            {
                code = extracted;
                return true;
            }

            return false;
        }

        public static string BuildUrl(string baseUrl, string code)
        {
            var normalized = LobbyCode.Normalize(code);

            if (LobbyCode.IsValid(normalized) == false)
                throw new ArgumentException($"Invalid lobby code '{code}'", nameof(code));

            var cleanBase = StripQueryAndFragment(string.IsNullOrWhiteSpace(baseUrl) ? DefaultBaseUrl : baseUrl.Trim());
            return $"{cleanBase}?{QueryParameter}={normalized}";
        }

        private static bool TryExtractFromQuery(string input, out string code)
        {
            code = string.Empty;

            var fragmentIndex = input.IndexOf('#');
            var withoutFragment = fragmentIndex >= 0 ? input.Substring(0, fragmentIndex) : input;

            var queryIndex = withoutFragment.IndexOf('?');
            var query = queryIndex >= 0 ? withoutFragment.Substring(queryIndex + 1) : withoutFragment;

            if (string.IsNullOrEmpty(query) == true)
                return false;

            var pairs = query.Split('&');

            foreach (var pair in pairs)
            {
                var eqIndex = pair.IndexOf('=');

                if (eqIndex <= 0)
                    continue;

                var key = Uri.UnescapeDataString(pair.Substring(0, eqIndex)).Trim();

                if (string.Equals(key, QueryParameter, StringComparison.OrdinalIgnoreCase) == false)
                    continue;

                var rawValue = Uri.UnescapeDataString(pair.Substring(eqIndex + 1));
                var normalized = LobbyCode.Normalize(rawValue);

                if (LobbyCode.IsValid(normalized) == true)
                {
                    code = normalized;
                    return true;
                }
            }

            return false;
        }

        private static string StripQueryAndFragment(string url)
        {
            var queryIndex = url.IndexOf('?');

            if (queryIndex >= 0)
                url = url.Substring(0, queryIndex);

            var fragmentIndex = url.IndexOf('#');

            if (fragmentIndex >= 0)
                url = url.Substring(0, fragmentIndex);

            return url;
        }
    }
}
