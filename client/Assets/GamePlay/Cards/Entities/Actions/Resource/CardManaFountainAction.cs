using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Rolls d5: grants 1-5 temporary mana this turn.
    /// </summary>
    public class CardManaFountainAction : ICardAction
    {
        public CardManaFountainAction(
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

            var payload = new CardUsePayload.ManaFountain()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.ManaFountain>
        {
            public Snapshot(
                IGameRandom random,
                IGameContext context,
                ICardResourceFloatingText floatingText,
                ICardVfxFactory vfxFactory)
            {
                _random = random;
                _context = context;
                _floatingText = floatingText;
                _vfxFactory = vfxFactory;
            }

            private readonly IGameRandom _random;
            private readonly IGameContext _context;
            private readonly ICardResourceFloatingText _floatingText;
            private readonly ICardVfxFactory _vfxFactory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.ManaFountain payload)
            {
                var isOwned = _context.Self.Id == payload.TargetPlayer;
                var position = await _random.PlayDiceRoll(lifetime, payload.RolledAmount, isOwned);

                if (lifetime.IsTerminated == true)
                    return;

                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.ManaLargeBaseFull, payload.RolledAmount, origin: position);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    ManaFountainView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.ManaFountain, center);
                    await Take().Play(effect, center, cellSize, payload.RolledAmount, Take);
                }
                finally
                {
                    effect.Terminate();
                }
            }
        }
    }
}
