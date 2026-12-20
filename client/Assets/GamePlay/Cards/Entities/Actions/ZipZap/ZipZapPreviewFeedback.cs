namespace GamePlay.Cards
{
    // Menu previews share a stationary camera and do not load match audio.
    public sealed class ZipZapPreviewFeedback : IZipZapFeedback
    {
        public void Impact() { }
        public void Discharge() { }
    }
}
