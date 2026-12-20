namespace GamePlay.Cards
{
    // All times are relative to the final contact, which starts the bolt descending.
    public sealed class ZipZapTimeline
    {
        public ZipZapTimeline(int targets, int firstContact, int transferFrames, IZipZapFeedback feedback)
        {
            _targets = targets;
            _firstContact = firstContact;
            _transferFrames = transferFrames;
            _feedback = feedback;
            FinalContact = Contact(targets - 1);
        }

        private readonly int _targets;
        private readonly int _firstContact;
        private readonly int _transferFrames;
        private readonly IZipZapFeedback _feedback;
        private int _nextTarget;
        private bool _struck;

        public int FinalContact { get; }

        public int Contact(int index) => _firstContact + index * _transferFrames;

        // A slow frame can cross several contacts. Each gets one cue, even on a single-target chain.
        public void Advance(int frame)
        {
            while (_nextTarget < _targets && frame >= Contact(_nextTarget))
            {
                _nextTarget++;
                _feedback.Impact();
            }

            if (_struck == false && frame >= FinalContact + 4)
            {
                _struck = true;
                _feedback.Discharge();
            }
        }
    }
}
