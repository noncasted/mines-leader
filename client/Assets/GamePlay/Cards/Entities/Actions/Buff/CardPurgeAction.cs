using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    public class CardPurgeAction : ICardAction
    {
        public CardPurgeAction(
            ICardDropDetector dropDetector,
            CardType type)
        {
            _dropDetector = dropDetector;
            _type = type;
        }

        private readonly ICardDropDetector _dropDetector;
        private readonly CardType _type;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var isDropped = await _dropDetector.Wait(lifetime);

            var payload = new CardUsePayload.Purge()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Purge>
        {
            public Snapshot(IBoardCellsAnimator animator, IGameContext context)
            {
                _animator = animator;
                _context = context;
            }

            private readonly IBoardCellsAnimator _animator;
            private readonly IGameContext _context;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Purge payload)
            {
                // The individual EffectRemoved records follow CardUse. Highlight each affected cell once.
                var board = _context.GetPlayer(payload.TargetPlayer).Board;
                var positions = new List<Position>();
                foreach (var cell in board.Cells.Values)
                {
                    if (cell.Effects.Active.Count > 0)
                        positions.Add(cell.BoardPosition.ToPosition());
                }

                return _animator.ShowTargets(lifetime, payload.TargetPlayer, positions);
            }
        }
    }
}
