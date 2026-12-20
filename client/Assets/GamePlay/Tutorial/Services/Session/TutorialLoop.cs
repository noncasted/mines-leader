using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Loop;
using Internal;

namespace GamePlay.Tutorial
{
    public interface ITutorialLoop
    {
        UniTask Process(IReadOnlyLifetime lifetime);
    }

    public sealed class TutorialLoop : ITutorialLoop
    {
        public TutorialLoop(
            TutorialPlayerFactory factory,
            TutorialRound round,
            IEventLoop events,
            ICellsSelection selection,
            ICellFlagAction flag,
            ICellOpenAction open,
            TutorialOverlay overlay,
            TutorialGuidance guidance)
        {
            _factory = factory;
            _round = round;
            _events = events;
            _selection = selection;
            _flag = flag;
            _open = open;
            _overlay = overlay;
            _guidance = guidance;
        }

        private readonly TutorialPlayerFactory _factory;
        private readonly TutorialRound _round;
        private readonly IEventLoop _events;
        private readonly ICellsSelection _selection;
        private readonly ICellFlagAction _flag;
        private readonly ICellOpenAction _open;
        private readonly TutorialOverlay _overlay;
        private readonly TutorialGuidance _guidance;

        public async UniTask Process(IReadOnlyLifetime lifetime)
        {
            var player = await _factory.Create(lifetime);
            _round.Start(player);
            _events.RunCustom<ILocalPlayerCreated>(lifetime, (listener, lt) => listener.OnLocalPlayer(lt, player));

            _selection.Start(lifetime);
            _flag.Start(lifetime);
            _open.Start(lifetime);
            _overlay.Show();

            await _guidance.Show(lifetime, _round.Scenario);
        }
    }
}
