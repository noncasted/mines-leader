using Cysharp.Threading.Tasks;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Next card costs 1 less mana.
    /// </summary>
    public class CardFocusAction : ICardAction
    {
        public CardFocusAction(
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

            var payload = new CardUsePayload.Focus()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Focus>
        {
            public Snapshot(ICardConfigs configs, ICardResourceFloatingText floatingText)
            {
                _configs = configs;
                _floatingText = floatingText;
            }

            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Focus payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.CardBuffs.Focus, -_configs.Value.Focus_Normal.Discount, beneficial: true);
                return UniTask.CompletedTask;
            }
        }
    }
}
