using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class BlackoutTimeline
    {
        public readonly struct SwarmCell
        {
            public SwarmCell(
                IBoardCell cell,
                Position position,
                Vector2 spawnWorld,
                float swirlSign,
                int startFrame,
                int applyFrame)
            {
                Cell = cell;
                Position = position;
                SpawnWorld = spawnWorld;
                SwirlSign = swirlSign;
                StartFrame = startFrame;
                ApplyFrame = applyFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public Vector2 SpawnWorld { get; }
            public float SwirlSign { get; }
            public int StartFrame { get; }
            public int ApplyFrame { get; }
        }

        public const int TravelFrames = 7;
        public const int TailFrames = 10;

        public BlackoutTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.Blackout payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.AffectedCells == null || payload.AffectedCells.Count == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            var minWx = float.MaxValue;
            var maxWx = float.MinValue;
            var minWy = float.MaxValue;
            var maxWy = float.MinValue;

            foreach (var position in payload.AffectedCells)
            {
                var w = board.GetSyncedCell(payload.TargetPlayer, position).WorldPosition;
                if (w.x < minWx) minWx = w.x;
                if (w.x > maxWx) maxWx = w.x;
                if (w.y < minWy) minWy = w.y;
                if (w.y > maxWy) maxWy = w.y;
            }

            CenterWorld = new Vector2((minWx + maxWx) * 0.5f, (minWy + maxWy) * 0.5f);
            CellSize = ResolveCellSize(board, payload.AffectedCells);

            var unsorted = new List<SwarmCell>(payload.AffectedCells.Count);
            var lastApply = 0;

            for (var i = 0; i < payload.AffectedCells.Count; i++)
            {
                var position = payload.AffectedCells[i];
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var delta = cell.WorldPosition - CenterWorld;
                var angle = delta.sqrMagnitude > 0.0001f
                    ? Mathf.Atan2(delta.y, delta.x)
                    : (i * 1.15f);
                var spawn = cell.WorldPosition + new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * (CellSize * 2.1f);
                var swirlSign = (i % 2 == 0) ? 1f : -1f;
                var startFrame = (i % 6) * 2;
                var applyFrame = startFrame + TravelFrames;
                unsorted.Add(new SwarmCell(cell, position, spawn, swirlSign, startFrame, applyFrame));

                if (applyFrame > lastApply)
                    lastApply = applyFrame;
            }

            unsorted.Sort((a, b) => a.ApplyFrame != b.ApplyFrame
                ? a.ApplyFrame.CompareTo(b.ApplyFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _cells.AddRange(unsorted);

            End = lastApply + TailFrames;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.Blackout _payload;
        private readonly List<SwarmCell> _cells = new();
        private int _next;

        public IReadOnlyList<SwarmCell> Cells => _cells;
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
                _animator.AddEffect(_payload.EffectId, CellEffectType.Blackout, _payload.TargetPlayer, item.Position);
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
