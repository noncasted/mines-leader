using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class FrostTimeline
    {
        public readonly struct IceCell
        {
            public IceCell(IBoardCell cell, Position position, int ring, int startFrame, int applyFrame)
            {
                Cell = cell;
                Position = position;
                Ring = ring;
                StartFrame = startFrame;
                ApplyFrame = applyFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int Ring { get; }
            public int StartFrame { get; }
            public int ApplyFrame { get; }
        }

        public const int FramesPerRing = 3;
        public const int ApplyOffset = 2;
        public const int TailFrames = 12;

        public FrostTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.Frost payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.AffectedCells.Length == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            var minX = int.MaxValue;
            var maxX = int.MinValue;
            var minY = int.MaxValue;
            var maxY = int.MinValue;
            var minWx = float.MaxValue;
            var maxWx = float.MinValue;
            var minWy = float.MaxValue;
            var maxWy = float.MinValue;

            foreach (var p in payload.AffectedCells)
            {
                if (p.x < minX) minX = p.x;
                if (p.x > maxX) maxX = p.x;
                if (p.y < minY) minY = p.y;
                if (p.y > maxY) maxY = p.y;

                var w = board.GetSyncedCell(payload.TargetPlayer, p).WorldPosition;
                if (w.x < minWx) minWx = w.x;
                if (w.x > maxWx) maxWx = w.x;
                if (w.y < minWy) minWy = w.y;
                if (w.y > maxWy) maxWy = w.y;
            }

            var cx = (minX + maxX) * 0.5f;
            var cy = (minY + maxY) * 0.5f;
            CenterWorld = new Vector2((minWx + maxWx) * 0.5f, (minWy + maxWy) * 0.5f);
            CellSize = ResolveCellSize(board, payload.AffectedCells);

            var unsorted = new List<IceCell>(payload.AffectedCells.Length);
            var lastStart = 0;

            foreach (var position in payload.AffectedCells)
            {
                var ring = (int)Math.Round(Math.Abs(position.x - cx) + Math.Abs(position.y - cy));
                var startFrame = ring * FramesPerRing;
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                unsorted.Add(new IceCell(cell, position, ring, startFrame, startFrame + ApplyOffset));

                if (startFrame > lastStart)
                    lastStart = startFrame;
            }

            unsorted.Sort((a, b) => a.ApplyFrame != b.ApplyFrame
                ? a.ApplyFrame.CompareTo(b.ApplyFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _cells.AddRange(unsorted);

            End = Math.Max(14, lastStart + TailFrames);
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.Frost _payload;
        private readonly List<IceCell> _cells = new();
        private int _next;

        public IReadOnlyList<IceCell> Cells => _cells;
        public Vector2 CenterWorld { get; }
        public float CellSize { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, _payload.TargetCells);
        }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            while (_next < _cells.Count && _cells[_next].ApplyFrame <= frame)
            {
                var item = _cells[_next++];
                _animator.AddEffect(_payload.EffectId, CellEffectType.Frost, _payload.TargetPlayer, item.Position);
            }
        }

        public void Finish(IReadOnlyLifetime lifetime)
        {
            Advance(lifetime, End);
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
