using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    /// <summary>
    /// Opponent's cards cost 1 more mana next turn.
    /// </summary>
    public class CardEmbargoAction : ICardAction
    {
        public CardEmbargoAction(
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

            var payload = new CardUsePayload.Embargo()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Embargo>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Embargo payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                _floatingText.Show(payload.TargetPlayer, Sprites.CardBuffs.Embargo, _configs.Value.Embargo_Normal.CostIncrease, beneficial: false);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var prefab = GamePlayPrefabs.Embargo;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, center, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                EmbargoView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
