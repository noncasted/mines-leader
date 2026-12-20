using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialFreePlay : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.FreePlay;
        public override string Title => "On your own";
        public override string Hint => "Use the numbers to find another safe square.";
        public override string Instruction => "Open one safe square";
        public override string Retry => "Find a 1 by the flag. Its other neighbours are safe.";

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board)
        {
            if (action is not SharedGameAction.Open open || board.IsSafe(open.Position) == false)
                return TutorialChange.Rejected;

            return new TutorialChange(new TutorialComplete(), opened: board.Reveal(new[] { open.Position }));
        }
    }
}
