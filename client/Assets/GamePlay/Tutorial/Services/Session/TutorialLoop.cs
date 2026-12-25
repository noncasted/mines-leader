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
            ICellMultipleOpenAction multipleOpen,
            TutorialOverlay overlay,
            TutorialGuidance guidance)
        {
            _factory = factory;
            _round = round;
            _events = events;
            _selection = selection;
            _flag = flag;
            _open = open;
            _multipleOpen = multipleOpen;
            _overlay = overlay;
            _guidance = guidance;
        }

        private readonly TutorialPlayerFactory _factory;
        private readonly TutorialRound _round;
        private readonly IEventLoop _events;
        private readonly ICellsSelection _selection;
        private readonly ICellFlagAction _flag;
        private readonly ICellOpenAction _open;
        private readonly ICellMultipleOpenAction _multipleOpen;
        private readonly TutorialOverlay _overlay;
        private readonly TutorialGuidance _guidance;

        public async UniTask Process(IReadOnlyLifetime lifetime)
        {
            var self = await _factory.Create(lifetime);
            var opponent = await _factory.CreateOpponent(lifetime);
            _round.Start(lifetime, self, opponent);
            _events.RunCustom<ILocalPlayerCreated>(lifetime, (listener, lt) => listener.OnLocalPlayer(lt, self));
            _events.RunCustom<IRemotePlayerCreated>(lifetime, (listener, lt) => listener.OnRemotePlayer(lt, opponent));
            _events.RunCustom<IGameStarted>(lifetime, (listener, lt) => listener.OnGameStarted(lt));
            _round.SyncBoards();

            _selection.Start(lifetime);
            _flag.Start(lifetime);
            _open.Start(lifetime);
            _multipleOpen.Start(lifetime);
            _overlay.Show();

            await _guidance.Show(lifetime, _round.Scenario);
        }
    }
}
