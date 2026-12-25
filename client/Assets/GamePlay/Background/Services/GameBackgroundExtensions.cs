using GamePlay.Loop;
using Internal;

namespace GamePlay.Background
{
    public static class GameBackgroundExtensions
    {
        public static IScopeBuilder AddGameBackground(this IScopeBuilder builder)
        {
            builder.AddSharedGameBackground();

            builder.Register<GameBackgroundTurnReaction>()
                   .As<IRoundChanged>()
                   .As<IMatchCompleted>();

            return builder;
        }

        public static IScopeBuilder AddTutorialBackground(this IScopeBuilder builder)
        {
            builder.AddSharedGameBackground();

            builder.Register<TutorialBackgroundTurnReaction>()
                   .As<ILocalPlayerCreated>();

            return builder;
        }

        private static void AddSharedGameBackground(this IScopeBuilder builder)
        {
            builder.Register<GameBackground>()
                   .As<IGameBackground>()
                   .As<IScopeSetup>();

            builder.Register<GameBackgroundHealthReaction>()
                   .As<ILocalPlayerCreated>()
                   .As<IRemotePlayerCreated>();

            builder.Register<GameBackgroundExplosionReaction>()
                   .As<ILocalPlayerCreated>()
                   .As<IRemotePlayerCreated>();
        }
    }
}
