namespace GamePlay.Tutorial
{
    internal sealed class TutorialTurns : TutorialInspection
    {
        public override TutorialFocus Focus => TutorialFocus.Turns;
        public override string Title => "Turns";
        public override string Hint => "Opening a square spent 1 turn. Watch how many turns you have left.";
        public override string Instruction => "Tap anywhere to continue";
        public override string Retry => Hint;

        public override TutorialStep Next() => new TutorialFlag();
    }
}
