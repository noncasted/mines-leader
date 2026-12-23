using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class MinefieldScoutTimeline
    {
        public readonly struct Target
        {
            public Target(
                IBoardCell cell,
                Position position,
                bool isMine,
                bool opens,
                int minesAround,
                int triggerFrame)
            {
                Cell = cell;
                Position = position;
                IsMine = isMine;
                Opens = opens;
                MinesAround = minesAround;
                TriggerFrame = triggerFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public bool IsMine { get; }
            public bool Opens { get; }
            public int MinesAround { get; }
            public int TriggerFrame { get; }
        }

        public const float CellsPerFrame = 0.2f;
        public const float OverhangCells = 2.0f;
        public const int TailFrames = 12;

        public MinefieldScoutTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.MinefieldScout payload)
        {
            _animator = animator;
            _payload = payload;

            var flagged = new HashSet<Position>(payload.FlaggedCells);
            var opened = new Dictionary<Position, int>(payload.OpenedCells.Count);

            foreach (var cell in payload.OpenedCells)
                opened[cell.Position] = cell.MinesAround;

            var ordered = OrderTargets(payload.TargetCells, out var isVertical);
            IsVertical = isVertical;
            Direction = isVertical ? Vector2.up : Vector2.right;
            Angle = isVertical ? 90f : 0f;

            var cellSize = ResolveCellSize(board, ordered);
            CellSize = cellSize;

            if (ordered.Count == 0)
            {
                FlightFrames = 0;
                End = 0;
                return;
            }

            var firstPos = board.GetSyncedCell(payload.TargetPlayer, ordered[0]).WorldPosition;
            var lastPos = board.GetSyncedCell(payload.TargetPlayer, ordered[^1]).WorldPosition;
            StartPoint = firstPos - Direction * (OverhangCells * cellSize);
            EndPoint = lastPos + Direction * (OverhangCells * cellSize);

            var distance = Vector2.Distance(StartPoint, EndPoint);
            FlightFrames = Math.Max(1, (int)Math.Round(distance / (cellSize * CellsPerFrame)));

            var lastTrigger = 0;

            foreach (var position in ordered)
            {
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var projected = Vector2.Dot(cell.WorldPosition - StartPoint, Direction);
                var triggerFrame = Math.Clamp(
                    (int)Math.Round(projected / (cellSize * CellsPerFrame)),
                    0,
                    FlightFrames);
                var isMine = flagged.Contains(position);
                var minesAround = 0;
                var opens = !isMine && opened.TryGetValue(position, out minesAround);

                _targets.Add(new Target(cell, position, isMine, opens, minesAround, triggerFrame));
                _targetedPositions.Add(position);

                if (isMine)
                    MineCount++;
                else if (opens)
                    SafeCount++;

                if (triggerFrame > lastTrigger)
                    lastTrigger = triggerFrame;
            }

            End = Math.Max(FlightFrames, lastTrigger + TailFrames);
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.MinefieldScout _payload;
        private readonly List<Target> _targets = new();
        private readonly HashSet<Position> _targetedPositions = new();
        private int _next;

        public IReadOnlyList<Target> Targets => _targets;
        public bool IsVertical { get; }
        public Vector2 Direction { get; }
        public float Angle { get; }
        public float CellSize { get; }
        public Vector2 StartPoint { get; }
        public Vector2 EndPoint { get; }
        public int FlightFrames { get; }
        public int End { get; }
        public int MineCount { get; }
        public int SafeCount { get; }

        public Vector2 ShadowPosition(int frame)
        {
            if (FlightFrames <= 0)
                return StartPoint;

            var t = Math.Clamp((float)frame / FlightFrames, 0f, 1f);
            return Vector2.Lerp(StartPoint, EndPoint, t);
        }

        public Vector2 BirdPosition(int frame)
        {
            var t = FlightFrames <= 0 ? 0f : Math.Clamp((float)frame / FlightFrames, 0f, 1f);
            var basePos = ShadowPosition(frame);
            var perp = IsVertical ? Vector2.left : Vector2.up;
            var altitude = (0.58f - Mathf.Sin(t * Mathf.PI * 2f) * 0.2f) * CellSize;
            return basePos + perp * altitude;
        }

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

        private static List<Position> OrderTargets(IReadOnlyList<Position> targets, out bool isVertical)
        {
            var result = new List<Position>(targets);

            if (result.Count <= 1)
            {
                isVertical = false;
                return result;
            }

            var minX = result[0].x;
            var maxX = result[0].x;
            var minY = result[0].y;
            var maxY = result[0].y;

            for (var i = 1; i < result.Count; i++)
            {
                var p = result[i];
                if (p.x < minX) minX = p.x;
                if (p.x > maxX) maxX = p.x;
                if (p.y < minY) minY = p.y;
                if (p.y > maxY) maxY = p.y;
            }

            isVertical = maxY - minY > maxX - minX;

            if (isVertical)
                result.Sort((a, b) => a.y != b.y ? a.y.CompareTo(b.y) : a.x.CompareTo(b.x));
            else
                result.Sort((a, b) => a.x != b.x ? a.x.CompareTo(b.x) : a.y.CompareTo(b.y));

            return result;
        }

        private static float ResolveCellSize(IBoard board, IReadOnlyList<Position> ordered)
        {
            if (ordered.Count >= 2)
            {
                var a = board.Cells[new Vector2Int(ordered[0].x, ordered[0].y)].WorldPosition;
                var b = board.Cells[new Vector2Int(ordered[^1].x, ordered[^1].y)].WorldPosition;
                var gridSpan = Math.Max(Math.Abs(ordered[^1].x - ordered[0].x), Math.Abs(ordered[^1].y - ordered[0].y));

                if (gridSpan > 0)
                    return Vector2.Distance(a, b) / gridSpan;
            }

            return 1f;
        }
    }
}
