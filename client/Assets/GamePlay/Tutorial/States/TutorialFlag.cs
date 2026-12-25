using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialFlag : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.Flag;
        public override string Title => "Mark a mine";
        public override string Hint => "A 1 means one mine touches it, even diagonally. Only one covered square touches this 1.";
        public override string Instruction => "Right-click or hold the mine";
        public override string Retry => "Count diagonals. Flag the only covered neighbour of the 1.";
        public override Position? Target => TutorialOptions.MineClue;

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent)
        {
            if (action is not SharedGameAction.SetFlag flag || flag.Position != TutorialOptions.Mine)
                return TutorialChange.Rejected;

            return new TutorialChange(new TutorialChord(), flag: new BoardSnapshotRecord.Flag
            {
                Position = flag.Position,
                IsFlagged = true
            });
        }
    }
}
