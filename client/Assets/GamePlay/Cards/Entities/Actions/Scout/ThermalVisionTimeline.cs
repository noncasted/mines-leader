using System;
using System.Collections.Generic;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class ThermalVisionTimeline
    {
        public readonly struct Mine
        {
            public Mine(IBoardCell cell, Position position, int triggerFrame)
            {
                Cell = cell;
                Position = position;
                TriggerFrame = triggerFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int TriggerFrame { get; }
        }

        public const int SweepStartFrame = 3;
        public const int SweepFrames = 18;
        public const int TailFrames = 12;

        public ThermalVisionTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.ThermalVision payload)
        {
            _animator = animator;
            _payload = payload;

            IReadOnlyList<Position> boundsSource = payload.TargetCells.Count > 0
                ? payload.TargetCells
                : payload.AffectedCells;

            if (boundsSource.Count == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            var minX = float.MaxValue;
            var maxX = float.MinValue;
            var minY = float.MaxValue;
            var maxY = float.MinValue;

            foreach (var position in boundsSource)
            {
                var world = board.GetSyncedCell(payload.TargetPlayer, position).WorldPosition;
                if (world.x < minX) minX = world.x;
                if (world.x > maxX) maxX = world.x;
                if (world.y < minY) minY = world.y;
                if (world.y > maxY) maxY = world.y;
            }

            CellSize = ResolveCellSize(board, boundsSource);
            CenterX = (minX + maxX) * 0.5f;
            TopY = maxY + CellSize * 0.6f;
            BottomY = minY - CellSize * 0.6f;
            BeamWidthWorld = Math.Max(CellSize * 2f, (maxX - minX) + CellSize * 1.4f);

            var spanY = Math.Max(0.001f, TopY - BottomY);
            var mines = new List<Mine>(payload.AffectedCells.Length);

            foreach (var position in payload.AffectedCells)
            {
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var fraction = Mathf.Clamp01((TopY - cell.WorldPosition.y) / spanY);
                var triggerFrame = SweepStartFrame + (int)Math.Round(fraction * SweepFrames);
                mines.Add(new Mine(cell, position, triggerFrame));
            }

            mines.Sort((a, b) => a.TriggerFrame != b.TriggerFrame
                ? a.TriggerFrame.CompareTo(b.TriggerFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _mines.AddRange(mines);

            End = SweepStartFrame + SweepFrames + TailFrames;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.ThermalVision _payload;
        private readonly List<Mine> _mines = new();
        private int _next;

        public IReadOnlyList<Mine> Mines => _mines;
        public float CenterX { get; }
        public float TopY { get; }
        public float BottomY { get; }
        public float BeamWidthWorld { get; }
        public float CellSize { get; }
        public int End { get; }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            while (_next < _mines.Count && _mines[_next].TriggerFrame <= frame)
            {
                var mine = _mines[_next++];
                _animator.AddEffect(_payload.EffectId, CellEffectType.MineHighlight, _payload.TargetPlayer, mine.Position);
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
