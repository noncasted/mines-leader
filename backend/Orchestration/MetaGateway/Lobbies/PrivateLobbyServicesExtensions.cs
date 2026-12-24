using Common.Extensions;
using MetaGateway.UserFlow;

namespace MetaGateway.Lobbies;

public static class PrivateLobbyServicesExtensions
{
    public static IHostApplicationBuilder AddPrivateLobbyServices(this IHostApplicationBuilder builder)
    {
        builder.Services.Add<OrleansUserNameLookup>()
               .As<IUserNameLookup>();

        builder.Services.Add<PrivateLobbies>()
               .As<IPrivateLobbies>();

        builder.AddUserCommand<PrivateLobbyCommands.Create>();
        builder.AddUserCommand<PrivateLobbyCommands.Cancel>();
        builder.AddUserCommand<PrivateLobbyCommands.Join>();

        return builder;
    }
}
