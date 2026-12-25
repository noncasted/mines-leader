namespace GamePlay.Tutorial
{
    internal sealed class TutorialOpponentIntro : TutorialInspection
    {
        public override TutorialFocus Focus => TutorialFocus.OpponentIntro;
        public override string Title => "Your opponent";
        public override string Hint => "In a match you face an opponent on the left board. Watch them take their turn.";
        public override string Instruction => "Tap anywhere to watch opponent's turn";
        public override string Retry => Hint;

        public override TutorialStep Next() => new TutorialOpponentTurn();
    }
}
