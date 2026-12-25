using Cluster.Configs;
using Shared;

namespace Game.GamePlay;

public static class AgentObservationBuilder
{
    public static SharedAgentObservation Build(
        IGameContext context,
        Guid viewerId,
        IReadOnlyList<string> events,
        string trigger,
        bool oracle,
        bool hasError,
        string error)
    {
        return Build(context, viewerId, events, trigger, oracle, hasError, error, currentPlayerId: null, cardConfigs: null);
    }

    public static SharedAgentObservation Build(
        IGameContext context,
        Guid viewerId,
        IReadOnlyList<string> events,
        string trigger,
        bool oracle,
        bool hasError,
        string error,
        Guid? currentPlayerId,
        CardConfigOptions? cardConfigs,
        int sequence = 0,
        int eventCursor = 0,
        Func<Guid>? resolveFlagWinner = null)
    {
        var normalizedTrigger = trigger ?? string.Empty;
        var eventList = events?.ToList() ?? new List<string>();
        var (gameOver, winnerId, winReason) = ResolveGameOver(context, normalizedTrigger, resolveFlagWinner);

        var self = FindPlayer(context, viewerId);
        if (self == null)
        {
            return new SharedAgentObservation
            {
                Sequence = sequence,
                EventCursor = eventCursor,
                Trigger = normalizedTrigger,
                HasError = true,
                Error = string.IsNullOrEmpty(error) ? "Viewer not found" : error,
                Events = eventList,
                GameOver = gameOver,
                WinnerId = winnerId,
                WinReason = winReason,
                Self = AgentPlayerViews.CreateEmpty(),
                Opponent = AgentPlayerViews.CreateEmpty()
            };
        }

        var opponent = FindOpponent(context, self);

        return new SharedAgentObservation
        {
            Sequence = sequence,
            EventCursor = eventCursor,
            IsOwnTurn = currentPlayerId != null && currentPlayerId.Value == viewerId,
            GameOver = gameOver,
            WinnerId = winnerId,
            WinReason = winReason,
            Trigger = normalizedTrigger,
            HasError = hasError,
            Error = error ?? string.Empty,
            Events = eventList,
            Self = AgentPlayerViews.Create(self, hideHand: false, oracle, cardConfigs),
            Opponent = opponent != null
                ? AgentPlayerViews.Create(opponent, hideHand: oracle == false, oracle, cardConfigs)
                : AgentPlayerViews.CreateEmpty()
        };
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

    private static (bool GameOver, Guid WinnerId, string WinReason) ResolveGameOver(
        IGameContext context,
        string trigger,
        Func<Guid>? resolveFlagWinner)
    {
        var dead = FindDeadPlayer(context);
        var disconnected = FindDisconnectedPlayer(context);
        var gameOver = trigger == "game_over" || dead != null || disconnected != null;

        if (dead != null)
        {
            var opponent = FindOpponent(context, dead);
            return (gameOver, opponent?.User.Id ?? Guid.Empty, $"Player {dead.User.Id} health reached 0");
        }

        if (disconnected != null)
        {
            var opponent = FindOpponent(context, disconnected);
            return (gameOver, opponent?.User.Id ?? Guid.Empty, $"Player {disconnected.User.Id} disconnected");
        }

        if (gameOver && resolveFlagWinner != null)
        {
            var flagWinner = resolveFlagWinner();
            if (flagWinner != Guid.Empty)
                return (true, flagWinner, $"Player {flagWinner} flagged every mine on own board");
        }

        return (gameOver, Guid.Empty, string.Empty);
    }

    private static IPlayer? FindDeadPlayer(IGameContext context)
    {
        foreach (var player in context.Players)
        {
            if (player.Health != null && player.Health.Current == 0)
                return player;
        }

        return null;
    }

    private static IPlayer? FindDisconnectedPlayer(IGameContext context)
    {
        foreach (var player in context.Players)
        {
            if (player.User.Lifetime?.IsTerminated == true)
                return player;
        }

        return null;
    }
}
