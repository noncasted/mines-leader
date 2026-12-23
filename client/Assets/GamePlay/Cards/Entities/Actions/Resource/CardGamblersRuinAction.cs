using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Coin flip: heads +3 cards +2 mana, tails -2 cards.
    /// </summary>
    public class CardGamblersRuinAction : ICardAction
    {
        public CardGamblersRuinAction(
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

            var payload = new CardUsePayload.GamblersRuin()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.GamblersRuin>
        {
            public Snapshot(
                IGameRandom random,
                IGameContext context,
                ICardConfigs configs,
                ICardResourceFloatingText floatingText,
                ICardVfxFactory vfxFactory)
            {
                _random = random;
                _context = context;
                _configs = configs;
                _floatingText = floatingText;
                _vfxFactory = vfxFactory;
            }

            private readonly IGameRandom _random;
            private readonly IGameContext _context;
            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;
            private readonly ICardVfxFactory _vfxFactory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.GamblersRuin payload)
            {
                var isOwned = _context.Self.Id == payload.TargetPlayer;
                var position = await _random.PlayCoinFlip(lifetime, payload.IsHeads, isOwned);

                if (lifetime.IsTerminated == true)
                    return;

                // The hand handlers mark the actual cards, which can be fewer than the configured count.
                if (payload.IsHeads == true)
                    _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.ManaLargeBaseFull, _configs.Value.GamblersRuin_Normal.WinMana, origin: position);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    GamblersRuinView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.GamblersRuin, center);
                    await Take().Play(effect, center, cellSize, payload.IsHeads, Take);
                }
                finally
                {
                    effect.Terminate();
                }
            }
        }
    }
}
