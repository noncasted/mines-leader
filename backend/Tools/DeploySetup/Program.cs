using DeploySetup;
using Microsoft.Extensions.Configuration;

#pragma warning disable FWR012 // Standalone CLI migration tool: stdout is the logging sink
System.Console.WriteLine("[DeploySetup] Starting idempotent database migrations");
#pragma warning restore FWR012

var configuration = new ConfigurationManager();

configuration.AddEnvironmentVariables();

var connectionFromCli = args.FirstOrDefault(a => a.StartsWith("--connection="))?.Substring("--connection=".Length);

if (connectionFromCli != null)
{
    configuration.AddInMemoryCollection(new Dictionary<string, string?>
    {
        ["ConnectionStrings:postgres"] = connectionFromCli,
        ["postgres"] = connectionFromCli,
    });
}

try
{
    await PostResourcesSetup.Run(configuration);
}
catch (Exception e)
{
    // A failed migration must stop the deploy: compose starts the silo only after a zero exit code.
    System.Console.Error.WriteLine($"[DeploySetup] Failed: {e}");
    return 1;
}

#pragma warning disable FWR012 // Standalone CLI migration tool: stdout is the logging sink
System.Console.WriteLine("[DeploySetup] Done");
#pragma warning restore FWR012
return 0;
