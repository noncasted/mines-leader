using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class PurgeTimeline
    {
        public readonly struct CleansedCell
        {
            public CleansedCell(IBoardCell cell, Position position, int triggerFrame)
            {
                Cell = cell;
                Position = position;
                TriggerFrame = triggerFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int TriggerFrame { get; }
        }

        public const int FramesPerRing = 2;
        public const int TailFrames = 10;

        public PurgeTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.Purge payload)
        {
            _animator = animator;
            _payload = payload;

            var affected = new List<IBoardCell>();

            foreach (var cell in board.Cells.Values)
            {
                if (cell.Effects.Active.Count > 0)
                    affected.Add(cell);
            }

            if (affected.Count == 0)
            {
                if (board.Cells.Count == 0)
                {
                    PulseScale = 1f;
                    End = 0;
                    return;
                }

                CenterWorld = ResolveBoundsCenter(board.Cells.Values, out _);
                PulseScale = 0.85f;
                End = 12;
                return;
            }

            CenterWorld = ResolveBoundsCenter(affected, out var span);
            var cellSize = ResolveCellSize(affected);
            PulseScale = Mathf.Clamp((span + cellSize) / (cellSize * 4f), 0.7f, 1.85f);

            var lastTrigger = 0;

            foreach (var cell in affected)
            {
                var pos = cell.BoardPosition.ToPosition();
                _positions.Add(pos);
                var dist = Vector2.Distance(cell.WorldPosition, CenterWorld) / Math.Max(0.01f, cellSize);
                var trigger = (int)Math.Round(dist * FramesPerRing);
                _cells.Add(new CleansedCell(cell, pos, trigger));

                if (trigger > lastTrigger)
                    lastTrigger = trigger;
            }

            _cells.Sort((a, b) => a.TriggerFrame != b.TriggerFrame
                ? a.TriggerFrame.CompareTo(b.TriggerFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));

            End = Math.Max(14, lastTrigger + TailFrames);
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.Purge _payload;
        private readonly List<Position> _positions = new();
        private readonly List<CleansedCell> _cells = new();

        public IReadOnlyList<Position> Positions => _positions;
        public IReadOnlyList<CleansedCell> Cells => _cells;
        public Vector2 CenterWorld { get; }
        public float PulseScale { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, _positions);
        }

        private static Vector2 ResolveBoundsCenter(IEnumerable<IBoardCell> cells, out float span)
        {
            var minX = float.MaxValue;
            var maxX = float.MinValue;
            var minY = float.MaxValue;
            var maxY = float.MinValue;

            foreach (var cell in cells)
            {
                var w = cell.WorldPosition;
                if (w.x < minX) minX = w.x;
                if (w.x > maxX) maxX = w.x;
                if (w.y < minY) minY = w.y;
                if (w.y > maxY) maxY = w.y;
            }

            span = Math.Max(maxX - minX, maxY - minY);
            return new Vector2((minX + maxX) * 0.5f, (minY + maxY) * 0.5f);
        }

        private static float ResolveCellSize(IReadOnlyList<IBoardCell> cells)
        {
            for (var i = 1; i < cells.Count; i++)
            {
                var dx = Math.Abs(cells[i].BoardPosition.x - cells[0].BoardPosition.x);
                var dy = Math.Abs(cells[i].BoardPosition.y - cells[0].BoardPosition.y);
                var gridDist = Mathf.Sqrt(dx * dx + dy * dy);

                if (gridDist > 0.01f)
                    return Vector2.Distance(cells[0].WorldPosition, cells[i].WorldPosition) / gridDist;
            }

            return 1f;
        }
    }
}
