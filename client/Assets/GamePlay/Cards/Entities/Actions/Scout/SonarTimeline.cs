using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class SonarTimeline
    {
        public readonly struct Mine
        {
            public Mine(IBoardCell cell, Position position, float clockwiseAngle, int triggerFrame)
            {
                Cell = cell;
                Position = position;
                ClockwiseAngle = clockwiseAngle;
                TriggerFrame = triggerFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public float ClockwiseAngle { get; }
            public int TriggerFrame { get; }
        }

        public const int SweepStartFrame = 5;
        public const int SweepFrames = 36;
        public const int FadeStartFrame = 42;
        public const int EndFrame = 50;

        public SonarTimeline(IBoard board, IBoardCellsAnimator animator, CardActionSnapshot.Sonar payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.FlaggedCells.Count == 0)
            {
                RadarScale = 1f;
                End = 0;
                return;
            }

            var cells = new List<(IBoardCell Cell, Position Position)>(payload.FlaggedCells.Count);
            var minX = float.MaxValue;
            var maxX = float.MinValue;
            var minY = float.MaxValue;
            var maxY = float.MinValue;

            foreach (var position in payload.FlaggedCells)
            {
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var world = cell.WorldPosition;

                if (world.x < minX) minX = world.x;
                if (world.x > maxX) maxX = world.x;
                if (world.y < minY) minY = world.y;
                if (world.y > maxY) maxY = world.y;

                cells.Add((cell, position));
            }

            CenterWorld = new Vector2((minX + maxX) * 0.5f, (minY + maxY) * 0.5f);

            var maxDist = 0f;
            var unsorted = new List<Mine>(cells.Count);

            foreach (var (cell, position) in cells)
            {
                var delta = cell.WorldPosition - CenterWorld;
                var dist = delta.magnitude;

                if (dist > maxDist)
                    maxDist = dist;

                // Clockwise angle from 12 o'clock (+Y) in [0, 2*pi).
                var angle = dist < 0.001f ? 0f : Mathf.Atan2(delta.x, delta.y);
                if (angle < 0f)
                    angle += Mathf.PI * 2f;

                var triggerFrame = SweepStartFrame + (int)Math.Round(angle / (Mathf.PI * 2f) * SweepFrames);
                unsorted.Add(new Mine(cell, position, angle, triggerFrame));
            }

            unsorted.Sort((a, b) => a.TriggerFrame != b.TriggerFrame
                ? a.TriggerFrame.CompareTo(b.TriggerFrame)
                : a.ClockwiseAngle.CompareTo(b.ClockwiseAngle));
            _mines.AddRange(unsorted);

            // Grid sprite covers radius ~3.67 cells at scale 1.0 (44 px / 12 PPU).
            var desiredRadius = maxDist + 1.25f;
            RadarScale = Mathf.Clamp(desiredRadius / 3.67f, 0.72f, 1.35f);
            End = EndFrame;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.Sonar _payload;
        private readonly List<Mine> _mines = new();
        private int _next;

        public IReadOnlyList<Mine> Mines => _mines;
        public Vector2 CenterWorld { get; }
        public float RadarScale { get; }
        public int End { get; }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            while (_next < _mines.Count && _mines[_next].TriggerFrame <= frame)
            {
                var mine = _mines[_next++];
                _animator.FlagCell(_payload.TargetPlayer, mine.Position);
            }
        }

        public async UniTask Finish(IReadOnlyLifetime lifetime)
        {
            Advance(lifetime, End);
            await _animator.OpenCells(lifetime, _payload.TargetPlayer, _payload.UpdatedFreeCells);
            lifetime.Token.ThrowIfCancellationRequested();
        }
    }
}
