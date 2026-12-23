using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class FortuneCookieTimeline
    {
        public readonly struct PillarMine
        {
            public PillarMine(IBoardCell cell, Position position, int startFrame, int applyFrame)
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

        public const int StaggerFrames = 3;
        public const int ApplyOffset = 3;
        public const int PillarDuration = 14;

        public FortuneCookieTimeline(
            IBoard board,
            IBoardCellsAnimator animator,
            CardActionSnapshot.FortuneCookie payload)
        {
            _animator = animator;
            _payload = payload;

            if (payload.AffectedCells == null || payload.AffectedCells.Length == 0)
            {
                CellSize = 1f;
                End = 0;
                return;
            }

            CellSize = ResolveCellSize(board, payload.AffectedCells);
            var ordered = new List<Position>(payload.AffectedCells);
            ordered.Sort((a, b) => a.x != b.x ? a.x.CompareTo(b.x) : b.y.CompareTo(a.y));

            var lastStart = 0;

            for (var i = 0; i < ordered.Count; i++)
            {
                var position = ordered[i];
                var cell = board.GetSyncedCell(payload.TargetPlayer, position);
                var startFrame = i * StaggerFrames;
                _mines.Add(new PillarMine(cell, position, startFrame, startFrame + ApplyOffset));
                lastStart = startFrame;
            }

            End = lastStart + PillarDuration;
        }

        private readonly IBoardCellsAnimator _animator;
        private readonly CardActionSnapshot.FortuneCookie _payload;
        private readonly List<PillarMine> _mines = new();
        private int _next;

        public IReadOnlyList<PillarMine> Mines => _mines;
        public float CellSize { get; }
        public int End { get; }

        public UniTask Select(IReadOnlyLifetime lifetime)
        {
            return _animator.ShowTargets(lifetime, _payload.TargetPlayer, _payload.TargetCells);
        }

        public void Advance(IReadOnlyLifetime lifetime, int frame)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            while (_next < _mines.Count && _mines[_next].ApplyFrame <= frame)
            {
                var item = _mines[_next++];
                _animator.AddEffect(_payload.EffectId, CellEffectType.MineHighlight, _payload.TargetPlayer, item.Position);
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
