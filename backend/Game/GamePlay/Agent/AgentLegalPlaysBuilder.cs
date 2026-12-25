using Shared;

namespace Game.GamePlay;

public static class AgentLegalPlaysBuilder
{
    public static SharedAgentLegalPlaysResponse Build(
        IGameContext context,
        Guid viewerId,
        Guid? currentPlayerId,
        CardConfigOptions? cardConfigs)
    {
        var response = new SharedAgentLegalPlaysResponse
        {
            IsOwnTurn = currentPlayerId != null && currentPlayerId.Value == viewerId
        };

        var self = FindPlayer(context, viewerId);
        if (self == null)
            return response;

        var opponent = FindOpponent(context, self);
        var entries = self.Hand?.Entries;
        if (entries == null)
            return response;

        foreach (var card in entries)
        {
            var view = BuildCard(card, self, opponent, cardConfigs);
            response.Cards.Add(view);
        }

        return response;
    }

    private static AgentLegalCardView BuildCard(
        ActiveCard card,
        IPlayer self,
        IPlayer? opponent,
        CardConfigOptions? cardConfigs)
    {
        var manaCost = 0;

        if (cardConfigs != null && cardConfigs.All.TryGetValue(card.Type, out var config))
        {
            manaCost = CardManaCost.Resolve(self, config);

            // Until the opponent makes the first move they have no board, and cards on it are illegal.
            if (config.Target == CardTarget.OpponentBoard && opponent?.Board.IsGenerated == false)
                return CreateErrorView(card, manaCost, "Opponent board is not generated yet");

            if (self.Mana.Current < manaCost)
                return CreateErrorView(card, manaCost, CardManaCost.NotEnough(manaCost, self.Mana.Current));
        }

        ICardUsePayload payload;
        try
        {
            payload = CardUsePayloadFactory.CreateDefault(card.Type);
        }
        catch (ArgumentException exception)
        {
            return CreateErrorView(card, manaCost, exception.Message);
        }

        var needsPosition = payload is IBoardCardUsePayload;
        // CardUsePayload.ZipZap.CardId is the id of the card itself, the server does not read it (ZipZap.Use takes
        // context.CardId). An extra card is needed only for Recycler.
        var needsExtraCard = payload is CardUsePayload.Recycler;
        var needsChosenIndex = payload is CardUsePayload.Salvage;
        var extraCardIds = needsExtraCard ? ExtraCardIds(self.Hand, card.Id) : new List<Guid>();
        var cells = new List<AgentLegalCell>();
        var error = string.Empty;

        if (needsPosition)
            error = FillBoardCells(cells, card.Type, self, opponent, cardConfigs);

        return new AgentLegalCardView
        {
            Id = card.Id,
            Type = card.Type.ToString(),
            ManaCost = manaCost,
            NeedsPosition = needsPosition,
            NeedsExtraCard = needsExtraCard,
            NeedsChosenIndex = needsChosenIndex,
            Cells = cells,
            ExtraCardIds = extraCardIds,
            Error = error
        };
    }

    private static AgentLegalCardView CreateErrorView(ActiveCard card, int manaCost, string error)
    {
        return new AgentLegalCardView
        {
            Id = card.Id,
            Type = card.Type.ToString(),
            ManaCost = manaCost,
            Error = error
        };
    }

    private static string FillBoardCells(
        List<AgentLegalCell> cells,
        CardType type,
        IPlayer self,
        IPlayer? opponent,
        CardConfigOptions? cardConfigs)
    {
        var board = TargetBoard(type, self, opponent, cardConfigs);
        if (board == null)
            return "Opponent board is not generated yet";

        var info = AgentCardCatalog.Get(type);
        if (info.Shape == AgentCardCatalog.ShapeNone)
            return $"No target rule for {type}";

        var width = board.Size.x;
        var height = board.Size.y;

        // The own board appears on the first click, and cards on it call EnsureGenerated themselves:
        // before generation any cell is legal. The exception is cards that need open
        // cells (ZipZap): a fresh board has none. The agent reads an empty list without an error
        // as "not allowed", so both cases are answered explicitly.
        if (board.IsGenerated == false)
        {
            if (info.Cells == AgentCardCells.Free)
                return "Own board is not generated yet: open a cell first";

            for (var y = 0; y < height; y++)
            {
                for (var x = 0; x < width; x++)
                    cells.Add(new AgentLegalCell { X = x, Y = y });
            }

            return string.Empty;
        }

        ICardConfig? config = null;
        cardConfigs?.All.TryGetValue(type, out config);
        var size = AgentCardCatalog.ResolveSize(type, config);

        for (var y = 0; y < height; y++)
        {
            for (var x = 0; x < width; x++)
            {
                var position = new Position(x, y);
                if (IsLegal(info, size, board, position))
                    cells.Add(new AgentLegalCell { X = x, Y = y });
            }
        }

        return string.Empty;
    }

    /// <summary>
    /// Repeats the cell filter from the card's Use by the visible board state. Mines are ignored:
    /// cards like ChainReaction, which need a mine under the click, get all closed cells.
    /// </summary>
    private static bool IsLegal(AgentCardInfo info, int size, IBoard board, Position position)
    {
        switch (info.Shape)
        {
            case AgentCardCatalog.ShapeRhombus:
                return Matches(PatternShapes.Rhombus(size), info.Cells, board, position);
            case AgentCardCatalog.ShapeCross:
                return Matches(PatternShapes.Cross(size), info.Cells, board, position);
            case AgentCardCatalog.ShapeLine:
                // The card takes the orientation with more fitting cells (MinefieldScout.Use),
                // so a position is legal if at least one orientation hits something.
                return Matches(PatternShapes.Line(size, horizontal: true), info.Cells, board, position)
                       || Matches(PatternShapes.Line(size, horizontal: false), info.Cells, board, position);
            case AgentCardCatalog.ShapeSingle:
                return board.Cells.TryGetValue(position, out var single)
                       && single.IsTaken()
                       && single.AsTaken().IsFlagged == false;
            case AgentCardCatalog.ShapeChain:
                return board.Cells.TryGetValue(position, out var chain) && chain.IsTaken();
            default:
                return false;
        }
    }

    private static bool Matches(IPattenShape pattern, AgentCardCells cells, IBoard board, Position position)
    {
        return cells switch
        {
            AgentCardCells.Taken => pattern.SelectTaken(board, position).Count > 0,
            AgentCardCells.Free => pattern.SelectFree(board, position).Count > 0,
            _ => pattern.SelectAll(board, position).Count > 0,
        };
    }

    private static IBoard? TargetBoard(
        CardType type,
        IPlayer self,
        IPlayer? opponent,
        CardConfigOptions? cardConfigs)
    {
        if (cardConfigs == null || cardConfigs.All.TryGetValue(type, out var config) == false)
            return self.Board;

        if (config.Target == CardTarget.OpponentBoard)
            return opponent?.Board;

        return self.Board;
    }

    private static List<Guid> ExtraCardIds(IHand hand, Guid selfId)
    {
        var ids = new List<Guid>();

        foreach (var card in hand.Entries)
        {
            if (card.Id == selfId)
                continue;

            ids.Add(card.Id);
        }

        return ids;
    }

    private static IPlayer? FindPlayer(IGameContext context, Guid viewerId)
    {
        foreach (var player in context.Players)
        {
            if (player.User.Id == viewerId)
                return player;
        }

        return null;
    }

    private static IPlayer? FindOpponent(IGameContext context, IPlayer self)
    {
        foreach (var player in context.Players)
        {
            if (player != self)
                return player;
        }

        return null;
    }
}
