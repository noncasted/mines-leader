using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardMinefieldScoutAction : ICardAction
    {
        public CardMinefieldScoutAction(
            ICardContext context,
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            CardConfigOptions.MinefieldScout config)
        {
            _context = context;
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _config = config;
        }

        private readonly ICardContext _context;
        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly CardConfigOptions.MinefieldScout _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard, _config.Size);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.MinefieldScout()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.MinefieldScout>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.MinefieldScout payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var player = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new MinefieldScoutTimeline(player.Board, _animator, payload);

                if (timeline.Targets.Count == 0)
                {
                    await timeline.Reveal(lifetime);
                    return;
                }

                await timeline.Select(lifetime);

                var prefab = GamePlayPrefabs.MinefieldScout;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, timeline, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                await timeline.Reveal(lifetime);

                MinefieldScoutView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }

        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard board, int size)
            {
                _board = board;
                _shape = PatternShapes.Line(size, horizontal: true);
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
