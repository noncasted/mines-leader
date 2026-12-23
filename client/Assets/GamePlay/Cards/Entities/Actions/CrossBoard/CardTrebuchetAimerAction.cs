using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using GamePlay.Players;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardTrebuchetAimerAction : ICardAction
    {
        public CardTrebuchetAimerAction(
            ICardDropDetector dropDetector,
            IPlayerModifiers modifiers,
            CardType type)
        {
            _dropDetector = dropDetector;
            _modifiers = modifiers;
            _type = type;
        }

        private readonly ICardDropDetector _dropDetector;
        private readonly IPlayerModifiers _modifiers;
        private readonly CardType _type;

        public async UniTask<CardActionResult> TryUse(IReadOnlyLifetime lifetime)
        {
            var isDropped = await _dropDetector.Wait(lifetime);

            var payload = new CardUsePayload.TrebuchetAimer()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.TrebuchetAimer>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.TrebuchetAimer payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                _floatingText.Show(payload.TargetPlayer, Sprites.CardBuffs.TrebuchetAimer, _configs.Value.TrebuchetAimer_Normal.Size);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var buffs = PlayerHudAnchor.Buffs(_context, payload.TargetPlayer);
                var cell = PlayerHudAnchor.CellSize(_context.Self.Board);
                var prefab = GamePlayPrefabs.TrebuchetAimer;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, center, buffs, cell, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                TrebuchetAimerView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
