using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class FortuneBlastTimeline
    {
        public readonly struct CoinDrop
        {
            public CoinDrop(IBoardCell cell, Position position, int startFrame, int impactFrame)
            {
                Cell = cell;
                Position = position;
                StartFrame = startFrame;
                ImpactFrame = impactFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int StartFrame { get; }
            public int ImpactFrame { get; }
        }

        public const int FallFrames = 6;
        public const int TailFrames = 8;

        public FortuneBlastTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.FortuneBlast payload)
        {
            _animator = animator;
            _payload = payload;

            IReadOnlyList<Position> cells = payload.TakenCells.Count > 0 ? payload.TakenCells : payload.TargetCells;

            if (cells.Count == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            CellSize = ResolveCellSize(board, cells);
            var unsorted = new List<CoinDrop>(cells.Count);
            var lastImpact = 0;

            foreach (var position in cells)
            {
                var slot = Math.Abs(position.x * 3 + position.y * 5) % 6;
                var startFrame = slot * 2;
                var impactFrame = startFrame + FallFrames;
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                unsorted.Add(new CoinDrop(cell, position, startFrame, impactFrame));

                if (impactFrame > lastImpact)
                    lastImpact = impactFrame;
            }

            unsorted.Sort((a, b) => a.ImpactFrame != b.ImpactFrame
                ? a.ImpactFrame.CompareTo(b.ImpactFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _drops.AddRange(unsorted);

            End = lastImpact + TailFrames;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.FortuneBlast _payload;
        private readonly List<CoinDrop> _drops = new();
        private readonly HashSet<Position> _applied = new();
        private int _next;

        public IReadOnlyList<CoinDrop> Drops => _drops;
        public float CellSize { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, _payload.TargetCells);
        }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            while (_next < _drops.Count && _drops[_next].ImpactFrame <= frame)
            {
                var drop = _drops[_next++];

                if (_applied.Add(drop.Position))
                    _animator.EnsureTaken(_payload.TargetPlayer, drop.Position);
            }
        }

        public async UniTask Finish(IReadOnlyLifetime lifetime)
        {
            Advance(lifetime, End);

            foreach (var position in _payload.TakenCells)
            {
                if (_applied.Add(position))
                    _animator.EnsureTaken(_payload.TargetPlayer, position);
            }

            await _animator.OpenCells(lifetime, _payload.TargetPlayer, _payload.UpdatedFreeCells);
            lifetime.Token.ThrowIfCancellationRequested();
        }

        private static float ResolveCellSize(IBoard board, IReadOnlyList<Position> cells)
        {
            for (var i = 1; i < cells.Count; i++)
            {
                var dx = Math.Abs(cells[i].x - cells[0].x);
                var dy = Math.Abs(cells[i].y - cells[0].y);
                var gridDist = Mathf.Sqrt(dx * dx + dy * dy);

                if (gridDist > 0.01f)
                {
                    var a = board.Cells[new Vector2Int(cells[0].x, cells[0].y)].WorldPosition;
                    var b = board.Cells[new Vector2Int(cells[i].x, cells[i].y)].WorldPosition;
                    return Vector2.Distance(a, b) / gridDist;
                }
            }

            return 1f;
        }
    }
}
