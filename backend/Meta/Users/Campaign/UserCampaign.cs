using Cluster.Configs;
using Infrastructure;
using Infrastructure.State;
using Microsoft.Extensions.Logging;
using Shared;

namespace Meta.Users;

public interface IUserCampaign : IUserGrain, IUserProjectionSource
{
    [Transaction]
    Task<bool> IsStageUnlocked(int stageId);

    [Transaction]
    Task CompleteStage(int stageId);

    [Transaction]
    Task<IReadOnlyList<CardType>> GetRewardOptions(int stageId);

    [Transaction]
    Task<bool> ClaimReward(int stageId, CardType card);

    [Transaction]
    Task MarkCutsceneWatched(int cutsceneId);

    [Transaction]
    Task<UserCampaignState> GetState();

    [Transaction]
    Task Reset();
}

public class UserCampaign : UserGrain, IUserCampaign
{
    public UserCampaign(
        [EventState] EventState<UserCampaignState> state,
        ICampaignConfig campaignConfig,
        ICardConfigs cardConfigs,
        ILogger<UserCampaign> logger)
    {
        _state = state;
        _campaignConfig = campaignConfig;
        _cardConfigs = cardConfigs;
        _logger = logger;
    }

    private const int RewardOptionsCount = 3;

    private readonly EventState<UserCampaignState> _state;
    private readonly ICampaignConfig _campaignConfig;
    private readonly ICardConfigs _cardConfigs;
    private readonly ILogger<UserCampaign> _logger;

    public async Task<bool> IsStageUnlocked(int stageId)
    {
        if (_campaignConfig.Value.GetStage(stageId) == null)
            return false;

        var state = await _state.Read();
        return state.IsStageUnlocked(stageId);
    }

    public async Task CompleteStage(int stageId)
    {
        var stage = _campaignConfig.Value.GetStage(stageId);
        if (stage == null)
            throw new ArgumentOutOfRangeException(nameof(stageId), stageId, "Unknown campaign stage");

        var state = await _state.Read();
        var alreadyCompleted = state.IsStageCompleted(stageId);
        var hasRewardEntry = state.FindReward(stageId) != null;

        if (alreadyCompleted && (stage.HasCardReward == false || hasRewardEntry))
            return;

        state = await _state.Apply(new UserCampaignEvents.StageCompleted(stageId, stage.HasCardReward));
        await this.SendProjection(state);

        _logger.LogInformation(
            "[User] [Campaign] User {Id} completed campaign stage {StageId} ({Opponent})",
            this.GetPrimaryKey(), stageId, stage.OpponentName);
    }

    public async Task<IReadOnlyList<CardType>> GetRewardOptions(int stageId)
    {
        var userId = this.GetPrimaryKey();
        var state = await _state.Read();
        var entry = state.FindReward(stageId);

        if (entry == null || entry.Claimed)
            return Array.Empty<CardType>();

        if (entry.RewardOptions.Count > 0)
            return entry.RewardOptions.ToList();

        var stage = _campaignConfig.Value.GetStage(stageId);
        if (stage == null || stage.HasCardReward == false)
            return Array.Empty<CardType>();

        var owned = await Grains.GetGrain<IUserCards>(userId).GetAll();
        var options = PickRewardCards(stage.RewardPool, owned);

        if (options.Count == 0)
        {
            _logger.LogInformation(
                "[User] [Campaign] User {Id} has no cards left to unlock for stage {StageId}",
                userId, stageId);

            await ApplyClaimed(stageId, null);
            return Array.Empty<CardType>();
        }

        state = await _state.Apply(new UserCampaignEvents.RewardOffered(stageId, options));

        _logger.LogInformation(
            "[User] [Campaign] User {Id} offered [{Options}] for stage {StageId}",
            userId, string.Join(", ", options), stageId);

        return state.FindReward(stageId)!.RewardOptions.ToList();
    }

    public async Task<bool> ClaimReward(int stageId, CardType card)
    {
        var userId = this.GetPrimaryKey();
        var state = await _state.Read();
        var entry = state.FindReward(stageId);

        if (entry == null || entry.Claimed)
            return false;

        if (entry.RewardOptions.Contains(card) == false)
        {
            _logger.LogWarning(
                "[User] [Campaign] User {Id} tried to claim {Card} outside stage {StageId} options",
                userId, card, stageId);

            return false;
        }

        await Grains.GetGrain<IUserCards>(userId).AddCard(card);
        await ApplyClaimed(stageId, card);

        _logger.LogInformation(
            "[User] [Campaign] User {Id} claimed {Card} for stage {StageId}",
            userId, card, stageId);

        return true;
    }

    public async Task MarkCutsceneWatched(int cutsceneId)
    {
        if (cutsceneId <= 0)
            throw new ArgumentOutOfRangeException(nameof(cutsceneId), cutsceneId, "Cutscene id must be positive");

        var state = await _state.Read();
        if (state.WatchedCutscenes.Contains(cutsceneId))
            return;

        state = await _state.Apply(new UserCampaignEvents.CutsceneWatched(cutsceneId));
        await this.SendProjection(state);
    }

    public Task<UserCampaignState> GetState()
    {
        return _state.Read();
    }

    public async Task Reset()
    {
        var state = await _state.Apply(new UserCampaignEvents.Reset());
        await this.SendProjection(state);
    }

    public async Task<IProjectionPayload> GetProjection()
    {
        var state = await _state.Read();
        return state;
    }

    private async Task ApplyClaimed(int stageId, CardType? card)
    {
        var state = await _state.Apply(new UserCampaignEvents.RewardClaimed(stageId, card));
        await this.SendProjection(state);
    }

    private IReadOnlyList<CardType> PickRewardCards(
        IReadOnlyList<CardType> curatedPool,
        IReadOnlyCollection<CardType> ownedCards)
    {
        var random = new Random();
        var ownedSet = new HashSet<CardType>(ownedCards);
        var allConfigs = _cardConfigs.Value.All;

        var pool = curatedPool
                   .Distinct()
                   .Where(card => card != CardType.Dud)
                   .Where(card => ownedSet.Contains(card) == false)
                   .Where(card => allConfigs.ContainsKey(card))
                   .ToList();

        var picked = new List<CardType>(RewardOptionsCount);

        while (picked.Count < RewardOptionsCount && pool.Count > 0)
        {
            var index = random.Next(pool.Count);
            picked.Add(pool[index]);
            pool.RemoveAt(index);
        }

        if (picked.Count < RewardOptionsCount)
        {
            var excluded = new HashSet<CardType>(ownedSet);
            foreach (var card in picked)
                excluded.Add(card);

            var fallback = AchievementRewardPicker.PickCards(
                _cardConfigs.Value,
                excluded,
                Array.Empty<CardGroup>(),
                random,
                RewardOptionsCount - picked.Count);

            picked.AddRange(fallback);
        }

        return picked;
    }
}
