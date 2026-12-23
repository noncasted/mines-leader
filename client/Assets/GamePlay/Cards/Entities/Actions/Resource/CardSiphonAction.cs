using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    public class CardSiphonAction : ICardAction
    {
        public CardSiphonAction(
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

            var payload = new CardUsePayload.Siphon()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Siphon>
        {
            public Snapshot(
                IGameContext context,
                ICardConfigs configs,
                ICardResourceFloatingText floatingText,
                ICardVfxFactory vfxFactory)
            {
                _context = context;
                _configs = configs;
                _floatingText = floatingText;
                _vfxFactory = vfxFactory;
            }

            private readonly IGameContext _context;
            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;
            private readonly ICardVfxFactory _vfxFactory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Siphon payload)
            {
                var recipient = _context.Self.Id == payload.TargetPlayer ? _context.Other : _context.Self;
                var drain = _configs.Value.Siphon_Normal.DrainAmount;
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.ManaLargeBaseEmpty, -drain);
                _floatingText.Show(recipient.Id, Sprites.GameUI.ManaLargeBaseEmpty, drain, _floatingText.StepDelay);

                var fromKing = PlayerHudAnchor.King(_context, payload.TargetPlayer);
                var toKing = PlayerHudAnchor.King(_context, recipient.Id);
                var cellSize = PlayerHudAnchor.CellSize(_context.Self.Board);
                var effect = lifetime.Child();

                try
                {
                    SiphonView Take() => _vfxFactory.Create(effect, GamePlayPrefabs.Siphon, fromKing);
                    await Take().Play(effect, fromKing, toKing, cellSize, Take);
                }
                finally
                {
                    effect.Terminate();
                }
            }
        }
    }
}
