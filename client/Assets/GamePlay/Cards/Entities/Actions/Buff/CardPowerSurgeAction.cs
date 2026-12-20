using Cysharp.Threading.Tasks;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// All cards cost 1 less mana this turn.
    /// </summary>
    public class CardPowerSurgeAction : ICardAction
    {
        public CardPowerSurgeAction(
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

            var payload = new CardUsePayload.PowerSurge()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.PowerSurge>
        {
            public Snapshot(ICardConfigs configs, ICardResourceFloatingText floatingText)
            {
                _configs = configs;
                _floatingText = floatingText;
            }

            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.PowerSurge payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.CardBuffs.PowerSurge, -_configs.Value.PowerSurge_Normal.Discount, beneficial: true);
                return UniTask.CompletedTask;
            }
        }
    }
}
