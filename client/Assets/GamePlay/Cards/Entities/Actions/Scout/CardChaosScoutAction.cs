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
    /// Random line clearance (length 3-7) on own board.
    /// Shows max-length line preview, picks best direction (horizontal/vertical).
    /// </summary>
    public class CardChaosScoutAction : ICardAction
    {
        public CardChaosScoutAction(
            ICardContext context,
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            CardConfigOptions.ChaosScout config)
        {
            _context = context;
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _config = config;
        }

        private readonly ICardContext _context;
        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly CardConfigOptions.ChaosScout _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard, _config.MaxLength);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.ChaosScout()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard board, int maxLength)
            {
                _board = board;
                _horizontalShape = PatternShapes.Line(maxLength, horizontal: true);
                _verticalShape = PatternShapes.Line(maxLength, horizontal: false);
            }

            private readonly IBoard _board;
            private readonly IPattenShape _horizontalShape;
            private readonly IPattenShape _verticalShape;
            private readonly List<IBoardCell> _horizontal = new();
            private readonly List<IBoardCell> _vertical = new();

            public void GetDropData(Vector2Int pointer, List<IBoardCell> result)
            {
                _horizontal.Clear();
                _vertical.Clear();
                _horizontalShape.SelectTaken(_board, pointer, _horizontal);
                _verticalShape.SelectTaken(_board, pointer, _vertical);
                result.AddRange(_horizontal.Count >= _vertical.Count ? _horizontal : _vertical);
            }
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.ChaosScout>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.ChaosScout payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var isOwned = _context.Self.Id == payload.TargetPlayer;
                await _random.PlayDiceRoll(lifetime, payload.ActualLength, isOwned);
                lifetime.Token.ThrowIfCancellationRequested();

                var player = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new ChaosScoutTimeline(player.Board, _animator, payload);

                await timeline.Select(lifetime);

                if (timeline.End > 0)
                {
                    var prefab = GamePlayPrefabs.ChaosScout;
                    var effect = lifetime.Child();

                    try
                    {
                        await Take().Play(effect, timeline, Take);
                    }
                    finally
                    {
                        effect.Terminate();
                    }

                    ChaosScoutView Take() => _factory.Create(effect, prefab, Vector2.zero);
                }

                await timeline.Reveal(lifetime);
            }
        }
    }
}
