using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Absorbs the next mine hit.
    /// </summary>
    public class CardShieldAction : ICardAction
    {
        public CardShieldAction(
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

            var payload = new CardUsePayload.Shield()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Shield>
        {
            public Snapshot(ICardResourceFloatingText floatingText)
            {
                _floatingText = floatingText;
            }

            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Shield payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.CardsIcons.Shield, 1);
                return UniTask.CompletedTask;
            }
        }
    }
}
