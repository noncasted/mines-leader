using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialComplete : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.Complete;
        public override string Title => "Lesson complete!";
        public override string Hint => "You read the clues, flagged a mine and played both cards.";
        public override string Instruction => "Return to the menu";
        public override string Retry => Hint;

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board) => TutorialChange.Rejected;
    }
}
