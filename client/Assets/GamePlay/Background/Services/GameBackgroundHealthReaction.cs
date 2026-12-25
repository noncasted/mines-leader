using GamePlay.Loop;
using GamePlay.Players;
using Internal;

namespace GamePlay.Background
{
    public class GameBackgroundHealthReaction : ILocalPlayerCreated, IRemotePlayerCreated
    {
        public GameBackgroundHealthReaction(IGameBackground background)
        {
            _background = background;
        }

        private readonly IGameBackground _background;

        public void OnLocalPlayer(IReadOnlyLifetime lifetime, IGamePlayer player)
        {
            Observe(lifetime, player.Health, GameBackgroundSide.Self);
        }

        public void OnRemotePlayer(IReadOnlyLifetime lifetime, IGamePlayer other)
        {
            Observe(lifetime, other.Health, GameBackgroundSide.Opponent);
        }

        private void Observe(IReadOnlyLifetime lifetime, IPlayerHealth health, GameBackgroundSide side)
        {
            var previous = health.Current.Value;
            var hasPrevious = previous > 0;

            health.Current.Advise(lifetime, current => {
                if (hasPrevious && current < previous)
                    _background.TriggerDamage(side);

                previous = current;
                hasPrevious = true;
            });
        }
    }
}
