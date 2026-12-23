using System;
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
    /// Swaps a diamond area between both fields.
    /// </summary>
    public class CardDimensionRiftAction : ICardAction
    {
        public CardDimensionRiftAction(
            ICardDropArea dropArea,
            ICardPointerHandler pointerHandler,
            ICardContext context,
            IGameContext gameContext,
            CardConfigOptions.DimensionRift config)
        {
            _dropArea = dropArea;
            _pointerHandler = pointerHandler;
            _context = context;
            _gameContext = gameContext;
            _config = config;
        }

        private readonly ICardDropArea _dropArea;
        private readonly ICardPointerHandler _pointerHandler;
        private readonly ICardContext _context;
        private readonly IGameContext _gameContext;
        private readonly CardConfigOptions.DimensionRift _config;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var selectionLifetime = _pointerHandler.GetUpAwaiterLifetime(lifetime);

            var pattern = new Pattern(_context.TargetBoard, _gameContext.Self.Board, _config.Size);
            var result = await _dropArea.Show(lifetime, selectionLifetime, pattern);

            var payload = new CardUsePayload.DimensionRift()
            {
                Type = _context.Type,
                Position = result.Position.ToPosition()
            };

            return new CardActionResult(result.IsSuccess, payload);
        }

        /// <summary>
        /// The preview highlights the diamond on both boards at once: the swap goes by identical coordinates.
        /// The diamond is clipped by the target board, and both players' boards have the same size, so a position
        /// without a cell on the owner's side is an error.
        /// </summary>
        public class Pattern : ICardDropPattern
        {
            public Pattern(IBoard targetBoard, IBoard ownerBoard, int size)
            {
                _targetBoard = targetBoard;
                _ownerBoard = ownerBoard;
                _shape = PatternShapes.Rhombus(size);
            }

            private readonly IBoard _targetBoard;
            private readonly IBoard _ownerBoard;
            private readonly IPattenShape _shape;
            private readonly List<IBoardCell> _targetCells = new();

            public void GetDropData(Vector2Int pointer, List<IBoardCell> result)
            {
                _targetCells.Clear();
                _shape.All(_targetBoard, pointer, _targetCells);

                foreach (var targetCell in _targetCells)
                {
                    if (_ownerBoard.Cells.TryGetValue(targetCell.BoardPosition, out var ownerCell) == false)
                    {
                        throw new InvalidOperationException(
                            $"Cell {targetCell.BoardPosition} of the target board is not on the board of the owner");
                    }

                    result.Add(targetCell);
                    result.Add(ownerCell);
                }
            }
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.DimensionRift>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.DimensionRift payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var owner = _context.GetPlayer(payload.OwnerPlayer);
                var target = _context.GetPlayer(payload.TargetPlayer);
                var timeline = new DimensionRiftTimeline(owner.Board, target.Board, _animator, payload);

                await timeline.Select(lifetime);

                if (timeline.End > 0)
                {
                    var prefab = GamePlayPrefabs.DimensionRift;
                    var effect = lifetime.Child();

                    try
                    {
                        await Take().Play(effect, timeline, Take);
                    }
                    finally
                    {
                        effect.Terminate();
                    }

                    DimensionRiftView Take() => _factory.Create(effect, prefab, Vector2.zero);
                }

                await timeline.Finish(lifetime);
            }
        }
    }
}
