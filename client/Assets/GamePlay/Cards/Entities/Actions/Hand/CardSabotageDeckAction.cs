using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Injects a Dud card into opponent's deck.
    /// </summary>
    public class CardSabotageDeckAction : ICardAction
    {
        public CardSabotageDeckAction(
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

            var payload = new CardUsePayload.SabotageDeck()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.SabotageDeck>
        {
            public Snapshot(ICardResourceFloatingText floatingText)
            {
                _floatingText = floatingText;
            }

            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.SabotageDeck payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.CardsIcons.Dud, 1, beneficial: false);
                return UniTask.CompletedTask;
            }
        }
    }
}
