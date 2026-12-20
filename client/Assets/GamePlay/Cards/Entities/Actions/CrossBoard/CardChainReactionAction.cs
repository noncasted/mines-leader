using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardChainReactionAction : ICardAction
    {
        public CardChainReactionAction(
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            ICardContext context)
        {
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _context = context;
        }

        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly ICardContext _context;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.ChainReaction()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.ChainReaction>
        {
            public Snapshot(IBoardCellsAnimator animator, IChainReactionAnimation animation)
            {
                _animator = animator;
                _animation = animation;
            }

            private readonly IBoardCellsAnimator _animator;
            private readonly IChainReactionAnimation _animation;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.ChainReaction payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                // The snapshot includes hidden mines. Only cells changing from open to closed get shutters.
                var shutters = new (Position Cell, int Seed)[payload.TakenCells.Count];

                for (var i = 0; i < shutters.Length; i++)
                {
                    var position = payload.TakenCells[i];
                    shutters[i] = (position, NearestSeed(position, payload.TargetCells));
                }

                await _animation.Play(lifetime, payload.TargetPlayer, payload.TargetCells, shutters, Close);
                lifetime.Token.ThrowIfCancellationRequested();
                await _animator.OpenCells(lifetime, payload.TargetPlayer, payload.UpdatedFreeCells);

                void Close(int index)
                {
                    lifetime.Token.ThrowIfCancellationRequested();
                    _animator.EnsureTaken(payload.TargetPlayer, shutters[index].Cell);
                }
            }

            // Overlapping impacts belong to the first seed in the server's route on equal distance.
            private static int NearestSeed(Position position, IReadOnlyList<Position> seeds)
            {
                var nearest = 0;
                var distance = position.DistanceTo(seeds[0]);

                for (var i = 1; i < seeds.Count; i++)
                {
                    var candidate = position.DistanceTo(seeds[i]);

                    if (candidate < distance)
                    {
                        nearest = i;
                        distance = candidate;
                    }
                }

                return nearest;
            }
        }

        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard board)
            {
                _board = board;
            }

            private readonly IBoard _board;

            public void GetDropData(Vector2Int pointer, List<IBoardCell> result)
            {
                result.Add(_board.Cells[pointer]);
            }
        }
    }
}
