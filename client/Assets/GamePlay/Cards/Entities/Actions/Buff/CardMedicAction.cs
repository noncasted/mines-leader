using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using Internal;
using Meta;
using Shared;

namespace GamePlay.Cards
{
    public class CardMedicAction : ICardAction
    {
        public CardMedicAction(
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

            var payload = new CardUsePayload.Medic()
            {
                Type = _type
            };

            return new CardActionResult(isDropped, payload);
        }

        public class Snapshot : ICardActionSync<CardActionSnapshot.Medic>
        {
            public Snapshot(IGameContext context, ICardConfigs configs, ICardResourceFloatingText floatingText)
            {
                _context = context;
                _configs = configs;
                _floatingText = floatingText;
            }

            private readonly IGameContext _context;
            private readonly ICardConfigs _configs;
            private readonly ICardResourceFloatingText _floatingText;

            public UniTask Sync(IReadOnlyLifetime lifetime, CardActionSnapshot.Medic payload)
            {
                var health = _context.GetPlayer(payload.TargetPlayer).Health;
                var restored = System.Math.Min(_configs.Value.Medic_Normal.Heal, health.ResultMax.Value - health.Current.Value);
                _floatingText.Show(payload.TargetPlayer, Sprites.GameUI.HealthLargeBaseFull, restored, beneficial: true);
                return UniTask.CompletedTask;
            }
        }
    }
}
