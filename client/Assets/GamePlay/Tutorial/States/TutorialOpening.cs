using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialOpening : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.Opening;
        public override string Title => "First move";
        public override string Hint => "Open a safe square to reveal the area around it.";
        public override string Instruction => "Tap the highlighted square";
        public override string Retry => "Start with the marked square. It is safe.";
        public override Position? Target => TutorialOptions.Opening;

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent)
        {
            if (action is not SharedGameAction.Open open || open.Position != Target)
                return TutorialChange.Rejected;

            return new TutorialChange(new TutorialTurns(), opened: board.Reveal(new[] { open.Position }));
        }
    }
}
