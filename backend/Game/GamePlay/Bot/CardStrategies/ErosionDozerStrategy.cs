using Shared;

namespace Game.GamePlay;

/// <summary>
/// ErosionDozer strategy - destroys a cell on our board.
/// High priority if more than 50% of the field is closed.
/// </summary>
public class ErosionDozerStrategy : IBotCardStrategy
{
    public ErosionDozerStrategy(
        IBotContext context,
        BotBoardUtils boardUtils,
        IBotCommandUtils commandUtils)
    {
        _context = context;
        _boardUtils = boardUtils;
        _commandUtils = commandUtils;
    }

    private readonly IBotContext _context;
    private readonly BotBoardUtils _boardUtils;
    private readonly IBotCommandUtils _commandUtils;

    public IReadOnlyList<CardType> TargetCards { get; } = [CardType.ErosionDozer, CardType.ErosionDozer_Max];

    public float Evaluate(CardType type)
    {
        var bot = _context.Bot;
        var totalCells = bot.Board.Cells.Count;

        if (totalCells == 0)
            return 0f;

        var closedCells = bot.Board.Cells.Values.Count(c => c.Status == CellStatus.Taken);
        var closedRatio = (float)closedCells / totalCells;

        // ErosionDozer opens cells in area — useful when lots of closed cells
        // More expensive than Bloodhound — slightly lower base to prefer cheap cards
        // Scale: 8.5 at 80%+ closed → 2 at 20% closed
        return 2f + closedRatio * 8f;
    }

    public bool Execute(Guid cardId, CardType cardType)
    {
        var bot = _context.Bot;
        var position = FindBestPosition();

        if (position == new Position(-1, -1))
            return false;

        var payload = new CardUsePayload.ErosionDozer
        {
            Position = position,
            Type = cardType
        };

        return _commandUtils.UseCard(bot, cardId, payload);
    }

    /// <summary>
    /// Find the taken position surrounded by the most closed cells.
    /// Maximises the number of cells ErosionDozer will actually open.
    /// </summary>
    private Position FindBestPosition()
    {
        var board = _context.Bot.Board;
        var bestPosition = new Position(-1, -1);
        var bestCount = -1;
        Span<Position> neighboursBuffer = stackalloc Position[8];

        foreach (var (_, cell) in board.Cells)
        {
            if (cell.Status != CellStatus.Taken)
                continue;

            var taken = cell.AsTaken();

            if (taken.HasMine == true)
                continue; // Prefer safe centers so the card isn't wasted on a mine

            var neighbourCount = board.GetNeighbours(taken.Position, neighboursBuffer);
            var closedCount = 0;

            for (var i = 0; i < neighbourCount; i++)
            {
                if (board.Cells.TryGetValue(neighboursBuffer[i], out var nc) && nc.Status == CellStatus.Taken)
                    closedCount++;
            }

            if (closedCount <= bestCount)
                continue;

            bestCount = closedCount;
            bestPosition = taken.Position;
        }

        // Fallback: any taken position if no safe centre found
        if (bestPosition == new Position(-1, -1))
            return _boardUtils.FindRandomTakenPosition();

        return bestPosition;
    }
}