using Cysharp.Threading.Tasks;
using GamePlay.Loop;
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
            public Snapshot(
                IGameContext context,
                ICardResourceFloatingText floatingText,
                ICardVfxFactory vfxFactory)
            {
                _context = context;
                _floatingText = floatingText;
                _vfxFactory = vfxFactory;
            }

            private readonly IGameContext _context;
            private readonly ICardResourceFloatingText _floatingText;
            private readonly ICardVfxFactory _vfxFactory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.SabotageDeck payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.CardsIcons.Dud, 1, beneficial: false);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    SabotageDeckView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.SabotageDeck, center);
                    await Take().Play(effect, center, cellSize, Take);
                }
                finally
                {
                    effect.Terminate();
                }
            }
        }
    }
}
