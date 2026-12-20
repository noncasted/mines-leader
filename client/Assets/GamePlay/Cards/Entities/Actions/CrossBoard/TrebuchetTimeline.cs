using System;
using System.Collections.Generic;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    // Frame numbers are relative to the impact. The ring depends only on the visible footprint.
    public sealed class TrebuchetTimeline
    {
        public TrebuchetTimeline(IReadOnlyList<Position> cells)
        {
            var min = cells[0].ToVector();
            var max = min;

            foreach (var cell in cells)
            {
                min = Vector2Int.Min(min, cell.ToVector());
                max = Vector2Int.Max(max, cell.ToVector());
            }

            Center = (Vector2)(min + max) * 0.5f;
            _inner = new bool[cells.Count];
            var nearest = float.MaxValue;
            var farthest = 0f;

            foreach (var cell in cells)
            {
                var distance = Distance(cell);
                nearest = Mathf.Min(nearest, distance);
                farthest = Mathf.Max(farthest, distance);
            }

            for (var i = 0; i < cells.Count; i++)
                _inner[i] = Distance(cells[i]) <= (nearest + farthest) * 0.5f;
        }

        public const int RimStart = 13;
        public const int CountStart = 15;
        private const int InnerStart = 6;
        private const int OuterStart = 8;
        private const int ClosedFrame = 3;

        private readonly bool[] _inner;
        private int _previous = -1;

        public Vector2 Center { get; }

        public int SinkAge(int index, int frame) => frame - (_inner[index] ? InnerStart : OuterStart);

        public void Advance(int frame, Action<int> close)
        {
            // Preserve the order of both waves even if a slow frame crossed both thresholds.
            CloseWave(InnerStart + ClosedFrame, true);
            CloseWave(OuterStart + ClosedFrame, false);
            _previous = frame;

            void CloseWave(int threshold, bool inner)
            {
                if (_previous >= threshold || frame < threshold)
                    return;

                for (var i = 0; i < _inner.Length; i++)
                {
                    if (_inner[i] == inner)
                        close(i);
                }
            }
        }

        private float Distance(Position cell) => Mathf.Abs(cell.x - Center.x) + Mathf.Abs(cell.y - Center.y);
    }
}
