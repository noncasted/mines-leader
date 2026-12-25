using Cysharp.Threading.Tasks;
using Global.Audio;
using Global.Cameras;
using Global.UI;
using Internal;
using Menu.Campaign;
using Menu.Lobby;
using Menu.Play;
using Meta;

namespace Menu.Common
{
    public interface IMenuLoop
    {
        UniTask<GameLoadData> Process(IReadOnlyLifetime lifetime);
    }

    public class MenuLoop : IMenuLoop
    {
        public MenuLoop(
            IGlobalCamera globalCamera,
            ILoadingScreen loadingScreen,
            IMenuPlay play,
            IMenuCampaignMap campaignMap,
            IMenuLobby lobby,
            IMetaState metaState,
            IEventLoop eventLoop,
            IAudioPlayer audioPlayer,
            IStartupAssetsPreload startupAssets)
        {
            _globalCamera = globalCamera;
            _loadingScreen = loadingScreen;
            _play = play;
            _campaignMap = campaignMap;
            _lobby = lobby;
            _metaState = metaState;
            _eventLoop = eventLoop;
            _audioPlayer = audioPlayer;
            _startupAssets = startupAssets;
        }

        private readonly IGlobalCamera _globalCamera;
        private readonly ILoadingScreen _loadingScreen;
        private readonly IMenuPlay _play;
        private readonly IMenuCampaignMap _campaignMap;
        private readonly IMenuLobby _lobby;
        private readonly IMetaState _metaState;
        private readonly IEventLoop _eventLoop;
        private readonly IAudioPlayer _audioPlayer;
        private readonly IStartupAssetsPreload _startupAssets;

        public async UniTask<GameLoadData> Process(IReadOnlyLifetime lifetime)
        {
            var completion = new UniTaskCompletionSource<GameLoadData>();
            _play.GameRequested.Advise(lifetime, data => {
                _lobby.CancelLobby(showNotification: false);
                completion.TrySetResult(data);
            });
            _campaignMap.GameRequested.Advise(lifetime, data => {
                _lobby.CancelLobby(showNotification: false);
                completion.TrySetResult(data);
            });
            _lobby.GameRequested.Advise(lifetime, data => completion.TrySetResult(data));

            // The menu loads in parallel with the meta: authorization, projections and registries may not be done yet.
            // The span is parallel - the meta branches are still writing their measurements meanwhile.
            await GameProfiler.Concurrent("Wait meta").Track(_metaState.IsReady.WaitTrue(lifetime));

            using (GameProfiler.Scope("Meta setup completed"))
                _eventLoop.RunCustom<IMetaSetupCompleted>(lifetime, static (l, lt) => l.OnMetaSetupCompleted(lt));

            _loadingScreen.Hide();
            _globalCamera.Disable();
            // The music comes in a bundle of its own after the start: it plays as soon as it is loaded.
            _startupAssets.IsMusicLoaded.View(lifetime, isLoaded => {
                if (isLoaded == true)
                    _audioPlayer.PlayLoopMusic(MusicAudio.GameMusic, 0f);
            });

            // The menu is built from the meta data and now waits for the player: nothing left to measure.
            GameProfiler.Finish();

            return await completion.Task;
        }
    }
}
