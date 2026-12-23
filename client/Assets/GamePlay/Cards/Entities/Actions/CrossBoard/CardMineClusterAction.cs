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
    /// Plants mines in a cross on opponent's field.
    /// </summary>
    public class CardMineClusterAction : ICardAction
    {
        public CardMineClusterAction(
            ICardContext context,
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            CardConfigOptions.MineCluster config)
        {
            _context = context;
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _config = config;
        }

        private readonly ICardContext _context;
        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly CardConfigOptions.MineCluster _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard, _config.Size);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.MineCluster()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.MineCluster>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.MineCluster payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var player = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new MineClusterTimeline(player.Board, _animator, payload);

                await timeline.Select(lifetime);

                if (timeline.End > 0)
                {
                    var prefab = GamePlayPrefabs.MineCluster;
                    var effect = lifetime.Child();

                    try
                    {
                        await Take().Play(effect, timeline, Take);
                    }
                    finally
                    {
                        effect.Terminate();
                    }

                    MineClusterView Take() => _factory.Create(effect, prefab, Vector2.zero);
                }

                await timeline.Finish(lifetime);
            }
        }

        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard board, int size)
            {
                _board = board;
                _shape = PatternShapes.Cross(size);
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
