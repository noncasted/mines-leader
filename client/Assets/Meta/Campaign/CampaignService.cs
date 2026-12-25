using System;
using System.Collections.Generic;
using System.Linq;
using Cysharp.Threading.Tasks;
using Internal;
using Shared;

namespace Meta
{
    public interface ICampaign
    {
        IViewableList<ICampaignStageState> Stages { get; }
        IViewableProperty<int> CompletedCount { get; }
        IViewableProperty<int> HighestUnlockedStageId { get; }
        IViewableProperty<int> PendingRewardStageId { get; }
        IViewableProperty<int> PendingCutsceneId { get; }

        bool ShouldReopenOnMenuReturn { get; }
        int LastPlayedStageId { get; }

        ICampaignStageState GetStage(int stageId);
        bool IsCutsceneWatched(int cutsceneId);
        void MarkReturnToCampaignMap(int stageId);
        void ConsumeMenuReturnFlag();

        UniTask<SharedMatchmaking.MatchResult> StartStage(IReadOnlyLifetime lifetime, int stageId);
        UniTask<IReadOnlyList<CardType>> GetRewardOptions(int stageId);
        UniTask<bool> ClaimReward(int stageId, CardType card);
        UniTask MarkCutsceneWatched(int cutsceneId);
    }

    public class CampaignService : ICampaign, IScopeSetup
    {
        public CampaignService(
            ICampaignConfigs configs,
            IBackendProjection<SharedCampaign.Projection> projection,
            IMetaBackend backend,
            IMetaConnection metaConnection,
            ILog<CampaignService> log)
        {
            _configs = configs;
            _projection = projection;
            _backend = backend;
            _metaConnection = metaConnection;
            _log = log;
        }

        private readonly ICampaignConfigs _configs;
        private readonly IBackendProjection<SharedCampaign.Projection> _projection;
        private readonly IMetaBackend _backend;
        private readonly IMetaConnection _metaConnection;
        private readonly ILog _log;

        private readonly ViewableList<CampaignStageState, ICampaignStageState> _stages = new();
        private readonly List<CampaignStageState> _stageStates = new();
        private readonly HashSet<int> _watchedCutscenes = new();

        private readonly ViewableProperty<int> _completedCount = new(0);
        private readonly ViewableProperty<int> _highestUnlockedStageId = new(1);
        private readonly ViewableProperty<int> _pendingRewardStageId = new(0);
        private readonly ViewableProperty<int> _pendingCutsceneId = new(0);

        private SharedCampaign.Projection _latestProjection;

        public IViewableList<ICampaignStageState> Stages => _stages;
        public IViewableProperty<int> CompletedCount => _completedCount;
        public IViewableProperty<int> HighestUnlockedStageId => _highestUnlockedStageId;
        public IViewableProperty<int> PendingRewardStageId => _pendingRewardStageId;
        public IViewableProperty<int> PendingCutsceneId => _pendingCutsceneId;

        public bool ShouldReopenOnMenuReturn { get; private set; }
        public int LastPlayedStageId { get; private set; }

        public void OnSetup(IReadOnlyLifetime lifetime)
        {
            _configs.ViewNotNull(lifetime, OnConfigReceived);
            _projection.ViewNotNull(lifetime, OnProjectionReceived);
        }

        public ICampaignStageState GetStage(int stageId)
        {
            foreach (var stage in _stageStates)
            {
                if (stage.Id == stageId)
                    return stage;
            }

            return null;
        }

        public bool IsCutsceneWatched(int cutsceneId)
        {
            return _watchedCutscenes.Contains(cutsceneId);
        }

        public void MarkReturnToCampaignMap(int stageId)
        {
            LastPlayedStageId = stageId;
            ShouldReopenOnMenuReturn = true;
        }

        public void ConsumeMenuReturnFlag()
        {
            ShouldReopenOnMenuReturn = false;
        }

        public async UniTask<SharedMatchmaking.MatchResult> StartStage(IReadOnlyLifetime lifetime, int stageId)
        {
            await _metaConnection.EnsureConnected(lifetime);
            MarkReturnToCampaignMap(stageId);
            return await _backend.StartCampaignStage(stageId);
        }

        public async UniTask<IReadOnlyList<CardType>> GetRewardOptions(int stageId)
        {
            try
            {
                var response = await _backend.GetCampaignRewardOptions(stageId);
                return response.Options;
            }
            catch (Exception e) when (e is NetworkRequestException || e is TimeoutException || e is OperationCanceledException)
            {
                _log.Exception(e);
                return null;
            }
        }

        public UniTask<bool> ClaimReward(int stageId, CardType card)
        {
            return _backend.ClaimCampaignReward(stageId, card);
        }

        public async UniTask MarkCutsceneWatched(int cutsceneId)
        {
            _watchedCutscenes.Add(cutsceneId);
            RefreshPendingCutscene();
            await _backend.MarkCampaignCutsceneWatched(cutsceneId);
        }

        private void OnConfigReceived(CampaignConfigOptions options)
        {
            _stages.Clear();
            _stageStates.Clear();

            foreach (var stageConfig in options.Stages.OrderBy(stage => stage.Id))
            {
                var state = new CampaignStageState(stageConfig);
                _stageStates.Add(state);
                _stages.Add(state);
            }

            Refresh();
        }

        private void OnProjectionReceived(SharedCampaign.Projection projection)
        {
            _latestProjection = projection;
            Refresh();
        }

        private void Refresh()
        {
            var completed = new HashSet<int>();
            var rewards = new Dictionary<int, SharedCampaign.RewardEntry>();

            _watchedCutscenes.Clear();

            if (_latestProjection != null)
            {
                if (_latestProjection.CompletedStages != null)
                {
                    foreach (var stageId in _latestProjection.CompletedStages)
                        completed.Add(stageId);
                }

                if (_latestProjection.WatchedCutscenes != null)
                {
                    foreach (var cutsceneId in _latestProjection.WatchedCutscenes)
                        _watchedCutscenes.Add(cutsceneId);
                }

                if (_latestProjection.Rewards != null)
                {
                    foreach (var reward in _latestProjection.Rewards)
                        rewards[reward.StageId] = reward;
                }
            }

            var highestUnlocked = 1;
            var pendingRewardStage = 0;

            foreach (var stage in _stageStates)
            {
                var isCompleted = completed.Contains(stage.Id);
                var isUnlocked = stage.Id == 1 || completed.Contains(stage.Id - 1);

                if (isCompleted)
                {
                    stage.SetStatus(CampaignStageStatus.Completed);
                    if (stage.Id > highestUnlocked)
                        highestUnlocked = stage.Id;
                }
                else if (isUnlocked)
                {
                    stage.SetStatus(CampaignStageStatus.Available);
                    if (stage.Id > highestUnlocked)
                        highestUnlocked = stage.Id;
                }
                else
                {
                    stage.SetStatus(CampaignStageStatus.Locked);
                }

                if (rewards.TryGetValue(stage.Id, out var rewardEntry))
                {
                    var isPending = rewardEntry.Claimed == false;
                    stage.SetReward(isPending, rewardEntry.Claimed, rewardEntry.RewardCard);

                    if (isPending && pendingRewardStage == 0)
                        pendingRewardStage = stage.Id;
                }
                else
                {
                    stage.SetReward(false, false, null);
                }
            }

            _completedCount.Set(completed.Count);
            _highestUnlockedStageId.Set(highestUnlocked);
            _pendingRewardStageId.Set(pendingRewardStage);
            RefreshPendingCutscene();
        }

        private void RefreshPendingCutscene()
        {
            var pending = 0;

            if (_watchedCutscenes.Contains(CampaignConfigOptions.IntroCutsceneId) == false)
            {
                pending = CampaignConfigOptions.IntroCutsceneId;
            }
            else
            {
                foreach (var stage in _stageStates)
                {
                    if (stage.CutsceneAfterId > 0 &&
                        stage.Status.Value == CampaignStageStatus.Completed &&
                        _watchedCutscenes.Contains(stage.CutsceneAfterId) == false)
                    {
                        pending = stage.CutsceneAfterId;
                        break;
                    }
                }
            }

            _pendingCutsceneId.Set(pending);
        }
    }
}
