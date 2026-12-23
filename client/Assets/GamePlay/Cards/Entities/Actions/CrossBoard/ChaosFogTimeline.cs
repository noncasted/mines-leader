using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class ChaosFogTimeline
    {
        public readonly struct BreachCell
        {
            public BreachCell(IBoardCell cell, Position position, int startFrame, int applyFrame)
            {
                Cell = cell;
                Position = position;
                StartFrame = startFrame;
                ApplyFrame = applyFrame;
            }

            public IBoardCell Cell { get; }
            public Position Position { get; }
            public int StartFrame { get; }
            public int ApplyFrame { get; }
        }

        public const int ApplyOffset = 2;
        public const int BreachDuration = 12;

        public ChaosFogTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.ChaosFog payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.AffectedCells == null || payload.AffectedCells.Length == 0)
            {
                End = 0;
                return;
            }

            var unsorted = new List<BreachCell>(payload.AffectedCells.Length);
            var lastStart = 0;

            foreach (var position in payload.AffectedCells)
            {
                // Deterministic pseudo-random stagger so chaos breaches erupt irregularly.
                var slot = Math.Abs(position.x * 5 + position.y * 3) % 7;
                var startFrame = slot * 2;
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                unsorted.Add(new BreachCell(cell, position, startFrame, startFrame + ApplyOffset));

                if (startFrame > lastStart)
                    lastStart = startFrame;
            }

            unsorted.Sort((a, b) => a.ApplyFrame != b.ApplyFrame
                ? a.ApplyFrame.CompareTo(b.ApplyFrame)
                : (a.Position.x != b.Position.x ? a.Position.x.CompareTo(b.Position.x) : a.Position.y.CompareTo(b.Position.y)));
            _cells.AddRange(unsorted);

            End = lastStart + BreachDuration;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.ChaosFog _payload;
        private readonly List<BreachCell> _cells = new();
        private int _next;

        public IReadOnlyList<BreachCell> Cells => _cells;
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
                _animator.AddEffect(_payload.EffectId, CellEffectType.Smoke, _payload.TargetPlayer, item.Position);
            }
        }

        public void Finish(IReadOnlyLifetime lifetime)
        {
            Advance(lifetime, End);
        }
    }
}
