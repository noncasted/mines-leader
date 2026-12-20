using Cysharp.Threading.Tasks;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Grants +3 temporary mana this turn.
    /// </summary>
    public class CardManaSurgeAction : ICardAction
    {
        public CardManaSurgeAction(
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

            var payload = new CardUsePayload.ManaSurge()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.ManaSurge>
        {
            public Snapshot(ICardConfigs configs, ICardResourceFloatingText floatingText)
            {
                _configs = configs;
                _floatingText = floatingText;
            }

            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.ManaSurge payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.ManaLargeBaseFull, _configs.Value.ManaSurge_Normal.ManaGain);
                return UniTask.CompletedTask;
            }
        }
    }
}
