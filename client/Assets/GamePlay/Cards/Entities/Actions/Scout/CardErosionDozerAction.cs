using System.Collections.Generic;
using System.Linq;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardErosionDozerAction : ICardAction
    {
        public CardErosionDozerAction(
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            CardConfigOptions.ErosionDozer config,
            ICardContext context)
        {
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _config = config;
            _context = context;
        }

        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly CardConfigOptions.ErosionDozer _config;
        private readonly ICardContext _context;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var size = _config.Size;
            var pattern = new Pattern(_context.TargetBoard, size);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.ErosionDozer()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.ErosionDozer>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.ErosionDozer payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var player = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new ErosionDozerTimeline(player.Board, _animator, payload);
                await timeline.Select(lifetime);

                var prefab = GamePlayPrefabs.ErosionDozer;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, timeline, player == _context.Self, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                ErosionDozerView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }

        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard board, int size)
            {
                _board = board;
                _size = size;
            }

            private readonly IBoard _board;
            private readonly int _size;

            public void GetDropData(Vector2Int pointer, List<IBoardCell> result)
            {
                var selected = _board.GetClosedShape(pointer);
                var ordered = selected.OrderBy(t => Vector2Int.Distance(t.BoardPosition, pointer));

                result.AddRange(ordered.Take(_size));
            }
        }
    }
}
