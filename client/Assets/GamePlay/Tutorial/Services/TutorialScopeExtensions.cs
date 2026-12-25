using Cysharp.Threading.Tasks;
using GamePlay.Background;
using GamePlay.Boards;
using GamePlay.Cards;
using GamePlay.Loop;
using GamePlay.Services;
using GamePlay.UI;
using Internal;
using Meta;

namespace GamePlay.Tutorial
{
    public static class TutorialScopeExtensions
    {
        public static UniTask<ILoadedScope> LoadTutorial(this IServiceScopeLoader loader, ILoadedScope parent)
        {
            var options = new ScopeLoadOptions(parent, Construct)
                .WithRuntimeScene("Tutorial_Services");

            return loader.Load(options);
        }

        [ContainerScopeParent(typeof(MetaScopeExtensions), nameof(MetaScopeExtensions.Construct))]
        public static UniTask Construct(IScopeBuilder builder)
        {
            builder.RequestGamePlayContent();
            builder.AddBoardInteractions()
                   .AddCardServices()
                   .AddGameBackground();

            builder.Register<CellMultipleOpenAction>()
                   .As<ICellMultipleOpenAction>();

            builder.Injectable<ZipZapLine>();

            builder.Register<GameContext>()
                   .As<IGameContext>();
            builder.Register<TutorialRound>()
                   .As<IGameRound>()
                   .AsSelf();
            builder.Register<TutorialInput>()
                   .As<IGameInput>()
                   .As<ICellsSelection>();
            builder.Register<TutorialRequests>()
                   .As<IGameActionRequests>()
                   .AsSelf();
            builder.Register<BoardSnapshotHandler>();
            builder.Register<CardActionSnapshotHandler>();

            builder.Register<GameRoundVisuals>()
                   .As<IRoundChanged>()
                   .As<IMatchCompleted>();
            builder.Register<RoundSkipButton>()
                   .As<IGameStarted>();
            builder.Register<RoundTimer>()
                   .As<IGameStarted>();
            builder.Register<BoardMinesCounterView>()
                   .As<IGameStarted>();

            builder.Register<GameInfoOverlay>()
                   .As<IGameInfoOverlay>();
            builder.Register<CardDropTarget>()
                   .As<ICardDropTarget>()
                   .As<IScopeSetup>();
            builder.Register<TutorialOverlay>();
            builder.Register<TutorialGuidance>();
            builder.Register<TutorialPlayerFactory>();
            builder.Register<TutorialLoop>()
                   .As<ITutorialLoop>();

            var field = builder.FindOrLoadSceneWithServices(Scenes.GameField);
            var overlay = builder.FindOrLoadSceneWithServices(Scenes.GameOverlay);
            return UniTask.WhenAll(field, overlay);
        }
    }
}
