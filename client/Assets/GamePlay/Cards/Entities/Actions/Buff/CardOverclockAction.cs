using Cysharp.Threading.Tasks;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    public class CardOverclockAction : ICardAction
    {
        public CardOverclockAction(
            ICardDropDetector dropDetector,
            CardType type)
        {
            _dropDetector = dropDetector;
            _type = type;
        }

        private readonly ICardDropDetector _dropDetector;
        private readonly CardType _type;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var isDropped = await _dropDetector.Wait(lifetime);

            var payload = new CardUsePayload.Overclock()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Overclock>
        {
            public Snapshot(ICardConfigs configs, ICardResourceFloatingText floatingText)
            {
                _configs = configs;
                _floatingText = floatingText;
            }

            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Overclock payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.TurnLargeBaseFull, _configs.Value.Overclock_Normal.ExtraMoves);
                return UniTask.CompletedTask;
            }
        }
    }
}
