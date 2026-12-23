using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    /// <summary>
    /// Random diamond mines (size 1-4) on opponent's field.
    /// </summary>
    public class CardFortuneBlastAction : ICardAction
    {
        public CardFortuneBlastAction(
            ICardContext context,
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            CardConfigOptions.FortuneBlast config)
        {
            _context = context;
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _config = config;
        }

        private readonly ICardContext _context;
        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly CardConfigOptions.FortuneBlast _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard, _config.MaxSize);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.FortuneBlast()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.FortuneBlast>
        {
            public Snapshot(
                IBoardCellsAnimator animator,
                IGameRandom random,
                IGameContext context,
                ICardVfxFactory factory)
            {
                _animator = animator;
                _random = random;
                _context = context;
                _factory = factory;
            }

            private readonly IGameRandom _random;
            private readonly IGameContext _context;
            private readonly IBoardCellsAnimator _animator;
            private readonly ICardVfxFactory _factory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.FortuneBlast payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var isOwned = _context.Self.Id == payload.TargetPlayer;
                await _random.PlayDiceRoll(lifetime, payload.ActualSize, isOwned);
                lifetime.Token.ThrowIfCancellationRequested();

                var player = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new FortuneBlastTimeline(player.Board, _animator, payload);

                await timeline.Select(lifetime);

                if (timeline.End > 0)
                {
                    var prefab = GamePlayPrefabs.FortuneBlast;
                    var effect = lifetime.Child();

                    try
                    {
                        await Take().Play(effect, timeline, Take);
                    }
                    finally
                    {
                        effect.Terminate();
                    }

                    FortuneBlastView Take() => _factory.Create(effect, prefab, Vector2.zero);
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
                _shape.All(_board, pointer, result);
            }
        }
    }
}
