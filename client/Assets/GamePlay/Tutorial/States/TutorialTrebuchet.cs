using System.Linq;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialTrebuchet : TutorialCard<CardUsePayload.Trebuchet>
    {
        protected override CardType Type => CardType.Trebuchet;
        public override Position? Target => TutorialOptions.TrebuchetTarget;
        public override TutorialFocus Focus => TutorialFocus.Trebuchet;
        public override string Title => "Trebuchet";
        public override string Hint => "Trebuchet hurls mines onto your opponent's open squares to slow them down.";
        public override string Instruction => "Drag Trebuchet onto the opponent's board";

        protected override TutorialChange Play(
            TutorialBoard board,
            TutorialBoard opponent,
            Position center,
            SharedGameAction.CardUse use)
        {
            var targets = TutorialBoard.Pattern(center, board.Configs.Trebuchet_Normal.Size)
                                       .Where(opponent.IsOpen)
                                       .ToList();
            var taken = opponent.Cover(targets, out var updated);
            var record = CreateRecord(board, use, new CardActionSnapshot.Trebuchet
            {
                TargetPlayer = opponent.PlayerId,
                TargetCells = taken,
                TakenCells = taken,
                UpdatedFreeCells = updated
            });

            return new TutorialChange(new TutorialComplete(), use: record);
        }
    }
}
