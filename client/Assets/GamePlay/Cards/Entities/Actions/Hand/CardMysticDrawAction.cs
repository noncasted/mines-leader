using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Coin flip: heads +2 cards, tails -2 cards.
    /// </summary>
    public class CardMysticDrawAction : ICardAction
    {
        public CardMysticDrawAction(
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

            var payload = new CardUsePayload.MysticDraw()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.MysticDraw>
        {
            public Snapshot(IGameRandom random, IGameContext context, ICardVfxFactory vfxFactory)
            {
                _random = random;
                _context = context;
                _vfxFactory = vfxFactory;
            }

            private readonly IGameRandom _random;
            private readonly IGameContext _context;
            private readonly ICardVfxFactory _vfxFactory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.MysticDraw payload)
            {
                var isOwned = _context.Self.Id == payload.TargetPlayer;
                // CardAdd and CardRemove show the actual result after the flip.
                await _random.PlayCoinFlip(lifetime, payload.IsHeads, isOwned);

                if (lifetime.IsTerminated == true)
                    return;

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    MysticDrawView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.MysticDraw, center);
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
