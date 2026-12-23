using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardOpponentFlagEraseAction : ICardAction
    {
        public CardOpponentFlagEraseAction(
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            CardConfigOptions.OpponentFlagErase config,
            ICardContext context)
        {
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _config = config;
            _context = context;
        }

        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly CardConfigOptions.OpponentFlagErase _config;
        private readonly ICardContext _context;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);
            var size = _config.Size;

            var pattern = new Pattern(_context.TargetBoard, size);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.OpponentFlagErase()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.OpponentFlagErase>
        {
            public Snapshot(IGameContext context, ICardVfxFactory factory, IBoardCellsAnimator animator)
            {
                _context = context;
                _factory = factory;
                _animator = animator;
            }

            private readonly IGameContext _context;
            private readonly ICardVfxFactory _factory;
            private readonly IBoardCellsAnimator _animator;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.OpponentFlagErase payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var player = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new OpponentFlagEraseTimeline(player.Board, _animator, payload);

                await timeline.Select(lifetime);

                if (timeline.End > 0)
                {
                    var prefab = GamePlayPrefabs.OpponentFlagErase;
                    var effect = lifetime.Child();

                    try
                    {
                        await Take().Play(effect, timeline, Take);
                    }
                    finally
                    {
                        effect.Terminate();
                    }

                    OpponentFlagEraseView Take() => _factory.Create(effect, prefab, Vector2.zero);
                }

                await timeline.Finish(lifetime);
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
