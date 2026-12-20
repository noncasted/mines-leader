using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialNeighbour : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.Neighbour;
        public override string Title => "A safe move";
        public override string Hint => "The flag accounts for this 1. Its other neighbours are safe.";
        public override string Instruction => "Tap a safe neighbour";
        public override string Retry => "Find the other covered square touching this 1.";
        public override Position? Target => TutorialOptions.SafeClue;

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board)
        {
            if (action is not SharedGameAction.Open open || board.IsSafeNeighbour(open.Position) == false)
                return TutorialChange.Rejected;

            var opened = board.Reveal(new[] { open.Position });
            var next = new TutorialBloodhound();
            return new TutorialChange(next, opened: opened, grant: next.Grant(board.PlayerId));
        }
    }
}
