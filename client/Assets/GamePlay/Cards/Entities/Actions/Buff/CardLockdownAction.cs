using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardLockdownAction : ICardAction
    {
        public CardLockdownAction(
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

            var payload = new CardUsePayload.Lockdown()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Lockdown>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Lockdown payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.TurnLargeBaseFull, -_configs.Value.Lockdown_Normal.MovesReduction);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cell = PlayerHudAnchor.CellSize(_context.Self.Board);
                var prefab = GamePlayPrefabs.Lockdown;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, center, cell, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                LockdownView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
