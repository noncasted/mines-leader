using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public sealed class BloodhoundTimeline
    {
        public BloodhoundTimeline(IBoard board, CardActionSnapshot.Bloodhound payload)
        {
            _payload = payload;
            var targets = payload.TargetCells;
            var min = targets[0].ToVector();
            var max = min;

            foreach (var target in targets)
            {
                min = Vector2Int.Min(min, target.ToVector());
                max = Vector2Int.Max(max, target.ToVector());
            }

            var center = (Vector2)(min + max) * 0.5f;
            var reveal = new Dictionary<Position, int>();
            var mines = new HashSet<Position>(payload.ExplodedCells);

            foreach (var target in targets)
            {
                var (strike, delay) = targets.Count == 1 ? (0, 0) : Timing(target.ToVector() - center);
                _targets.Add((Resolve(target), strike));
                reveal.Add(target, mines.Contains(target) ? 0 : delay);
            }

            // Flakes can overlap a neighbour. Composite tile faces from top to bottom and left to right.
            _targets.Sort((a, b) => {
                var left = a.Cell.BoardPosition;
                var right = b.Cell.BoardPosition;
                return left.y == right.y ? left.x.CompareTo(right.x) : right.y.CompareTo(left.y);
            });

            foreach (var mine in payload.ExplodedCells)
                _mines.Add(Resolve(mine));

            // UpdatedFreeCells includes the opened area. Only existing neighbours get a count cue.
            var opened = new HashSet<Position>();

            foreach (var cell in payload.OpenedCells)
            {
                var pos = cell.Position;
                if (opened.Add(pos) && reveal.TryGetValue(pos, out var delay))
                    _opened.Add((Resolve(pos), Detonation + delay, cell.MinesAround));
            }

            foreach (var cell in payload.UpdatedFreeCells)
            {
                if (opened.Contains(cell.Position) == false)
                    _changes.Add((Resolve(cell.Position), cell.MinesAround));
            }

            IBoardCell Resolve(Position position) => board.GetSyncedCell(payload.TargetPlayer, position);
        }

        public const int Detonation = 17;
        public const int CountStart = Detonation + 5;
        public const int CascadeStart = Detonation + 6;
        public const int FrameCount = 38;

        private readonly CardActionSnapshot.Bloodhound _payload;

        private readonly List<(IBoardCell Cell, int Strike)> _targets = new();
        private readonly List<IBoardCell> _mines = new();
        private readonly List<(IBoardCell Cell, int Frame, int Count)> _opened = new();
        private readonly List<(IBoardCell Cell, int Count)> _changes = new();
        private int _previous = -1;

        public IReadOnlyList<(IBoardCell Cell, int Strike)> Targets => _targets;
        public IReadOnlyList<IBoardCell> Mines => _mines;
        public IReadOnlyList<(IBoardCell Cell, int Frame, int Count)> Opened => _opened;
        public IReadOnlyList<(IBoardCell Cell, int Count)> Changes => _changes;

        public void Advance(IReadOnlyLifetime lifetime, int frame, Action explode)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            // Traverse crossed beats so slow frames cannot skip or repeat a detonation or a reveal.
            for (var beat = Mathf.Max(_previous + 1, Detonation); beat <= Mathf.Min(frame, CountStart); beat++)
            {
                if (beat == Detonation)
                {
                    foreach (var mine in _mines)
                        explode();
                }

                foreach (var cell in _opened)
                {
                    if (cell.Frame == beat)
                        cell.Cell.EnsureFree(animate: false).OnMinesUpdated(cell.Count);
                }

                if (beat == CountStart)
                {
                    foreach (var change in _changes)
                        change.Cell.EnsureFree(animate: false).OnMinesUpdated(change.Count);
                }
            }

            _previous = frame;
        }

        public async UniTask RevealCascade(IReadOnlyLifetime lifetime, IBoardCellsAnimator animator)
        {
            var player = _payload.TargetPlayer;
            var cells = await animator.ShowCascade(lifetime, player, _payload.TargetCells, _payload.OpenedCells);

            if (cells.Count > 0)
                await animator.OpenCells(lifetime, player, cells);
        }

        // Project any footprint onto the five strokes of the study, independently of hidden contents.
        private static (int Strike, int Delay) Timing(Vector2 offset)
        {
            if (Mathf.Abs(offset.x) < 1 && Mathf.Abs(offset.y) < 1)
                return (5, 1);

            if (Mathf.Abs(offset.x) > Mathf.Abs(offset.y))
                return offset.x < 0 ? (0, 2) : (8, 2);

            return offset.y < 0 ? (3, 3) : (11, 0);
        }
    }
}
