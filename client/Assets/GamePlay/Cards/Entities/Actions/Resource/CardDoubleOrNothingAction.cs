using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Coin flip: heads doubles mana, tails zeroes it.
    /// </summary>
    public class CardDoubleOrNothingAction : ICardAction
    {
        public CardDoubleOrNothingAction(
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

            var payload = new CardUsePayload.DoubleOrNothing()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.DoubleOrNothing>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.DoubleOrNothing payload)
            {
                var isOwned = _context.Self.Id == payload.TargetPlayer;
                var position = await _random.PlayCoinFlip(lifetime, payload.IsHeads, isOwned);

                if (lifetime.IsTerminated == true)
                    return;

                // Heads doubles the current mana, tails zeroes it: the exact delta is
                // only known on the server, so the multiplier is shown instead.
                if (payload.IsHeads == true)
                    _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.ManaLargeBaseFull, "x2", true, origin: position);
                else
                    _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.ManaLargeBaseFull, "x0", false, origin: position);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    DoubleOrNothingView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.DoubleOrNothing, center);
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
