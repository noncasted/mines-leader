using Cluster.Configs;
using Infrastructure;
using Meta.Matches;
using Meta.Users;
using MetaGateway.UserFlow.Commands;
using MetaGateway.UserFlow.Connection;
using Shared;

namespace MetaGateway.UserFlow;

public static class CampaignCommandsExtensions
{
    public static IHostApplicationBuilder AddCampaignCommands(this IHostApplicationBuilder builder)
    {
        builder.AddUserCommand<CampaignCommands.StartStage>();
        builder.AddUserCommand<CampaignCommands.GetRewardOptions>();
        builder.AddUserCommand<CampaignCommands.ClaimReward>();
        builder.AddUserCommand<CampaignCommands.MarkCutsceneWatched>();
        return builder;
    }
}

public static class CampaignCommands
{
    public class StartStage : UserCommand<SharedCampaign.StartStageRequest>
    {
        public StartStage(
            IOrleans orleans,
            ICampaignConfig campaignConfig,
            IMatchFactory matchFactory)
        {
            _orleans = orleans;
            _campaignConfig = campaignConfig;
            _matchFactory = matchFactory;
        }

        private readonly IOrleans _orleans;
        private readonly ICampaignConfig _campaignConfig;
        private readonly IMatchFactory _matchFactory;

        protected override async Task<INetworkContext> Execute(
            IUserSession session,
            SharedCampaign.StartStageRequest request)
        {
            var stage = _campaignConfig.Value.GetStage(request.StageId);
            if (stage == null)
                throw new InvalidOperationException($"Unknown campaign stage {request.StageId}");

            var user = _orleans.CreateUserHandle(session.UserId);
            var unlocked = await _orleans.Transactions.Run(() => user.Campaign.IsStageUnlocked(request.StageId));

            if (unlocked == false)
                throw new InvalidOperationException($"Campaign stage {request.StageId} is locked for user {session.UserId}");

            var match = await _matchFactory.CreateCampaignMatch(session.UserId, stage);
            return match.ToResult(session.UserId, Guid.Empty);
        }
    }

    public class GetRewardOptions : UserCommand<SharedCampaign.RewardOptionsRequest>
    {
        public GetRewardOptions(IOrleans orleans)
        {
            _orleans = orleans;
        }

        private readonly IOrleans _orleans;

        protected override async Task<INetworkContext> Execute(
            IUserSession session,
            SharedCampaign.RewardOptionsRequest request)
        {
            var user = _orleans.CreateUserHandle(session.UserId);
            var options = await _orleans.Transactions.Run(() => user.Campaign.GetRewardOptions(request.StageId));

            return new SharedCampaign.RewardOptionsResponse
            {
                StageId = request.StageId,
                Options = options.ToList()
            };
        }
    }

    public class ClaimReward : UserCommand<SharedCampaign.ClaimRewardRequest>
    {
        public ClaimReward(IOrleans orleans)
        {
            _orleans = orleans;
        }

        private readonly IOrleans _orleans;

        protected override async Task<INetworkContext> Execute(
            IUserSession session,
            SharedCampaign.ClaimRewardRequest request)
        {
            var user = _orleans.CreateUserHandle(session.UserId);
            var claimed = await _orleans.Transactions.Run(
                () => user.Campaign.ClaimReward(request.StageId, request.Card));

            if (claimed == false)
                return EmptyResponse.Fail($"Reward {request.Card} is not available for campaign stage {request.StageId}");

            return EmptyResponse.Ok;
        }
    }

    public class MarkCutsceneWatched : UserCommand<SharedCampaign.MarkCutsceneWatchedRequest>
    {
        public MarkCutsceneWatched(IOrleans orleans)
        {
            _orleans = orleans;
        }

        private readonly IOrleans _orleans;

        protected override async Task<INetworkContext> Execute(
            IUserSession session,
            SharedCampaign.MarkCutsceneWatchedRequest request)
        {
            var user = _orleans.CreateUserHandle(session.UserId);
            await _orleans.Transactions.Run(() => user.Campaign.MarkCutsceneWatched(request.CutsceneId));
            return EmptyResponse.Ok;
        }
    }
}
