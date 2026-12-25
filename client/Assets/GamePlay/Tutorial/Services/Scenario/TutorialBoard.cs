using System;
using System.Collections.Generic;
using System.Linq;
using Shared;

namespace GamePlay.Tutorial
{
    internal sealed class TutorialBoard
    {
        public TutorialBoard(Guid playerId, CardConfigOptions configs)
        {
            PlayerId = playerId;
            Configs = configs;
        }

        private static readonly HashSet<Position> _reservedMines = new()
        {
            TutorialOptions.Mine,
            TutorialOptions.Bloodhound,
            new Position(11, 10),
            TutorialOptions.ZipZap,
            new Position(4, 13),
            new Position(3, 13)
        };

        private readonly HashSet<Position> _mines = new(TutorialOptions.Mines);
        private readonly HashSet<Position> _open = new();

        public Guid PlayerId { get; }
        public CardConfigOptions Configs { get; }
        public int Mines => _mines.Count;

        public bool IsSafe(Position position) => IsTaken(position) && _mines.Contains(position) == false;

        public bool IsSafeNeighbour(Position position)
        {
            return IsSafe(position) && Neighbours(position).Any(clue =>
                _open.Contains(clue) && Count(clue) == 1 && Neighbours(clue).Contains(TutorialOptions.Mine));
        }

        public bool IsTaken(Position position) => Inside(position) && _open.Contains(position) == false;

        public bool IsMine(Position position) => _mines.Contains(position);

        public bool IsReservedMine(Position position) => _reservedMines.Contains(position);

        public bool IsOpen(Position position) => _open.Contains(position);

        public IReadOnlyList<OpenedCell> OpenAround(Position clue, Position flaggedMine)
        {
            var targets = Neighbours(clue)
                .Where(p => IsTaken(p) && p != flaggedMine)
                .ToList();

            return Reveal(targets);
        }

        public IReadOnlyList<Position> Cover(
            IReadOnlyList<Position> targets,
            out IReadOnlyList<OpenedCell> updated)
        {
            var taken = targets.Where(IsOpen).ToList();
            if (taken.Count == 0)
                throw new InvalidOperationException("Tutorial Trebuchet needs at least one open target cell.");

            var mines = new List<Position>();
            foreach (var row in taken.GroupBy(p => p.y).OrderByDescending(g => g.Key))
            {
                mines.Add(row.First());
                if (row.Count() > 1)
                    mines.Add(row.Last());
            }

            foreach (var cell in taken)
                _open.Remove(cell);

            foreach (var mine in mines)
                _mines.Add(mine);

            updated = taken.SelectMany(Neighbours)
                           .Where(IsOpen)
                           .Distinct()
                           .Select(cell => new OpenedCell { Position = cell, MinesAround = Count(cell) })
                           .ToList();
            return taken;
        }

        public IReadOnlyList<OpenedCell> Explode(Position mine)
        {
            if (_mines.Remove(mine) == false)
                throw new InvalidOperationException($"Expected a mine at {mine}");

            _open.Add(mine);
            var updated = new List<OpenedCell>
            {
                new() { Position = mine, MinesAround = Count(mine) }
            };

            foreach (var neighbour in Neighbours(mine))
            {
                if (IsOpen(neighbour))
                    updated.Add(new OpenedCell { Position = neighbour, MinesAround = Count(neighbour) });
            }

            return updated;
        }

        public IReadOnlyList<OpenedCell> Reveal(IReadOnlyList<Position> targets)
        {
            var opened = new List<OpenedCell>();
            // A card can turn a previously numbered cell into a zero. Expand from those cells too.
            var pending = new Queue<Position>(_open.Where(cell => Count(cell) == 0));

            foreach (var target in targets)
            {
                if (IsSafe(target) == false)
                    throw new InvalidOperationException($"Invalid tutorial reveal at {target}");

                Open(target);
            }

            while (pending.Count > 0)
            {
                foreach (var neighbour in Neighbours(pending.Dequeue()))
                {
                    if (IsSafe(neighbour))
                        Open(neighbour);
                }
            }

            return opened;

            void Open(Position cell)
            {
                _open.Add(cell);
                var number = Count(cell);
                opened.Add(new OpenedCell { Position = cell, MinesAround = number });

                if (number == 0)
                    pending.Enqueue(cell);
            }
        }

        public IReadOnlyList<OpenedCell> Clear(
            IReadOnlyList<Position> targets,
            IReadOnlyList<Position> mines,
            out IReadOnlyList<OpenedCell> updated)
        {
            foreach (var mine in mines)
                _mines.Remove(mine);

            var changed = mines.SelectMany(Neighbours).Where(IsOpen).Distinct().ToList();
            var opened = Reveal(targets);
            updated = opened.Concat(changed.Select(cell =>
                new OpenedCell { Position = cell, MinesAround = Count(cell) })).ToList();
            return opened;
        }

        public static IEnumerable<Position> Pattern(Position center, int size)
        {
            var rows = PatternShapes.Rhombus(size).Positions;
            var start = center - new Position(size / 2, size / 2);

            for (var y = 0; y < size; y++)
            {
                for (var x = 0; x < size; x++)
                {
                    if (rows[y][x])
                        yield return start + new Position(x, y);
                }
            }
        }

        private int Count(Position cell) => Neighbours(cell).Count(IsMine);

        private static IEnumerable<Position> Neighbours(Position cell)
        {
            for (var y = cell.y - 1; y <= cell.y + 1; y++)
            {
                for (var x = cell.x - 1; x <= cell.x + 1; x++)
                {
                    var position = new Position(x, y);

                    if (position != cell && Inside(position))
                        yield return position;
                }
            }
        }

        private static bool Inside(Position p)
        {
            return p.x >= 0 && p.x < TutorialOptions.Width && p.y >= 0 && p.y < TutorialOptions.Height;
        }
    }
}
