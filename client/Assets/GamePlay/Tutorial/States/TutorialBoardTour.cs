namespace GamePlay.Tutorial
{
    internal sealed class TutorialBoardTour : TutorialInspection
    {
        public override TutorialFocus Focus => TutorialFocus.Board;
        public override string Title => "Your board";
        public override string Hint => "Open safe squares and flag mines.";
        public override string Instruction => "Tap the board to continue";
        public override string Retry => "Tap any square on your board.";

        public override TutorialStep Next() => new TutorialMana();
    }
}
