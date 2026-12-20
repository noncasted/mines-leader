using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Players;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardTrebuchetAction : ICardAction
    {
        public CardTrebuchetAction(
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            IPlayerModifiers modifiers,
            ICardContext context,
            CardConfigOptions.Trebuchet config)
        {
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _modifiers = modifiers;
            _context = context;
            _config = config;
        }

        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly IPlayerModifiers _modifiers;
        private readonly ICardContext _context;
        private readonly CardConfigOptions.Trebuchet _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var size = _config.Size + (int)_modifiers.Values[PlayerModifier.TrebuchetBoost] * 2;
            var pattern = new Pattern(_context.TargetBoard, size);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.Trebuchet()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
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
                _shape.SelectFree(_board, pointer, result);
            }
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Trebuchet>
        {
            public Snapshot(IBoardCellsAnimator animator, ITrebuchetAnimation animation)
            {
                _animator = animator;
                _animation = animation;
            }

            private readonly IBoardCellsAnimator _animator;
            private readonly ITrebuchetAnimation _animation;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Trebuchet payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();
                await _animation.Play(lifetime, payload, Close, UpdateCounts);

                void Close(int index)
                {
                    lifetime.Token.ThrowIfCancellationRequested();
                    _animator.EnsureTaken(payload.TargetPlayer, payload.TakenCells[index]);
                }

                UniTask UpdateCounts()
                {
                    lifetime.Token.ThrowIfCancellationRequested();
                    return _animator.OpenCells(lifetime, payload.TargetPlayer, payload.UpdatedFreeCells);
                }
            }
        }
    }
}
