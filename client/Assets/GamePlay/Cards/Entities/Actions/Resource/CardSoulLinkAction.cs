using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    /// <summary>
    /// Links damage: mine hits also damage opponent for 2 rounds.
    /// </summary>
    public class CardSoulLinkAction : ICardAction
    {
        public CardSoulLinkAction(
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

            var payload = new CardUsePayload.SoulLink()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.SoulLink>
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

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.SoulLink payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                // The target receives mirrored damage. The link itself belongs to the caster.
                var caster = _context.Self.Id == payload.TargetPlayer ? _context.Other : _context.Self;
                _floatingText.Show(caster.Id, Sprites.CardBuffs.SoulLink, _configs.Value.SoulLink_Normal.TurnsDuration);

                var casterKing = PlayerHudAnchor.King(_context, caster.Id);
                var targetKing = PlayerHudAnchor.King(_context, payload.TargetPlayer);
                var cell = PlayerHudAnchor.CellSize(_context.Self.Board);
                var prefab = GamePlayPrefabs.SoulLink;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, casterKing, targetKing, cell, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                SoulLinkView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
