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
    /// Random smoke on opponent's field for 3 rounds.
    /// </summary>
    public class CardChaosFogAction : ICardAction
    {
        public CardChaosFogAction(
            ICardContext context,
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            CardConfigOptions.ChaosFog config)
        {
            _context = context;
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _config = config;
        }

        private readonly ICardContext _context;
        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly CardConfigOptions.ChaosFog _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard, _config.MaxSize);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.ChaosFog()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.ChaosFog>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.ChaosFog payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var isOwned = _context.Self.Id == payload.TargetPlayer;
                await _random.PlayDiceRoll(lifetime, payload.ActualSize, isOwned);
                lifetime.Token.ThrowIfCancellationRequested();

                var player = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new ChaosFogTimeline(player.Board, _animator, payload);

                await timeline.Select(lifetime);

                if (timeline.End == 0)
                    return;

                var prefab = GamePlayPrefabs.ChaosFog;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, timeline, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                timeline.Finish(lifetime);

                ChaosFogView Take() => _factory.Create(effect, prefab, Vector2.zero);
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
