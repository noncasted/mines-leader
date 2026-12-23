using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    /// <summary>
    /// Flips a coin: heads +2 turns, tails -1 move.
    /// </summary>
    public class CardCoinTossAction : ICardAction
    {
        public CardCoinTossAction(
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

            var payload = new CardUsePayload.CoinToss()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.CoinToss>
        {
            public Snapshot(
                IGameRandom random,
                IGameContext context,
                ICardConfigs configs,
                ICardResourceFloatingText floatingText,
                ICardVfxFactory factory)
            {
                _random = random;
                _context = context;
                _configs = configs;
                _floatingText = floatingText;
                _factory = factory;
            }

            private readonly IGameRandom _random;
            private readonly IGameContext _context;
            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;
            private readonly ICardVfxFactory _factory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.CoinToss payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                var isOwned = _context.Self.Id == payload.TargetPlayer;
                var position = await _random.PlayCoinFlip(lifetime, payload.IsHeads, isOwned);
                lifetime.Token.ThrowIfCancellationRequested();

                var config = _configs.Value.CoinToss_Normal;
                var moves = payload.IsHeads == true ? config.WinMoves : -config.LoseMoves;
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.TurnLargeBaseFull, moves, origin: position);

                var cell = PlayerHudAnchor.CellSize(_context.Self.Board);
                var prefab = GamePlayPrefabs.CoinToss;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, position, cell, payload.IsHeads, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                CoinTossView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
