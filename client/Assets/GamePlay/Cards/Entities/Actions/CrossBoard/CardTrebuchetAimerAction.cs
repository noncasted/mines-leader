using Cysharp.Threading.Tasks;
using GamePlay.Players;
using Internal;
using Meta;
using Shared;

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
            public Snapshot(ICardConfigs configs, ICardResourceFloatingText floatingText)
            {
                _configs = configs;
                _floatingText = floatingText;
            }

            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.TrebuchetAimer payload)
            {
                _floatingText.Show(payload.TargetPlayer, Sprites.CardBuffs.TrebuchetAimer, _configs.Value.TrebuchetAimer_Normal.Size);
                return UniTask.CompletedTask;
            }
        }
    }
}
