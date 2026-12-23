using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class ChaosDiamondTimeline
    {
        public readonly struct Target
        {
            public Target(
                IBoardCell cell,
                Position position,
                int ring,
                bool isMine,
                bool opens,
                int minesAround,
                int triggerFrame)
            {
                Cell = cell;
                Position = position;
                Ring = ring;
                IsMine = isMine;
                Opens = opens;
                MinesAround = minesAround;
                TriggerFrame = triggerFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int Ring { get; }
            public bool IsMine { get; }
            public bool Opens { get; }
            public int MinesAround { get; }
            public int TriggerFrame { get; }
        }

        public const int PulseStartFrame = 2;
        public const int FramesPerRing = 3;
        public const int TailFrames = 10;

        public ChaosDiamondTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.ChaosDiamond payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.TargetCells.Count == 0)
            {
                CellSize = 1f;
                MaxScale = 1f;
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
            var minWx = float.MaxValue;
            var maxWx = float.MinValue;
            var minWy = float.MaxValue;
            var maxWy = float.MinValue;

            foreach (var p in payload.TargetCells)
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
            CellSize = ResolveCellSize(board, payload.TargetCells);

            var unsorted = new List<Target>(payload.TargetCells.Count);
            var maxRing = 0;
            var lastTrigger = PulseStartFrame;

            foreach (var position in payload.TargetCells)
            {
                var ring = (int)Math.Round(Math.Abs(position.x - cx) + Math.Abs(position.y - cy));

                if (ring > maxRing)
                    maxRing = ring;

                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var trigger = PulseStartFrame + ring * FramesPerRing;
                var isMine = flagged.Contains(position);
                var minesAround = 0;
                var opens = !isMine && opened.TryGetValue(position, out minesAround);

                unsorted.Add(new Target(cell, position, ring, isMine, opens, minesAround, trigger));
                _targetedPositions.Add(position);

                if (trigger > lastTrigger)
                    lastTrigger = trigger;
            }

            unsorted.Sort((a, b) => a.TriggerFrame != b.TriggerFrame
                ? a.TriggerFrame.CompareTo(b.TriggerFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _targets.AddRange(unsorted);

            PulseFrames = Math.Max(8, (maxRing + 1) * FramesPerRing + 3);
            var maxWorldRadius = (maxRing + 0.8f) * CellSize;
            MaxScale = Mathf.Clamp(maxWorldRadius / (44f / 12f), 0.35f, 1.85f);
            End = Math.Max(PulseStartFrame + PulseFrames, lastTrigger + TailFrames);
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.ChaosDiamond _payload;
        private readonly List<Target> _targets = new();
        private readonly HashSet<Position> _targetedPositions = new();
        private int _next;

        public IReadOnlyList<Target> Targets => _targets;
        public Vector2 CenterWorld { get; }
        public float CellSize { get; }
        public float MaxScale { get; }
        public int PulseFrames { get; }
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
