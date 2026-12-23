using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    /// <summary>
    /// Next card costs 1 less mana.
    /// </summary>
    public class CardFocusAction : ICardAction
    {
        public CardFocusAction(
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

            var payload = new CardUsePayload.Focus()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Focus>
        {
            public Snapshot(
                IGameContext context,
                ICardConfigs configs,
                ICardResourceFloatingText floatingText,
                ICardVfxFactory factory)
            {
                _context = context;
                _configs = configs;
                _floatingText = floatingText;
                _factory = factory;
            }

            private readonly IGameContext _context;
            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;
            private readonly ICardVfxFactory _factory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Focus payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                _floatingText.Show(payload.TargetPlayer, Sprites.CardBuffs.Focus, -_configs.Value.Focus_Normal.Discount, beneficial: true);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var prefab = GamePlayPrefabs.Focus;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, center, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                FocusView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
