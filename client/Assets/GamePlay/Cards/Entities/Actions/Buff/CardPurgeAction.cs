using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;
using Shared;
using UnityEngine;

namespace GamePlay.Cards
{
    public class CardPurgeAction : ICardAction
    {
        public CardPurgeAction(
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

            var payload = new CardUsePayload.Purge()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Purge>
        {
            public Snapshot(IBoardCellsAnimator animator, IGameContext context, ICardVfxFactory factory)
            {
                _animator = animator;
                _context = context;
                _factory = factory;
            }

            private readonly IBoardCellsAnimator _animator;
            private readonly IGameContext _context;
            private readonly ICardVfxFactory _factory;

            public async UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Purge payload)
            {
                lifetime.Token.ThrowIfCancellationRequested();

                // The individual EffectRemoved records follow CardUse. Highlight and pulse affected cells once.
                var board = _context.GetPlayer(payload.TargetPlayer).Board;
                var timeline = new PurgeTimeline(board, _animator, payload);

                await timeline.Select(lifetime);

                if (timeline.End == 0)
                    return;

                var prefab = GamePlayPrefabs.Purge;
                var effect = lifetime.Child();

                try
                {
                    await Take().Play(effect, timeline, Take);
                }
                finally
                {
                    effect.Terminate();
                }

                PurgeView Take() => _factory.Create(effect, prefab, Vector2.zero);
            }
        }
    }
}
