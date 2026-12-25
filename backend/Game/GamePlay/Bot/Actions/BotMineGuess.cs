using Shared;

namespace Game.GamePlay;

public static class BotMineGuess
{
    public static bool TryFind(IBoard board, out Position target, out string reason)
    {
        var hasBest = false;
        var bestPos = new Position(-1, -1);
        var bestProb = float.MaxValue;

        Span<Position> neighboursBuffer = stackalloc Position[8];
        Span<Position> freeNeighboursBuffer = stackalloc Position[8];

        foreach (var (position, cell) in board.Cells)
        {
            if (cell.Status != CellStatus.Taken)
                continue;

            var taken = cell.AsTaken();
            if (taken.IsFlagged == true)
                continue;

            var neighbourCount = board.GetNeighbours(position, neighboursBuffer);
            var maxProb = 0f;

            for (var i = 0; i < neighbourCount; i++)
            {
                if (board.Cells.TryGetValue(neighboursBuffer[i], out var neighbor) == false ||
                    neighbor.Status != CellStatus.Free)
                    continue;

                var freeCell = neighbor.AsFree();
                var freeNeighbourCount = board.GetNeighbours(freeCell.Position, freeNeighboursBuffer);
                var flaggedCount = 0;
                var unflaggedCount = 0;

                for (var j = 0; j < freeNeighbourCount; j++)
                {
                    if (board.Cells.TryGetValue(freeNeighboursBuffer[j], out var n) == false ||
                        n.Status != CellStatus.Taken)
                        continue;

                    if (n.AsTaken().IsFlagged == true)
                        flaggedCount++;
                    else
                        unflaggedCount++;
                }

                if (unflaggedCount == 0 || freeCell.MinesAround <= flaggedCount)
                    continue;

                var remainingMines = freeCell.MinesAround - flaggedCount;
                var prob = (float)remainingMines / unflaggedCount;

                if (prob > maxProb)
                    maxProb = prob;
            }

            if (maxProb > 0f && maxProb < bestProb)
            {
                hasBest = true;
                bestPos = position;
                bestProb = maxProb;
            }
        }

        if (hasBest == false)
        {
            var randomUnflagged = new List<Position>();

            foreach (var (position, cell) in board.Cells)
            {
                if (cell.Status == CellStatus.Taken && cell.AsTaken().IsFlagged == false)
                    randomUnflagged.Add(position);
            }

            if (randomUnflagged.Count == 0)
            {
                target = new Position(-1, -1);
                reason = "No unflagged cells remain";
                return false;
            }

            target = randomUnflagged[Random.Shared.Next(randomUnflagged.Count)];
            reason = "Random unflagged cell (no local constraints)";
            return true;
        }

        target = bestPos;
        reason = $"Probabilistic-safe (P={bestProb:F2})";
        return true;
    }
}
