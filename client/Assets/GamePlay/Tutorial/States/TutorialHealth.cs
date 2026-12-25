namespace GamePlay.Tutorial
{
    internal sealed class TutorialHealth : TutorialInspection
    {
        public TutorialHealth(TutorialStep returnTo)
        {
            _returnTo = returnTo;
        }

        private readonly TutorialStep _returnTo;

        public override bool IsDetour => true;
        public override TutorialFocus Focus => TutorialFocus.Health;
        public override string Title => "Health";
        public override string Hint => "Opening a mine costs 1 health. Flag mines instead of opening them.";
        public override string Instruction => "Tap anywhere to continue";
        public override string Retry => Hint;

        public override TutorialStep Next() => _returnTo;
    }
}
