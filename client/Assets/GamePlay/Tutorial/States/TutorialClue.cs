using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialClue : TutorialInspection
    {
        public override TutorialFocus Focus => TutorialFocus.Clue;
        public override string Title => "Read the numbers";
        public override string Hint => "A 1 means one mine touches this square, even diagonally.";
        public override string Instruction => "Tap the highlighted 1";
        public override string Retry => "Look for the marked 1 at the edge of the open area.";
        public override Position? Target => TutorialOptions.MineClue;

        public override TutorialStep Next() => new TutorialFlag();
    }
}
