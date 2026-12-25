using System.Runtime.InteropServices;
using Shared;

namespace Game.GamePlay;

public static class BotProvenSafeCells
{
    /// <summary>
    /// All cells whose safety is proven by the constraints.
    /// The order is shuffled so that on an equal cascade the bot does not always go to the same corner.
    /// </summary>
    public static List<Position> Collect(IBoard board, int depth)
    {
        var safeCells = new HashSet<Position>();
        Span<Position> neighboursBuffer = stackalloc Position[8];
        Span<Position> unflaggedBuffer = stackalloc Position[8];

        foreach (var (position, cell) in board.Cells)
        {
            if (cell.Status != CellStatus.Free)
                continue;

            var freeCell = cell.AsFree();

            if (freeCell.MinesAround == 0)
                continue;

            var neighbourCount = board.GetNeighbours(position, neighboursBuffer);
            var flaggedCount = 0;
            var unflaggedCount = 0;

            for (var i = 0; i < neighbourCount; i++)
            {
                var neighbourPos = neighboursBuffer[i];
                var neighbourCell = board.Cells[neighbourPos];

                if (neighbourCell.Status != CellStatus.Taken)
                    continue;

                var taken = neighbourCell.AsTaken();

                if (taken.IsFlagged == true)
                    flaggedCount++;
                else
                    unflaggedBuffer[unflaggedCount++] = neighbourPos;
            }

            if (freeCell.MinesAround != flaggedCount)
                continue;

            for (var i = 0; i < unflaggedCount; i++)
            {
                var neighbourPos = unflaggedBuffer[i];

                if (board.Cells[neighbourPos].AsTaken().HasMine == false)
                    safeCells.Add(neighbourPos);
            }
        }

        if (depth >= 2)
        {
            var freeCells = new List<(Position Pos, int MinesAround)>();

            foreach (var (position, cell) in board.Cells)
            {
                if (cell.Status == CellStatus.Free)
                    freeCells.Add((position, cell.AsFree().MinesAround));
            }

            Span<Position> neighborsA = stackalloc Position[8];
            Span<Position> neighborsB = stackalloc Position[8];
            Span<Position> unflaggedDiff = stackalloc Position[8];

            foreach (var a in freeCells)
            {
                var countA = GetTakenNeighbours(board, a.Pos, neighboursBuffer, neighborsA);

                foreach (var b in freeCells)
                {
                    if (a.Pos == b.Pos)
                        continue;

                    var countB = GetTakenNeighbours(board, b.Pos, neighboursBuffer, neighborsB);

                    if (countB >= countA)
                        continue;

                    if (IsSubset(neighborsB[..countB], neighborsA[..countA]) == false)
                        continue;

                    var flagsInDiff = 0;
                    var unflaggedDiffCount = 0;

                    for (var i = 0; i < countA; i++)
                    {
                        var candidate = neighborsA[i];

                        if (ContainsPosition(neighborsB[..countB], candidate))
                            continue;

                        if (board.Cells[candidate].AsTaken().IsFlagged)
                            flagsInDiff++;
                        else
                            unflaggedDiff[unflaggedDiffCount++] = candidate;
                    }

                    if (unflaggedDiffCount == 0)
                        continue;

                    var minesDiff = a.MinesAround - b.MinesAround - flagsInDiff;

                    if (minesDiff != 0)
                        continue;

                    for (var i = 0; i < unflaggedDiffCount; i++)
                    {
                        var position = unflaggedDiff[i];

                        if (board.Cells[position].AsTaken().HasMine == false)
                            safeCells.Add(position);
                    }
                }
            }
        }

        var result = new List<Position>(safeCells);
        Random.Shared.Shuffle(CollectionsMarshal.AsSpan(result));
        return result;
    }

    internal static int GetTakenNeighbours(
        IBoard board,
        Position position,
        Span<Position> scratch,
        Span<Position> destination)
    {
        var count = board.GetNeighbours(position, scratch);
        var takenCount = 0;

        for (var i = 0; i < count; i++)
        {
            var neighbour = scratch[i];

            if (board.Cells[neighbour].Status == CellStatus.Taken)
                destination[takenCount++] = neighbour;
        }

        return takenCount;
    }

    internal static bool IsSubset(ReadOnlySpan<Position> subset, ReadOnlySpan<Position> superset)
    {
        foreach (var item in subset)
        {
            if (ContainsPosition(superset, item) == false)
                return false;
        }

        return true;
    }

    internal static bool ContainsPosition(ReadOnlySpan<Position> span, Position target)
    {
        foreach (var item in span)
        {
            if (item == target)
                return true;
        }

        return false;
    }
}
