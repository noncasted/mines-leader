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

            var span = input.AsSpan();
            var fragmentIndex = span.IndexOf('#');

            if (fragmentIndex >= 0)
                span = span[..fragmentIndex];

            var queryIndex = span.IndexOf('?');

            if (queryIndex >= 0)
                span = span[(queryIndex + 1)..];

            if (span.IsEmpty)
                return false;

            while (span.IsEmpty == false)
            {
                var ampIndex = span.IndexOf('&');
                ReadOnlySpan<char> pair;

                if (ampIndex >= 0)
                {
                    pair = span[..ampIndex];
                    span = span[(ampIndex + 1)..];
                }
                else
                {
                    pair = span;
                    span = ReadOnlySpan<char>.Empty;
                }

                var eqIndex = pair.IndexOf('=');

                if (eqIndex <= 0)
                    continue;

                var keySpan = pair[..eqIndex].Trim();
                var keyMatches = keySpan.IndexOf('%') >= 0
                    ? string.Equals(Uri.UnescapeDataString(keySpan.ToString()).Trim(), QueryParameter, StringComparison.OrdinalIgnoreCase)
                    : keySpan.Equals(QueryParameter.AsSpan(), StringComparison.OrdinalIgnoreCase);

                if (keyMatches == false)
                    continue;

                var valueSpan = pair[(eqIndex + 1)..];
                var rawValue = valueSpan.IndexOf('%') >= 0
                    ? Uri.UnescapeDataString(valueSpan.ToString())
                    : valueSpan.ToString();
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
            var span = url.AsSpan();
            var queryIndex = span.IndexOf('?');

            if (queryIndex >= 0)
                span = span[..queryIndex];

            var fragmentIndex = span.IndexOf('#');

            if (fragmentIndex >= 0)
                span = span[..fragmentIndex];

            return span.Length == url.Length ? url : span.ToString();
        }
    }
}
