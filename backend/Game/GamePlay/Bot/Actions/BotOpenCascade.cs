using Shared;

namespace Game.GamePlay;

public static class BotOpenCascade
{
    /// <summary>
    /// How many cells will actually open if the given cells are revealed,
    /// including the wave from cells with no mines around. Repeats the BoardRevealer logic.
    /// </summary>
    public static int Estimate(IBoard board, ReadOnlySpan<Position> seeds)
    {
        var opened = new HashSet<Position>();
        var queue = new Queue<Position>();

        foreach (var seed in seeds)
        {
            if (board.Cells.TryGetValue(seed, out var cell) == false)
                continue;

            if (cell.Status != CellStatus.Taken || cell.AsTaken().HasMine == true)
                continue;

            if (opened.Add(seed) == true)
                queue.Enqueue(seed);
        }

        Span<Position> neighboursBuffer = stackalloc Position[8];

        while (queue.Count > 0)
        {
            var current = queue.Dequeue();

            if (MinesAround(board, current, neighboursBuffer) != 0)
                continue;

            var count = board.GetNeighbours(current, neighboursBuffer);

            for (var i = 0; i < count; i++)
            {
                var neighbour = neighboursBuffer[i];
                var cell = board.Cells[neighbour];

                if (cell.Status != CellStatus.Taken || cell.AsTaken().HasMine == true)
                    continue;

                if (opened.Add(neighbour) == true)
                    queue.Enqueue(neighbour);
            }
        }

        return opened.Count;
    }

    private static int MinesAround(IBoard board, Position position, Span<Position> buffer)
    {
        var count = 0;
        var neighbourCount = board.GetNeighbours(position, buffer);

        for (var i = 0; i < neighbourCount; i++)
        {
            var cell = board.Cells[buffer[i]];

            if (cell.Status != CellStatus.Taken)
                continue;

            if (cell.AsTaken().HasMine == true)
                count++;
        }

        return count;
    }
}
