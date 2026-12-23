using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class OpponentFlagEraseTimeline
    {
        public readonly struct BurnTarget
        {
            public BurnTarget(IBoardCell cell, Position position, int startFrame, int unflagFrame)
            {
                Cell = cell;
                Position = position;
                StartFrame = startFrame;
                UnflagFrame = unflagFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int StartFrame { get; }
            public int UnflagFrame { get; }
        }

        public const int StaggerFrames = 2;
        public const int UnflagOffset = 4;
        public const int BurnDuration = 14;

        public OpponentFlagEraseTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.OpponentFlagErase payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.UnflaggedCells.Count == 0 && payload.TargetCells.Count == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            IReadOnlyList<Position> sizeSource = payload.TargetCells.Count > 0 ? payload.TargetCells : payload.UnflaggedCells;
            CellSize = ResolveCellSize(board, sizeSource);

            if (payload.UnflaggedCells.Count == 0)
            {
                var minX = float.MaxValue;
                var maxX = float.MinValue;
                var minY = float.MaxValue;
                var maxY = float.MinValue;

                foreach (var position in payload.TargetCells)
                {
                    var w = board.GetSyncedCell(payload.TargetPlayer, position).WorldPosition;
                    if (w.x < minX) minX = w.x;
                    if (w.x > maxX) maxX = w.x;
                    if (w.y < minY) minY = w.y;
                    if (w.y > maxY) maxY = w.y;
                }

                FallbackCenterWorld = new Vector2((minX + maxX) * 0.5f, (minY + maxY) * 0.5f);
                HasFallbackBurst = true;
                End = 12;
                return;
            }

            var ordered = new List<Position>(payload.UnflaggedCells);
            ordered.Sort((a, b) => a.x != b.x ? a.x.CompareTo(b.x) : b.y.CompareTo(a.y));

            var lastStart = 0;

            for (var i = 0; i < ordered.Count; i++)
            {
                var position = ordered[i];
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var startFrame = i * StaggerFrames;
                _targets.Add(new BurnTarget(cell, position, startFrame, startFrame + UnflagOffset));
                lastStart = startFrame;
            }

            End = lastStart + BurnDuration;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.OpponentFlagErase _payload;
        private readonly List<BurnTarget> _targets = new();
        private int _next;

        public IReadOnlyList<BurnTarget> Targets => _targets;
        public Vector2 FallbackCenterWorld { get; }
        public bool HasFallbackBurst { get; }
        public float CellSize { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, _payload.TargetCells);
        }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            while (_next < _targets.Count && _targets[_next].UnflagFrame <= frame)
            {
                var target = _targets[_next++];
                _animator.UnflagCell(_payload.TargetPlayer, target.Position);
            }
        }

        public async UniTask Finish(IReadOnlyLifetime lifetime)
        {
            Advance(lifetime, End);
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
