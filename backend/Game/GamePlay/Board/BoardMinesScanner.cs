using Shared;

namespace Game.GamePlay;

public interface IBoardMinesScanner
{
    int Mines { get; }
    int Flags { get; }

    IReadOnlyList<BoardSnapshotRecord.MinesAround> Recalculate();
    IReadOnlyList<BoardSnapshotRecord.MinesAround> Recalculate(MoveSnapshot snapshot);
}

public class BoardMinesScanner : IBoardMinesScanner
{
    public BoardMinesScanner(IBoard board)
    {
        _board = board;
    }

    private readonly IBoard _board;

    public int Mines { get; private set; }
    public int Flags { get; private set; }

    public IReadOnlyList<BoardSnapshotRecord.MinesAround> Recalculate()
    {
        return RecalculateCore(snapshot: null);
    }

    public IReadOnlyList<BoardSnapshotRecord.MinesAround> Recalculate(MoveSnapshot snapshot)
    {
        return RecalculateCore(snapshot);
    }

    private IReadOnlyList<BoardSnapshotRecord.MinesAround> RecalculateCore(MoveSnapshot? snapshot)
    {
        var cells = _board.Cells;
        List<BoardSnapshotRecord.MinesAround>? changed = null;
        var newTotalMines = 0;
        var newTotalFlags = 0;
        Span<Position> buffer = stackalloc Position[8];

        foreach (var (position, cell) in cells)
        {
            if (cell.Status == CellStatus.Taken)
            {
                var taken = cell.AsTaken();

                if (taken.HasMine)
                    newTotalMines++;

                if (taken.IsFlagged)
                    newTotalFlags++;

                continue;
            }

            var free = cell.AsFree();
            var newMines = GetAround(_board, position, buffer);

            if (free.MinesAround == newMines)
                continue;

            free.UpdateMinesAround(newMines);

            (changed ??= new List<BoardSnapshotRecord.MinesAround>())
                .Add(new BoardSnapshotRecord.MinesAround { Position = position, Count = newMines });
        }

        var stateChanged = newTotalMines != Mines || newTotalFlags != Flags;

        Mines = newTotalMines;
        Flags = newTotalFlags;

        if (stateChanged && snapshot != null)
            snapshot.RecordBoardStateUpdate(_board);

        return changed ??
               (IReadOnlyList<BoardSnapshotRecord.MinesAround>)Array.Empty<BoardSnapshotRecord.MinesAround>();
    }

    private static int GetAround(IBoard board, Position position, Span<Position> buffer)
    {
        var count = 0;
        var neighbourCount = board.GetNeighbours(position, buffer);

        for (var i = 0; i < neighbourCount; i++)
        {
            var cell = board.Cells[buffer[i]];

            if (cell.Status != CellStatus.Taken)
                continue;

            if (cell.AsTaken().HasMine)
                count++;
        }

        return count;
    }
}