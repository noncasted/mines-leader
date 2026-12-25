using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialOpponentTurn : TutorialStep
    {
        public override TutorialFocus Focus => TutorialFocus.OpponentTurn;
        public override string Title => "Opponent's turn";
        public override string Hint => "Wait while your opponent opens squares on their board.";
        public override string Instruction => "Opponent is playing...";
        public override string Retry => Hint;

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent) => TutorialChange.Rejected;
    }
}
