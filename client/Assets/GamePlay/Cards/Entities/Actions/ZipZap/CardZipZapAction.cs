using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardZipZapAction : ICardAction
    {
        public CardZipZapAction(
            Guid cardId,
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            ICardContext context)
        {
            _cardId = cardId;
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _context = context;
        }

        private readonly Guid _cardId;
        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly ICardContext _context;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.ZipZap()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition(),
                CardId = _cardId
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.ZipZap>
        {
            public Snapshot(IBoardCellsAnimator animator, IZipZapAnimation animation)
            {
                _animator = animator;
                _animation = animation;
            }

            private readonly IBoardCellsAnimator _animator;
            private readonly IZipZapAnimation _animation;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.ZipZap payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                if (payload.TargetCells.Count > 0)
                    await _animation.Play(lifetime, payload.TargetPlayer, payload.TargetCells);

                // The arcs already mark the direct hits. Outline only the cells opened by the cascade.
                await _animator.ShowCascade(lifetime, payload.TargetPlayer, payload.TargetCells, payload.OpenedCells);
                await _animator.OpenCells(lifetime, payload.TargetPlayer, payload.UpdatedFreeCells);
            }
        }

        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard board)
            {
                _board = board;
            }

            private readonly IBoard _board;

            // The chain starts at the one taken cell under the pointer.
            private readonly IPattenShape _startShape = PatternShapes.Rhombus(1);

            public void GetDropData(Vector2Int pointer, List<IBoardCell> result)
            {
                _startShape.SelectTaken(_board, pointer, result);
            }
        }
    }
}
