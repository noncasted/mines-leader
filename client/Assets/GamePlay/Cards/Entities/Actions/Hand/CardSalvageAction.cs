using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Peek 3 cards from deck, take 1.
    /// </summary>
    public class CardSalvageAction : ICardAction
    {
        public CardSalvageAction(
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

            var payload = new CardUsePayload.Salvage()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Salvage>
        {
            public Snapshot(IGameContext context, ICardVfxFactory vfxFactory)
            {
                _context = context;
                _vfxFactory = vfxFactory;
            }

            private readonly IGameContext _context;
            private readonly ICardVfxFactory _vfxFactory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Salvage payload)
            {
                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    SalvageView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.Salvage, center);
                    await Take().Play(effect, center, cellSize, payload.ChosenIndex, Take);
                }
                finally
                {
                    effect.Terminate();
                }
            }
        }
    }
}
