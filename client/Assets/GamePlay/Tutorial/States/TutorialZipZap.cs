using System;
using System.Collections.Generic;
using System.Linq;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialZipZap : TutorialCard<CardUsePayload.ZipZap>
    {
        protected override CardType Type => CardType.ZipZap;
        public override Position? Target => TutorialOptions.ZipZap;
        public override TutorialFocus Focus => TutorialFocus.ZipZap;
        public override string Title => "Chain lightning";
        public override string Hint => "ZipZap jumps between nearby mines, skipping flags.";
        public override string Instruction => "Drag ZipZap to the target";

        protected override TutorialChange Play(
            TutorialBoard board,
            TutorialBoard opponent,
            Position center,
            SharedGameAction.CardUse use)
        {
            var config = board.Configs.ZipZap_Normal;

            if (board.IsTaken(center) == false || TutorialBoard.Pattern(center, config.Size).Any(board.IsOpen) == false)
                throw new InvalidOperationException("The tutorial needs a covered ZipZap target next to an open cell.");

            var chain = new List<Position>();

            for (var i = 0; i < config.Size; i++)
            {
                var candidates = TutorialBoard.Pattern(center, config.SearchRadius)
                                              .Where(board.IsMine)
                                              .Where(p => p != TutorialOptions.Mine && chain.Contains(p) == false)
                                              .OrderBy(p => p.DistanceTo(center))
                                              .ToList();

                if (candidates.Count == 0)
                    break;

                center = candidates[0];
                chain.Add(center);
            }

            if (chain.Count < 2)
                throw new InvalidOperationException("The tutorial needs at least two unflagged mines in the chain.");

            var opened = board.Clear(chain, chain, out var updated);
            var record = CreateRecord(board, use, new CardActionSnapshot.ZipZap
            {
                TargetPlayer = board.PlayerId,
                TargetCells = chain,
                OpenedCells = opened,
                UpdatedFreeCells = updated
            });
            return new TutorialChange(new TutorialOpponentIntro(), use: record);
        }
    }
}
