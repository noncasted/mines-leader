using System;
using Cysharp.Threading.Tasks;
using Internal;
using Shared;
using UnityEngine;

namespace Meta
{
    public static class BackendEndpoints
    {
        private static readonly ILog _log = Logs.Of(typeof(BackendEndpoints));

        extension(IMetaBackend backend)
        {
            // Queues the player; the result comes later as a MatchResult projection with this requestId.
            public UniTask SearchGame(GameMatchType type, Guid requestId)
            {
                return backend.ExecuteCommand(new SharedMatchmaking.SearchMatch()
                {
                    Type = type,
                    RequestId = requestId
                });
            }

            public UniTask CancelSearch()
            {
                return backend.ExecuteCommand(new SharedMatchmaking.CancelSearch());
            }

            // The session is created inside the command and comes as its response.
            public UniTask<SharedMatchmaking.MatchResult> CreateGame()
            {
                return backend.Connection.Writer.WriteRequest<SharedMatchmaking.MatchResult>(
                    new SharedMatchmaking.Create());
            }

            public UniTask<SharedMatchmaking.MatchResult> CreateGameWithBot(
                GameMatchType type,
                AgentMatchFixture fixture = null)
            {
                return backend.Connection.Writer.WriteRequest<SharedMatchmaking.MatchResult>(
                    new SharedMatchmaking.CreateWithBot()
                    {
                        Type = type,
                        Fixture = fixture
                    });
            }

            public UniTask<SharedMatchmaking.LobbyResult> SearchLobby()
            {
                return backend.Connection.Writer.WriteRequest<SharedMatchmaking.LobbyResult>(
                    new SharedMatchmaking.SearchLobby());
            }

            public UniTask<SharedPrivateLobby.CreateResponse> CreatePrivateLobby(
                GameMatchType type)
            {
                return backend.Connection.Writer.WriteRequest<SharedPrivateLobby.CreateResponse>(
                    new SharedPrivateLobby.CreateRequest
                    {
                        Type = type
                    });
            }

            public UniTask CancelPrivateLobby()
            {
                return backend.ExecuteCommand(new SharedPrivateLobby.CancelRequest());
            }

            public UniTask<SharedPrivateLobby.JoinResponse> JoinPrivateLobby(
                string code)
            {
                return backend.Connection.Writer.WriteRequest<SharedPrivateLobby.JoinResponse>(
                    new SharedPrivateLobby.JoinRequest
                    {
                        Code = code
                    });
            }

            public UniTask<SharedBackendUser.MatchHistoryResponse> GetMatchHistory(
                int count)
            {
                return backend.Connection.Writer.WriteRequest<SharedBackendUser.MatchHistoryResponse>(
                    new SharedBackendUser.MatchHistoryRequest { Count = count });
            }

            public UniTask<SharedBackendUser.MatchDetailsResponse> GetMatchDetails(
                Guid matchId)
            {
                return backend.Connection.Writer.WriteRequest<SharedBackendUser.MatchDetailsResponse>(
                    new SharedBackendUser.MatchDetailsRequest { MatchId = matchId });
            }

            public UniTask<SharedBackendUser.AchievementRewardOptionsResponse> GetAchievementRewardOptions(
                InGameAchievementType type,
                int tier)
            {
                return backend.Connection.Writer.WriteRequest<SharedBackendUser.AchievementRewardOptionsResponse>(
                    new SharedBackendUser.AchievementRewardOptionsRequest
                    {
                        Type = type,
                        Tier = tier
                    });
            }

            public async UniTask<bool> ClaimAchievementReward(
                InGameAchievementType type,
                int tier,
                CardType card)
            {
                var response = await backend.Connection.Writer.WriteRequest<EmptyResponse>(
                    new SharedBackendUser.ClaimAchievementRewardRequest
                    {
                        Type = type,
                        Tier = tier,
                        Card = card
                    });

                // A reward the rules refuse is EmptyResponse.Fail; a failed command throws (IConnectionWriter.WriteRequest).
                if (response.HasError == true)
                    _log.Error("Claim achievement reward failed: {Message}", response.Message);

                return response.HasError == false;
            }

            public UniTask<SharedMatchmaking.MatchResult> StartCampaignStage(int stageId)
            {
                return backend.Connection.Writer.WriteRequest<SharedMatchmaking.MatchResult>(
                    new SharedCampaign.StartStageRequest
                    {
                        StageId = stageId
                    });
            }

            public UniTask<SharedCampaign.RewardOptionsResponse> GetCampaignRewardOptions(int stageId)
            {
                return backend.Connection.Writer.WriteRequest<SharedCampaign.RewardOptionsResponse>(
                    new SharedCampaign.RewardOptionsRequest
                    {
                        StageId = stageId
                    });
            }

            public async UniTask<bool> ClaimCampaignReward(int stageId, CardType card)
            {
                var response = await backend.Connection.Writer.WriteRequest<EmptyResponse>(
                    new SharedCampaign.ClaimRewardRequest
                    {
                        StageId = stageId,
                        Card = card
                    });

                if (response.HasError == true)
                    _log.Error("Claim campaign reward failed: {Message}", response.Message);

                return response.HasError == false;
            }

            public UniTask MarkCampaignCutsceneWatched(int cutsceneId)
            {
                return backend.ExecuteCommand(new SharedCampaign.MarkCutsceneWatchedRequest
                {
                    CutsceneId = cutsceneId
                });
            }

            // Throws when the command fails on the server (NetworkRequestException), on a timeout or a lost connection
            // (see IConnectionWriter.WriteRequest), and on a refusal (EmptyResponse.Fail): the caller must not go on
            // waiting for a result the server will not send.
            public async UniTask ExecuteCommand<TRequest>(TRequest request)
                where TRequest : INetworkContext
            {
                var response = await backend.Connection.Writer.WriteRequest<EmptyResponse>(request);

                if (response.HasError == true)
                    throw new InvalidOperationException(
                        $"Request {ErrorResponse.Describe(request)} is refused by the server: {response.Message}");
            }
        }
    }
}