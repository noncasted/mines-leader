namespace GamePlay.Tutorial
{
    internal sealed class TutorialTurns : TutorialInspection
    {
        public override TutorialFocus Focus => TutorialFocus.Turns;
        public override string Title => "Turns";
        public override string Hint => "Each opening or card costs one turn.";
        public override string Instruction => "Tap the Turns counter";
        public override string Retry => "Find how many turns you have left.";

        public override TutorialStep Next() => new TutorialOpening();
    }
}
