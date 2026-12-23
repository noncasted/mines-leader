using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class MineClusterTimeline
    {
        public readonly struct Target
        {
            public Target(IBoardCell cell, Position position, int ring, int triggerFrame)
            {
                Cell = cell;
                Position = position;
                Ring = ring;
                TriggerFrame = triggerFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int Ring { get; }
            public int TriggerFrame { get; }
        }

        public const int ShellImpactFrame = 8;
        public const int FramesPerRing = 4;
        public const int TailFrames = 8;

        public MineClusterTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.MineCluster payload)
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

            CenterGrid = ResolveCenter(cells);
            CellSize = ResolveCellSize(board, cells);

            var centerKey = new Vector2Int(CenterGrid.x, CenterGrid.y);
            CenterWorld = board.Cells.TryGetValue(centerKey, out var centerCell)
                ? centerCell.WorldPosition
                : board.GetSyncedCell(payload.TargetPlayer, cells[0]).WorldPosition;

            var lastTrigger = ShellImpactFrame;
            var unsorted = new List<Target>(cells.Count);

            foreach (var position in cells)
            {
                var ring = Math.Abs(position.x - CenterGrid.x) + Math.Abs(position.y - CenterGrid.y);
                var trigger = ShellImpactFrame + ring * FramesPerRing;
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                unsorted.Add(new Target(cell, position, ring, trigger));

                if (trigger > lastTrigger)
                    lastTrigger = trigger;
            }

            unsorted.Sort((a, b) => a.TriggerFrame != b.TriggerFrame
                ? a.TriggerFrame.CompareTo(b.TriggerFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _targets.AddRange(unsorted);

            End = lastTrigger + TailFrames;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.MineCluster _payload;
        private readonly List<Target> _targets = new();
        private readonly HashSet<Position> _applied = new();
        private int _next;

        public IReadOnlyList<Target> Targets => _targets;
        public Position CenterGrid { get; }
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

            while (_next < _targets.Count && _targets[_next].TriggerFrame <= frame)
            {
                var target = _targets[_next++];

                if (_applied.Add(target.Position))
                    _animator.EnsureTaken(_payload.TargetPlayer, target.Position);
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

        private static Position ResolveCenter(IReadOnlyList<Position> targets)
        {
            if (targets.Count == 1)
                return targets[0];

            var xCounts = new Dictionary<int, int>();
            var yCounts = new Dictionary<int, int>();

            foreach (var p in targets)
            {
                xCounts[p.x] = xCounts.TryGetValue(p.x, out var cx) ? cx + 1 : 1;
                yCounts[p.y] = yCounts.TryGetValue(p.y, out var cy) ? cy + 1 : 1;
            }

            return new Position(PickMode(xCounts), PickMode(yCounts));
        }

        private static int PickMode(Dictionary<int, int> counts)
        {
            var bestKey = 0;
            var bestCount = -1;

            foreach (var pair in counts)
            {
                if (pair.Value > bestCount || (pair.Value == bestCount && pair.Key < bestKey))
                {
                    bestKey = pair.Key;
                    bestCount = pair.Value;
                }
            }

            return bestKey;
        }

        private static float ResolveCellSize(IBoard board, IReadOnlyList<Position> targets)
        {
            for (var i = 1; i < targets.Count; i++)
            {
                var dx = Math.Abs(targets[i].x - targets[0].x);
                var dy = Math.Abs(targets[i].y - targets[0].y);
                var gridDist = Mathf.Sqrt(dx * dx + dy * dy);

                if (gridDist > 0.01f)
                {
                    var a = board.Cells[new Vector2Int(targets[0].x, targets[0].y)].WorldPosition;
                    var b = board.Cells[new Vector2Int(targets[i].x, targets[i].y)].WorldPosition;
                    return Vector2.Distance(a, b) / gridDist;
                }
            }

            return 1f;
        }
    }
}
