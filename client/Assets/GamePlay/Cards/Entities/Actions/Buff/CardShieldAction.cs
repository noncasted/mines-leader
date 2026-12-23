using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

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
            public Snapshot(
                IGameContext context,
                ICardResourceFloatingText floatingText,
                ICardVfxFactory factory)
            {
                _context = context;
                _floatingText = floatingText;
                _factory = factory;
            }

            private readonly IGameContext _context;
            private readonly ICardResourceFloatingText _floatingText;
            private readonly ICardVfxFactory _factory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Shield payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                _floatingText.Show(payload.TargetPlayer, Sprites.CardsIcons.Shield, 1);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cell = PlayerHudAnchor.CellSize(_context.Self.Board);
                var prefab = GamePlayPrefabs.Shield;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, center, cell, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                ShieldView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
