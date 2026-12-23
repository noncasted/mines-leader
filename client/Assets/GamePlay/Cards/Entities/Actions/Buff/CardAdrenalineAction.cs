using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    /// <summary>
    /// Grants +1 extra move this turn.
    /// </summary>
    public class CardAdrenalineAction : ICardAction
    {
        public CardAdrenalineAction(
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

            var payload = new CardUsePayload.Adrenaline()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Adrenaline>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Adrenaline payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.TurnLargeBaseFull, _configs.Value.Adrenaline_Normal.ExtraMoves);

                var center = PlayerHudAnchor.Center(_context, payload.TargetPlayer);
                var cell = PlayerHudAnchor.CellSize(_context.Self.Board);
                var prefab = GamePlayPrefabs.Adrenaline;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, center, cell, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                AdrenalineView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
