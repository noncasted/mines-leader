using System.Security.Claims;
using Benchmarks;
using BlazorBlueprint.Components;
using Console;
using Console.Home;
using Cluster.Discovery;
using Cluster.State;
using Console.Monitoring;
using Game.ClientTelemetry;
using Game.MatchMetrics;
using Infrastructure.Telemetry;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.Cookies;
using Microsoft.AspNetCore.DataProtection;
using Microsoft.Extensions.FileProviders;
using Orchestration;

namespace ConsoleGateway;

// The host of the console role (the admin UI): the separate service (Services/ConsoleGateway) runs it alone, a
// monolith next to the other roles. The UI and its static files come from this library (StaticWebAssetBasePath "/").
public static class ConsoleHost
{
    public static WebApplication Build(WebApplicationOptions options)
    {
        var builder = WebApplication.CreateBuilder(options);

        builder.SetupConsole();
        builder.Services.Configure<ServiceRoleIcons>(options => {
            options.Icons[GameRoles.Meta] = "users";
            options.Icons[GameRoles.Game] = "gamepad-2";
            options.Icons[GameRoles.Silo] = "database";
            options.Icons[GameRoles.Console] = "monitor";
        });
        builder.AddConsoleGameFlag(new ConsoleGameFlag
        {
            Name = GameFlagNames.Matchmaking,
            Label = "Matchmaking",
            Description = "Allow the matchmaking loop to create new matches",
            StatusLabel = "Matchmaking"
        });
        builder.AddConsoleGameFlag(new ConsoleGameFlag
        {
            Name = GameFlagNames.SnapshotDiffGuard,
            Label = "Snapshot Diff Guard",
            Description = "Validate snapshot records against pre/post game state; throws on drift (tests/dev)",
            StatusLabel = "Snapshot Diff Guard"
        });
        builder.AddConsoleGameFlag(new ConsoleGameFlag
        {
            Name = GameFlagNames.Cheats,
            Label = "Cheats",
            Description = "Allow cheat commands and the oracle of the agent observation; game servers outside Development refuse them anyway",
            StatusLabel = "Cheats"
        });
        builder.AddConsoleInfrastructureCard(new ConsoleInfrastructureCard
        {
            Icon = "flask-conical",
            Title = "Benchmarks",
            Description = "Run benchmarks and track performance over time",
            Target = GameConsoleConstants.Pages.Benchmarks
        });
        builder.AddCommonConsoleComponents();
        builder.AddClientTelemetryReader();

        // The backend trace of a startup record: the Aspire dashboard of the local AppHost in Development, the
        // VictoriaTraces of the observability stack in the deploy (BackendTraces:Url, the compose).
        if (builder.Environment.IsDevelopment())
        {
            var aspireDashboard = builder.Configuration.GetSection("AspireDashboard");

            if (aspireDashboard.Exists() == true)
                builder.AddConsoleAspireDashboardTraces(aspireDashboard);
        }
        else
        {
            builder.AddConsoleVictoriaTraces(builder.Configuration.GetSection("BackendTraces"));
        }

        builder.AddMatchMetricsReader();
        builder.Services.AddBlazorBlueprintComponents();
        builder.AddConsoleInfrastructure(new ConsoleInfrastructureOptions
        {
            // Write JSON of the infrastructure options: only next to the sources (a published container has no such folder).
            CoordinatorConfigFolder = builder.Environment.IsDevelopment()
                ? Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "Coordinator")
                : null
        });

        // A fixed name isolates the keyring by purpose instead of by the content root (/app of the service,
        // /app/hosts/Console of a monolith): the console-keys volume decrypts the cookies of either mode.
        builder.Services.AddDataProtection().SetApplicationName("mines-leader-console");

        // Empty / development token: authentication off, Development only; any other environment fails here.
        var consoleAccess = builder.AddConsoleAccess();
        var authEnabled = consoleAccess.IsEnabled;

        if (authEnabled)
        {
            builder.Services.AddAuthentication(CookieAuthenticationDefaults.AuthenticationScheme)
                   .AddCookie(options => {
                       options.LoginPath = ConsoleConstants.Pages.Login;
                       options.Cookie.Name = "Console.Auth";
                       options.Cookie.HttpOnly = true;
                       options.Cookie.SameSite = SameSiteMode.Strict;
                       options.ExpireTimeSpan = TimeSpan.FromDays(30);
                   });
            builder.Services.AddAuthorization();
        }

        var app = builder.Build();

        if (!app.Environment.IsDevelopment())
        {
            app.UseExceptionHandler("/Error");
            app.UseHsts();
        }

        app.UseHttpsRedirection();

        // Card icons are copied into the build/publish output as `card-icons` (see the service and Monolith csproj),
        // so the path resolves the same way locally and in the container.
        var cardIconsPath = Path.Combine(AppContext.BaseDirectory, "card-icons");

        // PhysicalFileProvider throws on a missing directory — that must not kill the console.
        if (Directory.Exists(cardIconsPath))
        {
            app.UseStaticFiles(new StaticFileOptions
            {
                FileProvider = new PhysicalFileProvider(cardIconsPath),
                RequestPath = "/card-icons"
            });
        }
        else
        {
            app.Logger.LogWarning("[Console] Card icons directory not found at {CardIconsPath}, /card-icons disabled", cardIconsPath);
        }

        if (authEnabled)
        {
            app.Logger.LogInformation("[Console] Auth enabled");

            app.UseAuthentication();
            app.UseAuthorization();

            app.Use(async (context, next) => {
                var path = context.Request.Path.Value ?? "";
                var isLoginPath = path.StartsWith("/login", StringComparison.OrdinalIgnoreCase);
                var isStaticPath = path.StartsWith("/_") || path.StartsWith("/css") || path.StartsWith("/styles") || path.StartsWith("/card-icons");
                var isHealthPath = TelemetryInstrumentation.IsHealthCheck(path);

                if (!isStaticPath && !isLoginPath && !isHealthPath && context.User.Identity?.IsAuthenticated != true)
                {
                    context.Response.Redirect(ConsoleConstants.Pages.Login);
                    return;
                }

                await next();
            });
        }
        else
        {
            app.Logger.LogInformation("[Console] Auth disabled (Development, default token)");
        }

        app.UseAntiforgery();
        app.MapStaticAssets();

        if (authEnabled)
        {
            app.MapGet("/login", async (HttpContext context, string? token) => {
                if (consoleAccess.IsValid(token))
                {
                    var claims = new List<Claim> { new(ClaimTypes.Name, "admin") };
                    var identity = new ClaimsIdentity(claims, CookieAuthenticationDefaults.AuthenticationScheme);

                    await context.SignInAsync(CookieAuthenticationDefaults.AuthenticationScheme,
                        new ClaimsPrincipal(identity));
                    context.Response.Redirect("/");
                    return;
                }

                context.Response.ContentType = "text/html; charset=utf-8";
                var errorHtml = !string.IsNullOrEmpty(token) ? """<div class="error">Invalid token</div>""" : "";

                await context.Response.WriteAsync($$"""
                                                    <!DOCTYPE html>
                                                    <html lang="en" class="dark">
                                                    <head>
                                                        <meta charset="utf-8"/>
                                                        <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
                                                        <title>Console — Login</title>
                                                        <style>
                                                            * { margin: 0; padding: 0; box-sizing: border-box; }
                                                            body { font-family: system-ui, -apple-system, sans-serif; background: #0a0a0a; color: #fafafa; display: flex; align-items: center; justify-content: center; min-height: 100vh; }
                                                            .card { background: #141414; border: 1px solid #262626; border-radius: 12px; padding: 2rem; width: 100%; max-width: 400px; }
                                                            h1 { font-size: 1.5rem; margin-bottom: 0.5rem; }
                                                            .subtitle { color: #a1a1aa; font-size: 0.875rem; margin-bottom: 1.5rem; }
                                                            label { display: block; font-size: 0.875rem; font-weight: 500; margin-bottom: 0.5rem; }
                                                            input { width: 100%; padding: 0.625rem 0.75rem; background: #0a0a0a; border: 1px solid #262626; border-radius: 8px; color: #fafafa; font-size: 0.875rem; outline: none; }
                                                            input:focus { border-color: #3b82f6; }
                                                            button { width: 100%; padding: 0.625rem; background: #3b82f6; color: white; border: none; border-radius: 8px; font-size: 0.875rem; font-weight: 500; cursor: pointer; margin-top: 1rem; }
                                                            button:hover { background: #2563eb; }
                                                            .error { color: #ef4444; font-size: 0.875rem; margin-bottom: 1rem; }
                                                        </style>
                                                    </head>
                                                    <body>
                                                        <div class="card">
                                                            <h1>Console</h1>
                                                            <p class="subtitle">Enter access token to continue</p>
                                                            {{errorHtml}}
                                                            <form method="get" action="/login">
                                                                <label for="token">Token</label>
                                                                <input type="password" id="token" name="token" placeholder="Enter token..." autofocus required />
                                                                <button type="submit">Sign in</button>
                                                            </form>
                                                        </div>
                                                    </body>
                                                    </html>
                                                    """);
            });
        }

        // Benchmarks are opt-in (Benchmarks:Enabled, Development only): without them the API is not mapped.
        if (app.Services.GetRequiredService<BenchmarksAvailability>().IsEnabled == true)
            app.AddBenchmarkEndpoints();

        app.MapDefaultEndpoints();

        app.MapRazorComponents<App>()
           .AddInteractiveServerRenderMode()
           .AddAdditionalAssemblies(typeof(Home).Assembly, typeof(global::Console.Infrastructure.InfrastructureDashboard).Assembly);

        return app;
    }
}
