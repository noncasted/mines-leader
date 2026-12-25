using Game.Session;
using Microsoft.Extensions.DependencyInjection;

namespace Game.GamePlay;

public static class GameCommandsExtensions
{
    extension(IServiceCollection services)
    {
        public IServiceCollection AddGameCommands()
        {
            services.AddSingleton<IResponseCommand, CardUseCommand>();
            services.AddSingleton<IResponseCommand, OpenCellCommand>();
            services.AddSingleton<IResponseCommand, OpenMultipleCellsCommand>();
            services.AddSingleton<IResponseCommand, RemoveFlagAction>();
            services.AddSingleton<IResponseCommand, SetFlagAction>();
            services.AddSingleton<IResponseCommand, SkipTurn>();
            services.AddSingleton<IResponseCommand, RequestAgentObservationCommand>();
            services.AddSingleton<IResponseCommand, RequestAgentLegalPlaysCommand>();

            services.AddSingleton<ICommand, PlayerReadyCommand>();
            services.AddSingleton<ICommand, PlayerLoadedCommand>();
            services.AddSingleton<ICommand, RematchRequestCommand>();

            services.AddSingleton<GameCommandUtils>();

            return services;
        }

        // Registered in every match: a refused cheat is answered with Forbidden and logged (CheatCommand), not unknown.
        public IServiceCollection AddCheatCommands()
        {
            services.AddSingleton<IResponseCommand, CardAddCheat>();
            services.AddSingleton<IResponseCommand, CardDiscardCheat>();
            services.AddSingleton<IResponseCommand, ChangeManaCheat>();
            services.AddSingleton<IResponseCommand, ChangeMaxManaCheat>();
            services.AddSingleton<IResponseCommand, ChangeHealthCheat>();
            services.AddSingleton<IResponseCommand, ChangeMaxHealthCheat>();
            services.AddSingleton<IResponseCommand, ChangeMovesCheat>();
            services.AddSingleton<IResponseCommand, ChangeMaxMovesCheat>();
            services.AddSingleton<IResponseCommand, SetMaxManaCheat>();
            services.AddSingleton<IResponseCommand, SetMaxHealthCheat>();
            services.AddSingleton<IResponseCommand, SetMaxMovesCheat>();
            services.AddSingleton<IResponseCommand, RestoreManaCheat>();
            services.AddSingleton<IResponseCommand, RestoreHealthCheat>();
            services.AddSingleton<IResponseCommand, RestoreMovesCheat>();
            services.AddSingleton<IResponseCommand, EndMatchCheat>();

            return services;
        }
    }
}