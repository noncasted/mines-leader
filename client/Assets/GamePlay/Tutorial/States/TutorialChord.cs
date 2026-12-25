using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialChord : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.Chord;
        public override string Title => "Quick open";
        public override string Hint => "All mines around this 1 are flagged. Tap the 1 to open its remaining safe squares at once.";
        public override string Instruction => "Tap the highlighted 1";
        public override string Retry => "Tap the highlighted 1 directly to open around it.";
        public override Position? Target => TutorialOptions.SafeClue;

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent)
        {
            if (action is not SharedGameAction.OpenMultiple open || open.Position != Target)
                return TutorialChange.Rejected;

            var opened = board.OpenAround(open.Position, TutorialOptions.Mine);
            var next = new TutorialBloodhound();
            return new TutorialChange(next, opened: opened, grant: next.Grant(board.PlayerId));
        }
    }
}
