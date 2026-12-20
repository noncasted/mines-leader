using Cysharp.Threading.Tasks;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Sacrifices 1 HP to gain +3 temporary mana and +2 extra turns.
    /// </summary>
    public class CardBloodPactAction : ICardAction
    {
        public CardBloodPactAction(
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

            var payload = new CardUsePayload.BloodPact()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.BloodPact>
        {
            public Snapshot(ICardConfigs configs, ICardResourceFloatingText floatingText)
            {
                _configs = configs;
                _floatingText = floatingText;
            }

            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.BloodPact payload)
            {
                var config = _configs.Value.BloodPact_Normal;
                var step = _floatingText.StepDelay;
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.HealthLargeBaseFull, -config.HpCost);
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.ManaLargeBaseFull, config.ManaGain, step);
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.TurnLargeBaseFull, config.ExtraMoves, step * 2f);
                return UniTask.CompletedTask;
            }
        }
    }
}
