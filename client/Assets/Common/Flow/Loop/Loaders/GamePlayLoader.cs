using System;
using Cysharp.Threading.Tasks;
using GamePlay.Loop;
using GamePlay.Tutorial;
using Global.Cameras;
using Global.UI;
using Internal;
using Shared;

namespace Flow.Loop
{
    public interface IGamePlayLoader
    {
        UniTask<IGameEndTransition> LoadMatch(SharedMatchmaking.MatchResult session);
        UniTask LoadTutorial();
    }

    public class GamePlayLoader : IGamePlayLoader
    {
        public GamePlayLoader(
            IGameLoopScopeLoader scopeLoader,
            IGlobalCamera globalCamera,
            ILoadingScreen loadingScreen)
        {
            _scopeLoader = scopeLoader;
            _globalCamera = globalCamera;
            _loadingScreen = loadingScreen;
        }

        private readonly IGameLoopScopeLoader _scopeLoader;
        private readonly IGlobalCamera _globalCamera;
        private readonly ILoadingScreen _loadingScreen;

        public async UniTask<IGameEndTransition> LoadMatch(SharedMatchmaking.MatchResult session)
        {
            var scope = await LoadScope("GamePlay", (loader, parent) => loader.LoadPvp(parent, session));
            var loop = scope.Container.Resolve<IGamePlayLoop>();
            return await loop.Process(scope.Lifetime, session);
        }

        public async UniTask LoadTutorial()
        {
            var scope = await LoadScope("Tutorial", TutorialScopeExtensions.LoadTutorial);
            var loop = scope.Container.Resolve<ITutorialLoop>();
            await loop.Process(scope.Lifetime);
        }

        private async UniTask<ILoadedScope> LoadScope(
            string traceName,
            Func<IServiceScopeLoader, ILoadedScope, UniTask<ILoadedScope>> load)
        {
            GameProfiler.Begin(traceName);

            ILoadedScope scope;

            using (GameProfiler.Stage("Load"))
            {
                using (GameProfiler.Scope("Loading screen"))
                    await _loadingScreen.Show();

                _globalCamera.Enable();

                scope = await _scopeLoader.Load(load);
            }

            GameProfiler.Finish();
            return scope;
        }
    }
}