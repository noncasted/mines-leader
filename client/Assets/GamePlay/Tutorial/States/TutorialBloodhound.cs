using System.Linq;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialBloodhound : TutorialCard<CardUsePayload.Bloodhound>
    {
        protected override CardType Type => CardType.Bloodhound;
        public override Position? Target => TutorialOptions.Bloodhound;
        public override TutorialFocus Focus => TutorialFocus.Bloodhound;
        public override string Title => "Your hand";
        public override string Hint => "Your cards appear here. Bloodhound clears a patch of mines.";
        public override string Instruction => "Drag Bloodhound to the target";

        protected override TutorialChange Play(TutorialBoard board, Position center, PlayerSnapshotRecord.CardUse use)
        {
            var targets = TutorialBoard.Pattern(center, board.Configs.BloodHound_Normal.Size)
                                       .Where(board.IsTaken)
                                       .ToList();
            var mines = targets.Where(board.IsMine).ToList();
            var opened = board.Clear(targets, mines, out var updated);
            use.Data = new CardActionSnapshot.Bloodhound
            {
                TargetPlayer = board.PlayerId,
                TargetCells = targets,
                OpenedCells = opened,
                UpdatedFreeCells = updated,
                ExplodedCells = mines
            };

            var next = new TutorialZipZap();
            return new TutorialChange(next, use: use, grant: next.Grant(board.PlayerId));
        }
    }
}
