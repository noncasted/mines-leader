using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class ExcavatorTimeline
    {
        public readonly struct Target
        {
            public required IBoardCell Cell { get; init; }
            public required Position Position { get; init; }
            public required int Ring { get; init; }
            public required bool IsCenter { get; init; }
            public required bool IsMine { get; init; }
            public required bool Opens { get; init; }
            public required int MinesAround { get; init; }
            public required int TriggerFrame { get; init; }
        }

        public readonly struct Arm
        {
            public Arm(Vector2 direction, int reach)
            {
                Direction = direction;
                Reach = reach;
            }

            public Vector2 Direction { get; }
            public int Reach { get; }
        }

        public const int DrillImpactFrame = 8;
        public const int DrillRetractStart = 15;
        public const int DrillEndFrame = 21;
        public const int DebrisStartFrame = 6;
        public const int FramesPerRing = 6;
        public const int TailFrames = 10;

        public ExcavatorTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.Excavator payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.TargetCells.Count == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            var flagged = new HashSet<Position>(payload.FlaggedCells);
            var opened = new Dictionary<Position, int>(payload.OpenedCells.Count);

            foreach (var cell in payload.OpenedCells)
                opened[cell.Position] = cell.MinesAround;

            var centerGrid = ResolveCenter(payload.TargetCells);
            CenterGrid = centerGrid;
            CellSize = ResolveCellSize(board, payload.TargetCells);

            var centerKey = new Vector2Int(centerGrid.x, centerGrid.y);
            CenterWorld = board.Cells.TryGetValue(centerKey, out var centerCell)
                ? centerCell.WorldPosition
                : board.GetSyncedCell(payload.TargetPlayer, payload.TargetCells[0]).WorldPosition;

            var leftReach = 0;
            var rightReach = 0;
            var upReach = 0;
            var downReach = 0;
            var lastTrigger = DrillImpactFrame;

            var unsorted = new List<Target>(payload.TargetCells.Count);

            foreach (var position in payload.TargetCells)
            {
                var dx = position.x - centerGrid.x;
                var dy = position.y - centerGrid.y;
                var ring = Math.Abs(dx) + Math.Abs(dy);

                if (dx < 0 && -dx > leftReach) leftReach = -dx;
                if (dx > 0 && dx > rightReach) rightReach = dx;
                if (dy > 0 && dy > upReach) upReach = dy;
                if (dy < 0 && -dy > downReach) downReach = -dy;

                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var triggerFrame = DrillImpactFrame + ring * FramesPerRing;
                var isMine = flagged.Contains(position);
                var minesAround = 0;
                var opens = !isMine && opened.TryGetValue(position, out minesAround);
                var isCenter = ring == 0;

                unsorted.Add(new Target
                {
                    Cell = cell,
                    Position = position,
                    Ring = ring,
                    IsCenter = isCenter,
                    IsMine = isMine,
                    Opens = opens,
                    MinesAround = minesAround,
                    TriggerFrame = triggerFrame
                });
                _targetedPositions.Add(position);

                if (isMine)
                    MineCount++;
                else if (opens && !isCenter)
                    ArmSafeCount++;

                if (triggerFrame > lastTrigger)
                    lastTrigger = triggerFrame;
            }

            unsorted.Sort((a, b) => a.TriggerFrame != b.TriggerFrame
                ? a.TriggerFrame.CompareTo(b.TriggerFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _targets.AddRange(unsorted);

            if (leftReach > 0) _arms.Add(new Arm(Vector2.left, leftReach));
            if (rightReach > 0) _arms.Add(new Arm(Vector2.right, rightReach));
            if (upReach > 0) _arms.Add(new Arm(Vector2.up, upReach));
            if (downReach > 0) _arms.Add(new Arm(Vector2.down, downReach));

            MaxReach = Math.Max(Math.Max(leftReach, rightReach), Math.Max(upReach, downReach));
            End = Math.Max(DrillEndFrame, lastTrigger + TailFrames);
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.Excavator _payload;
        private readonly List<Target> _targets = new();
        private readonly List<Arm> _arms = new();
        private readonly HashSet<Position> _targetedPositions = new();
        private int _next;

        public IReadOnlyList<Target> Targets => _targets;
        public IReadOnlyList<Arm> Arms => _arms;
        public Position CenterGrid { get; }
        public Vector2 CenterWorld { get; }
        public float CellSize { get; }
        public int MaxReach { get; }
        public int MineCount { get; }
        public int ArmSafeCount { get; }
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

                if (target.IsMine)
                    _animator.FlagCell(_payload.TargetPlayer, target.Position);
                else if (target.Opens)
                    target.Cell.EnsureFree(animate: true).OnMinesUpdated(target.MinesAround);
            }
        }

        public async UniTask Reveal(IReadOnlyLifetime lifetime)
        {
            lifetime.Token.ThrowIfCancellationRequested();
            var player = _payload.TargetPlayer;

            foreach (var position in _payload.FlaggedCells)
            {
                if (_targetedPositions.Contains(position) == false)
                    _animator.FlagCell(player, position);
            }

            await _animator.ShowCascade(lifetime, player, _payload.TargetCells, _payload.OpenedCells);
            await _animator.OpenCells(lifetime, player, _payload.UpdatedFreeCells);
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
                CollectionsMarshal.GetValueRefOrAddDefault(xCounts, p.x, out _)++;
                CollectionsMarshal.GetValueRefOrAddDefault(yCounts, p.y, out _)++;
            }

            var bestX = PickMode(xCounts);
            var bestY = PickMode(yCounts);
            return new Position(bestX, bestY);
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
