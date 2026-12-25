using System;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialCoinToss : TutorialStep
    {
        private readonly Guid _cardId = Guid.NewGuid();
        private readonly Guid _modifierId = Guid.NewGuid();

        public override TutorialFocus Focus => TutorialFocus.CoinToss;
        public override string Title => "Buff cards";
        public override string Hint => "Some cards boost your resources. Coin Toss gambles for +2 extra turns this round.";
        public override string Instruction => "Drag Coin Toss onto the board";
        public override string Retry => "Hold Coin Toss and release it above your hand.";

        public PlayerSnapshotRecord.CardAdd Grant(Guid playerId)
        {
            return new PlayerSnapshotRecord.CardAdd
            {
                PlayerId = playerId,
                CardId = _cardId,
                Type = CardType.CoinToss
            };
        }

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent)
        {
            if (action is not SharedGameAction.CardUse use || use.CardId != _cardId ||
                use.Payload is not CardUsePayload.CoinToss { Type: CardType.CoinToss })
                return TutorialChange.Rejected;

            var record = new PlayerSnapshotRecord.CardUse
            {
                PlayerId = board.PlayerId,
                CardId = _cardId,
                HasDropPosition = use.HasDropPosition,
                DropX = use.DropX,
                DropY = use.DropY,
                Data = new CardActionSnapshot.CoinToss
                {
                    TargetPlayer = board.PlayerId,
                    IsHeads = true
                }
            };

            var overview = new DurationalModifierOverview
            {
                SourceId = _modifierId,
                Key = "cointoss",
                Type = PlayerModifier.AdditionalMoves,
                Value = board.Configs.CoinToss_Normal.WinMoves,
                TurnsToEnd = 1
            };

            return new TutorialChange(new TutorialBuffs(), use: record, modifier: overview);
        }
    }
}
