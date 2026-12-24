using Meta;
using NUnit.Framework;

namespace Flow.Tests
{
    public class LobbyLinkParserTests
    {
        [Test]
        public void TryExtractCode_BareCode_NormalizesAndSucceeds()
        {
            var ok = LobbyLinkParser.TryExtractCode("  ab23cd  ", out var code);

            Assert.IsTrue(ok);
            Assert.AreEqual("AB23CD", code);
        }

        [Test]
        public void TryExtractCode_FullUrlWithQuery_ExtractsCode()
        {
            var ok = LobbyLinkParser.TryExtractCode("https://play.minesleader.xyz/?lobby=k9m4p2", out var code);

            Assert.IsTrue(ok);
            Assert.AreEqual("K9M4P2", code);
        }

        [Test]
        public void TryExtractCode_UrlWithExtraParamsAndFragment_ExtractsCode()
        {
            var ok = LobbyLinkParser.TryExtractCode("http://localhost:8080/game/?foo=1&LOBBY=ABCDEF&bar=2#section", out var code);

            Assert.IsTrue(ok);
            Assert.AreEqual("ABCDEF", code);
        }

        [Test]
        public void TryExtractCode_InvalidOrEmpty_ReturnsFalse()
        {
            Assert.IsFalse(LobbyLinkParser.TryExtractCode(null, out _));
            Assert.IsFalse(LobbyLinkParser.TryExtractCode("", out _));
            Assert.IsFalse(LobbyLinkParser.TryExtractCode("   ", out _));
            Assert.IsFalse(LobbyLinkParser.TryExtractCode("TOO-LONG-CODE", out _));
            Assert.IsFalse(LobbyLinkParser.TryExtractCode("https://play.minesleader.xyz/?lobby=BAD", out _));
            Assert.IsFalse(LobbyLinkParser.TryExtractCode("https://play.minesleader.xyz/?other=ABCDEF", out _));
        }

        [Test]
        public void BuildUrl_StripsExistingQueryAndFragment()
        {
            var url = LobbyLinkParser.BuildUrl("https://play.minesleader.xyz/?old=1#top", "ab23cd");

            Assert.AreEqual("https://play.minesleader.xyz/?lobby=AB23CD", url);
        }

        [Test]
        public void BuildUrl_EmptyBase_UsesDefaultBaseUrl()
        {
            var url = LobbyLinkParser.BuildUrl("", "ABCDEF");

            Assert.AreEqual("https://play.minesleader.xyz/?lobby=ABCDEF", url);
        }
    }
}
