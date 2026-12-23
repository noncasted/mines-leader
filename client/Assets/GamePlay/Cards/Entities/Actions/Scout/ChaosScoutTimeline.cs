using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class ChaosScoutTimeline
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

        public const int RollStartFrame = 2;
        public const int FramesPerStep = 3;
        public const int TailFrames = 10;

        public ChaosScoutTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.ChaosScout payload)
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

            var minX = int.MaxValue;
            var maxX = int.MinValue;
            var minY = int.MaxValue;
            var maxY = int.MinValue;

            foreach (var p in payload.TargetCells)
            {
                if (p.x < minX) minX = p.x;
                if (p.x > maxX) maxX = p.x;
                if (p.y < minY) minY = p.y;
                if (p.y > maxY) maxY = p.y;
            }

            IsVertical = (maxY - minY) > (maxX - minX);
            CellSize = ResolveCellSize(board, payload.TargetCells);

            var ordered = new List<Position>(payload.TargetCells);
            ordered.Sort((a, b) => IsVertical
                ? (a.y != b.y ? a.y.CompareTo(b.y) : a.x.CompareTo(b.x))
                : (a.x != b.x ? a.x.CompareTo(b.x) : a.y.CompareTo(b.y)));

            var firstCell = board.GetSyncedCell(payload.TargetPlayer, ordered[0]);
            var lastCell = board.GetSyncedCell(payload.TargetPlayer, ordered[ordered.Count - 1]);
            var axisDir = IsVertical ? Vector2.up : Vector2.right;

            StartWorld = firstCell.WorldPosition - axisDir * (CellSize * 0.75f);
            EndWorld = lastCell.WorldPosition + axisDir * (CellSize * 0.75f);

            var gridSpan = IsVertical ? (maxY - minY) : (maxX - minX);
            RollFrames = Math.Max(8, (gridSpan + 2) * FramesPerStep);
            var totalDist = Math.Max(0.001f, Vector2.Distance(StartWorld, EndWorld));

            foreach (var position in ordered)
            {
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var along = Vector2.Dot(cell.WorldPosition - StartWorld, axisDir);
                var fraction = Mathf.Clamp01(along / totalDist);
                var trigger = RollStartFrame + (int)Math.Round(fraction * RollFrames);
                var isMine = flagged.Contains(position);
                var minesAround = 0;
                var opens = !isMine && opened.TryGetValue(position, out minesAround);

                _targets.Add(new Target(cell, position, isMine, opens, minesAround, trigger));
                _targetedPositions.Add(position);
            }

            End = RollStartFrame + RollFrames + TailFrames;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.ChaosScout _payload;
        private readonly List<Target> _targets = new();
        private readonly HashSet<Position> _targetedPositions = new();
        private int _next;

        public IReadOnlyList<Target> Targets => _targets;
        public bool IsVertical { get; }
        public Vector2 StartWorld { get; }
        public Vector2 EndWorld { get; }
        public float CellSize { get; }
        public int RollFrames { get; }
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
            Advance(lifetime, End);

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
