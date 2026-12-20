using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardOpponentFlagReshuffleAction : ICardAction
    {
        public CardOpponentFlagReshuffleAction(
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            ICardContext context,
            CardConfigOptions.OpponentFlagReshuffle config)
        {
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _context = context;
            _config = config;
        }

        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly ICardContext _context;
        private readonly CardConfigOptions.OpponentFlagReshuffle _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);
            var size = _config.Size;

            var pattern = new Pattern(_context.TargetBoard, size);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.OpponentFlagReshuffle()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.OpponentFlagReshuffle>
        {
            public Snapshot(IBoardCellsAnimator animator)
            {
                _animator = animator;
            }

            private readonly IBoardCellsAnimator _animator;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.OpponentFlagReshuffle payload)
            {
                if (payload.UnflaggedCells.Count == 0)
                    await _animator.ShowTargets(lifetime, payload.TargetPlayer, payload.TargetCells);
                else
                    await _animator.ShowTargets(lifetime, payload.TargetPlayer, payload.UnflaggedCells);

                foreach (var position in payload.UnflaggedCells)
                    _animator.UnflagCell(payload.TargetPlayer, position);

                if (payload.FlaggedCells.Count > 0)
                    await _animator.PlayActionAnimation(lifetime, payload.TargetPlayer, payload.FlaggedCells);

                lifetime.Token.ThrowIfCancellationRequested();

                foreach (var position in payload.FlaggedCells)
                    _animator.FlagCell(payload.TargetPlayer, position);

                await _animator.OpenCells(lifetime, payload.TargetPlayer, payload.UpdatedFreeCells);
            }
        }

        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard board, int size)
            {
                _board = board;
                _shape = PatternShapes.Rhombus(size);
            }

            private readonly IBoard _board;
            private readonly IPattenShape _shape;

            public void GetDropData(Vector2Int pointer, List<IBoardCell> result)
            {
                _shape.SelectTaken(_board, pointer, result);
            }
        }
    }
}
