using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Shared;

namespace GamePlay.Cards
{
    public class CardGravediggerAction : ICardAction
    {
        public CardGravediggerAction(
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

            var payload = new CardUsePayload.Gravedigger()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Gravedigger>
        {
            public Snapshot(IGameContext context, ICardVfxFactory factory)
            {
                _context = context;
                _factory = factory;
            }

            private readonly IGameContext _context;
            private readonly ICardVfxFactory _factory;
            private readonly Dictionary<Guid, ILifetime> _activeSettles = new();

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Gravedigger payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                if (_activeSettles.Remove(payload.TargetPlayer, out var previous) == true)
                    previous.Terminate();

                var position = GravediggerPosition.Resolve(_context, payload.TargetPlayer);
                var effect = lifetime.Child();
                var view = _factory.Create(effect, GamePlayPrefabs.Gravedigger, position);
                effect.Listen(view.Clear);

                try
                {
                    await view.PlayDig(effect);
                }
                catch
                {
                    effect.Terminate();
                    throw;
                }

                _activeSettles[payload.TargetPlayer] = effect;
                Settle(payload.TargetPlayer, effect, view).NoAwait();
            }

            private async UniTask Settle(Guid playerId, ILifetime effect, GravediggerView view)
            {
                try
                {
                    await view.PlaySettle(effect).SuppressCancellationThrow();
                }
                finally
                {
                    if (_activeSettles.TryGetValue(playerId, out var current) == true && current == effect)
                        _activeSettles.Remove(playerId);

                    effect.Terminate();
                }
            }
        }
    }
}
