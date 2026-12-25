using Cluster.Configs;
using Shared;

namespace Game.GamePlay;

public static class AgentBoardViews
{
    public static (List<AgentCellView> Cells, string BoardAscii, int Mines, int Flags) Build(
        IBoard? board,
        bool oracle)
    {
        var cells = new List<AgentCellView>();

        if (board == null)
            return (cells, string.Empty, 0, 0);

        var width = board.Size.x;
        var height = board.Size.y;
        var lines = new List<string>(height);

        for (var y = 0; y < height; y++)
        {
            var chars = new char[width];

            for (var x = 0; x < width; x++)
            {
                var position = new Position(x, y);
                if (board.Cells.TryGetValue(position, out var cell) == false)
                {
                    chars[x] = '.';
                    continue;
                }

                var cellView = CreateCellView(cell, oracle);
                cells.Add(cellView);
                chars[x] = ToAscii(cellView);
            }

            lines.Add(new string(chars));
        }

        var boardAscii = string.Join("\n", lines);

        if (board.MinesScanner != null)
        {
            return (
                cells,
                boardAscii,
                board.MinesScanner.Mines + board.DetonatedMines,
                board.MinesScanner.Flags);
        }

        var mines = 0;
        var flags = 0;

        foreach (var cellView in cells)
        {
            if (cellView.Status == "flagged")
                flags++;

            if (cellView.HasMine || cellView.Status == "exploded")
                mines++;
        }

        mines += board.DetonatedMines;
        return (cells, boardAscii, mines, flags);
    }

    private static AgentCellView CreateCellView(ICell cell, bool oracle)
    {
        var effects = new List<string>();
        foreach (var effect in cell.Effects)
            effects.Add(effect.Type.ToString());

        if (cell.Status == CellStatus.Free)
        {
            return new AgentCellView
            {
                X = cell.Position.x,
                Y = cell.Position.y,
                Effects = effects,
                Status = "open",
                MinesAround = cell.AsFree().MinesAround
            };
        }

        var taken = cell.AsTaken();
        var status = taken.IsFlagged ? "flagged" : "closed";
        var hasMine = oracle && taken.HasMine;

        return new AgentCellView
        {
            X = cell.Position.x,
            Y = cell.Position.y,
            Effects = effects,
            Status = status,
            HasMine = hasMine
        };
    }

    private static char ToAscii(AgentCellView cell)
    {
        if (cell.Status == "exploded")
            return '*';

        if (cell.Status == "open")
            return (char)('0' + Math.Clamp(cell.MinesAround, 0, 8));

        if (cell.Status == "flagged")
            return 'F';

        foreach (var effect in cell.Effects)
        {
            if (effect == nameof(CellEffectType.Fog) || effect == nameof(CellEffectType.Blackout))
                return '~';
        }

        return '.';
    }
}
