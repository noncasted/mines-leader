using System;
using Shared;

namespace GamePlay.Tutorial
{
    internal abstract class TutorialCard<T> : TutorialStep where T : IBoardCardUsePayload
    {
        private readonly Guid _cardId = Guid.NewGuid();

        protected abstract CardType Type { get; }
        public override string Retry => "Hold the card and release it on the marked square.";

        public PlayerSnapshotRecord.CardAdd Grant(Guid playerId)
        {
            return new PlayerSnapshotRecord.CardAdd
            {
                PlayerId = playerId,
                CardId = _cardId,
                Type = Type
            };
        }

        public override TutorialChange Apply(INetworkContext action, TutorialBoard board, TutorialBoard opponent)
        {
            if (action is not SharedGameAction.CardUse use || use.CardId != _cardId ||
                use.Payload is not T payload || payload.Type != Type || payload.Position != Target)
                return TutorialChange.Rejected;

            return Play(board, opponent, payload.Position, use);
        }

        protected PlayerSnapshotRecord.CardUse CreateRecord(
            TutorialBoard board,
            SharedGameAction.CardUse use,
            ICardActionData data)
        {
            return new PlayerSnapshotRecord.CardUse
            {
                PlayerId = board.PlayerId,
                CardId = _cardId,
                HasDropPosition = use.HasDropPosition,
                DropX = use.DropX,
                DropY = use.DropY,
                Data = data
            };
        }

        protected abstract TutorialChange Play(
            TutorialBoard board,
            TutorialBoard opponent,
            Position center,
            SharedGameAction.CardUse use);
    }
}
