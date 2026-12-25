using Shared;

namespace Game.Session;

public class CampaignMatchOptions
{
    public required int StageId { get; init; }
    public required BotProfile BotProfile { get; init; }
    public required int OpponentHealth { get; init; }
    public required string OpponentName { get; init; }
}
