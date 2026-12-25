using GamePlay.Boards;
using GamePlay.Loop;
using GamePlay.Players;
using GamePlay.Services;
using Internal;
using UnityEngine;

namespace GamePlay.Background
{
    public class GameBackgroundExplosionReaction : ILocalPlayerCreated, IRemotePlayerCreated
    {
        public GameBackgroundExplosionReaction(IGameBackground background, IGameCamera gameCamera)
        {
            _background = background;
            _gameCamera = gameCamera;
        }

        private readonly IGameBackground _background;
        private readonly IGameCamera _gameCamera;

        public void OnLocalPlayer(IReadOnlyLifetime lifetime, IGamePlayer player)
        {
            Observe(lifetime, player.Board, GameBackgroundSide.Self);
        }

        public void OnRemotePlayer(IReadOnlyLifetime lifetime, IGamePlayer other)
        {
            Observe(lifetime, other.Board, GameBackgroundSide.Opponent);
        }

        private void Observe(IReadOnlyLifetime lifetime, IBoard board, GameBackgroundSide side)
        {
            board.CellExploded.Advise(lifetime, explosion => {
                var viewport = _gameCamera.Camera.WorldToViewportPoint(explosion.WorldPosition);
                var uv = new Vector2(viewport.x, viewport.y);
                _background.TriggerExplosion(side, uv, explosion.Type);
            });
        }
    }
}
