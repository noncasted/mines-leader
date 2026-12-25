using System;
using GamePlay.Loop;
using GamePlay.Players;
using Internal;

namespace GamePlay.Background
{
    public class GameBackgroundTurnReaction : IRoundChanged, IMatchCompleted
    {
        public GameBackgroundTurnReaction(IGameBackground background, IGameContext gameContext)
        {
            _background = background;
            _gameContext = gameContext;
        }

        private readonly IGameBackground _background;
        private readonly IGameContext _gameContext;

        public void OnRoundChanged(IReadOnlyLifetime lifetime, IGamePlayer player)
        {
            if (player == null)
            {
                _background.SetActiveTurn(GameBackgroundSide.None);
                return;
            }

            if (player == _gameContext.Self)
            {
                _background.SetActiveTurn(GameBackgroundSide.Self);
                return;
            }

            if (player == _gameContext.Other)
            {
                _background.SetActiveTurn(GameBackgroundSide.Opponent);
                return;
            }

            throw new InvalidOperationException($"Unknown active turn player {player.Id}");
        }

        public void OnMatchCompleted(IReadOnlyLifetime lifetime, MatchCompletedData data)
        {
            _background.SetActiveTurn(GameBackgroundSide.None);
        }
    }
}
