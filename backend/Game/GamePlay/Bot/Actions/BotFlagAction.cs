using Cluster.Configs;
using Game.Session;
using Shared;

namespace Game.GamePlay;

public interface IBotFlagAction
{
    bool TryExecute();
}

public class BotFlagAction : IBotFlagAction
{
    public BotFlagAction(
        IBotConfig config,
        IBotCommandUtils commandUtils,
        IBotContext context,
        ISessionLogger sessionLogger,
        MatchCreateOptions matchOptions)
    {
        _config = config;
        _commandUtils = commandUtils;
        _context = context;
        _sessionLogger = sessionLogger;
        _matchOptions = matchOptions;
    }

    private readonly IBotConfig _config;
    private readonly IBotCommandUtils _commandUtils;
    private readonly IBotContext _context;
    private readonly ISessionLogger _sessionLogger;
    private readonly MatchCreateOptions _matchOptions;

    public bool TryExecute()
    {
        var board = _context.Bot.Board;
        var depth = GetConstraintDepth();

        if (board.Cells.Count == 0)
        {
            var randomPosition = _context.Bot.Board.RandomPosition();
            _commandUtils.WithSnapshot(snapshot => board.EnsureGenerated(snapshot, randomPosition));
            _sessionLogger.LogBotAction("Flag", $"Board empty, generated at {randomPosition}");
            return true;
        }

        if (TryGetMineToFlag(depth, out var target, out var reason) == false)
        {
            _sessionLogger.LogBotAction("Flag", $"No mine to flag | {reason}");
            return false;
        }

        _commandUtils.WithSnapshot(snapshot => {
            var taken = board.Cells[target].AsTaken();

            taken.SetFlag();
            snapshot.RecordFlag(board, target, true);
            snapshot.RecordMines(board, board.MinesScanner.Recalculate(snapshot));
        });

        _sessionLogger.LogBotAction("Flag", $"Placed at {target} | {reason}");

        return true;
    }

    private int GetConstraintDepth()
    {
        return MatchBotProfile.Resolve(_matchOptions, _config) == BotProfile.Easy ? 1 : 2;
    }

    private bool TryGetMineToFlag(int depth, out Position target, out string reason)
    {
        if (TryLevel1(out target, out reason))
            return true;

        if (depth >= 2 && TryLevel2(out target, out reason))
            return true;

        target = new Position(-1, -1);
        reason = "No constraint-solvable mines";
        return false;
    }

    private bool TryLevel1(out Position target, out string reason)
    {
        var board = _context.Bot.Board;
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

            if (unflaggedCount == 0)
                continue;

            var minesRemaining = freeCell.MinesAround - flaggedCount;

            if (minesRemaining == unflaggedCount)
            {
                var allMines = true;

                for (var i = 0; i < unflaggedCount; i++)
                {
                    if (board.Cells[unflaggedBuffer[i]].AsTaken().HasMine == false)
                    {
                        allMines = false;
                        break;
                    }
                }

                if (allMines)
                {
                    target = unflaggedBuffer[0];
                    reason = $"Constraint solve at {position} (MinesAround={freeCell.MinesAround}, Flagged={flaggedCount})";
                    return true;
                }
            }
        }

        target = new Position(-1, -1);
        reason = "No level-1 constraint-solvable mines";
        return false;
    }

    private bool TryLevel2(out Position target, out string reason)
    {
        var board = _context.Bot.Board;
        var freeCells = new List<(Position Pos, int MinesAround)>();

        foreach (var (position, cell) in board.Cells)
        {
            if (cell.Status == CellStatus.Free)
                freeCells.Add((position, cell.AsFree().MinesAround));
        }

        Span<Position> scratch = stackalloc Position[8];
        Span<Position> neighborsA = stackalloc Position[8];
        Span<Position> neighborsB = stackalloc Position[8];
        Span<Position> unflaggedDiff = stackalloc Position[8];

        foreach (var a in freeCells)
        {
            var countA = BotProvenSafeCells.GetTakenNeighbours(board, a.Pos, scratch, neighborsA);

            foreach (var b in freeCells)
            {
                if (a.Pos == b.Pos)
                    continue;

                var countB = BotProvenSafeCells.GetTakenNeighbours(board, b.Pos, scratch, neighborsB);

                if (countB >= countA)
                    continue;

                if (BotProvenSafeCells.IsSubset(neighborsB[..countB], neighborsA[..countA]) == false)
                    continue;

                var flagsInDiff = 0;
                var unflaggedDiffCount = 0;

                for (var i = 0; i < countA; i++)
                {
                    var candidate = neighborsA[i];

                    if (BotProvenSafeCells.ContainsPosition(neighborsB[..countB], candidate))
                        continue;

                    if (board.Cells[candidate].AsTaken().IsFlagged)
                        flagsInDiff++;
                    else
                        unflaggedDiff[unflaggedDiffCount++] = candidate;
                }

                if (unflaggedDiffCount == 0)
                    continue;

                var minesDiff = a.MinesAround - b.MinesAround - flagsInDiff;

                if (minesDiff == unflaggedDiffCount)
                {
                    var allMines = true;

                    for (var i = 0; i < unflaggedDiffCount; i++)
                    {
                        if (board.Cells[unflaggedDiff[i]].AsTaken().HasMine == false)
                        {
                            allMines = false;
                            break;
                        }
                    }

                    if (allMines)
                    {
                        target = unflaggedDiff[0];
                        reason = $"Subset solve near {a.Pos}/{b.Pos} (diff={unflaggedDiffCount})";
                        return true;
                    }
                }
            }
        }

        target = new Position(-1, -1);
        reason = "No level-2 constraint-solvable mines";
        return false;
    }
}
