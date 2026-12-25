using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialComplete : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.Complete;
        public override string Title => "Tutorial complete!";
        public override string Hint => "You mastered clues, flags, quick open, cards, buffs and attacking your opponent.";
        public override string Instruction => "Tap anywhere to return to menu";
        public override string Retry => Hint;

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent) => TutorialChange.Rejected;
    }
}
