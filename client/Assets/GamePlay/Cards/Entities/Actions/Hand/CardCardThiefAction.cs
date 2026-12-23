using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    /// <summary>
    /// Steals 1 random card from opponent's hand.
    /// </summary>
    public class CardCardThiefAction : ICardAction
    {
        public CardCardThiefAction(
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

            var payload = new CardUsePayload.CardThief()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.CardThief>
        {
            public Snapshot(IGameContext context, ICardVfxFactory vfxFactory)
            {
                _context = context;
                _vfxFactory = vfxFactory;
            }

            private readonly IGameContext _context;
            private readonly ICardVfxFactory _vfxFactory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.CardThief payload)
            {
                var recipient = _context.Self.Id == payload.TargetPlayer ? _context.Other : _context.Self;
                var fromCenter = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var toCenter = PlayerHudAnchor.Center(_context, recipient.Id);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    CardThiefView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.CardThief, fromCenter);
                    await Take().Play(effect, fromCenter, toCenter, cellSize, Take);
                }
                finally
                {
                    effect.Terminate();
                }
            }
        }
    }
}
