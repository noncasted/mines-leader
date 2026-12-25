using GamePlay.Loop;
using GamePlay.Players;
using Internal;

namespace GamePlay.Background
{
    public class TutorialBackgroundTurnReaction : ILocalPlayerCreated
    {
        public TutorialBackgroundTurnReaction(IGameBackground background)
        {
            _background = background;
        }

        private readonly IGameBackground _background;

        public void OnLocalPlayer(IReadOnlyLifetime lifetime, IGamePlayer player)
        {
            _background.SetActiveTurn(GameBackgroundSide.Self);
        }
    }
}
