using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Global.UI;
using Internal;
using Menu.Background;
using Menu.Common;
using Menu.Unlocks;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Menu.Campaign;

public interface IMenuCampaignMap : IUIState
{
    IViewableDelegate<GameLoadData> GameRequested { get; }

    UniTask Open(IReadOnlyLifetime lifetime);
}

public class MenuCampaignMap : IMenuCampaignMap, IUIStateAsyncEnterHandler
{
    public MenuCampaignMap(
        ICampaign campaign,
        ICardsRegistry cardsRegistry,
        CampaignArtCatalog art,
        IMenuCampaignCutscenePlayer cutscenePlayer,
        IMenuUnlockSelection unlockSelection,
        IMenuBackground background,
        IUIStateMachine stateMachine,
        IUpdater updater,
        MenuCanvasBindings canvasBindings,
        ILog<MenuCampaignMap> log)
    {
        _campaign = campaign;
        _cardsRegistry = cardsRegistry;
        _art = art;
        _cutscenePlayer = cutscenePlayer;
        _unlockSelection = unlockSelection;
        _background = background;
        _stateMachine = stateMachine;
        _updater = updater;
        _canvasBindings = canvasBindings;
        _log = log;
    }

    private readonly ICampaign _campaign;
    private readonly ICardsRegistry _cardsRegistry;
    private readonly CampaignArtCatalog _art;
    private readonly IMenuCampaignCutscenePlayer _cutscenePlayer;
    private readonly IMenuUnlockSelection _unlockSelection;
    private readonly IMenuBackground _background;
    private readonly IUIStateMachine _stateMachine;
    private readonly IUpdater _updater;
    private readonly MenuCanvasBindings _canvasBindings;
    private readonly ILog _log;

    private readonly ViewableDelegate<GameLoadData> _gameRequested = new();

    private MenuCampaignTowerView _towerView;
    private MenuCampaignSidebar _sidebar;
    private TMP_Text _progressText;
    private int _selectedStageId = 1;
    private bool _isOpen;
    private bool _isBusy;

    public IViewableDelegate<GameLoadData> GameRequested => _gameRequested;
    public IUIConstraints Constraints { get; } = UIConstraints.Game;

    public async UniTask Open(IReadOnlyLifetime lifetime)
    {
        if (_isOpen)
            return;

        _isOpen = true;

        try
        {
            await _stateMachine.ProcessChild(lifetime, _stateMachine.Base, this);
        }
        finally
        {
            _isOpen = false;
        }
    }

    public async UniTask OnEntered(IUIStateHandle handle)
    {
        var lifetime = handle.InnerLifetime;
        var closeCompletion = new UniTaskCompletionSource();
        lifetime.Listen(() => closeCompletion.TrySetResult());

        var font = _canvasBindings.Play.SearchView.Idle.Text.TextMeshProUGUI.font;
        var ui = new CampaignUiFactory(font);

        var root = ui.CreatePanel("CampaignMap", _canvasBindings.RectTransform, CampaignUiFactory.Ink0);
        CampaignUiFactory.Stretch(root.rectTransform);
        root.transform.SetAsLastSibling();

        lifetime.Listen(() => {
            if (root != null)
                Object.Destroy(root.gameObject);
        });

        BuildTopBar(ui, root.transform, lifetime, () => closeCompletion.TrySetResult());

        var stages = SnapshotStages();
        _selectedStageId = _campaign.HighestUnlockedStageId.Value;

        _towerView = new MenuCampaignTowerView(ui, _art, stages, root.transform, lifetime, SelectStage);
        _sidebar = new MenuCampaignSidebar(
            ui,
            _art,
            _cardsRegistry,
            root.transform,
            lifetime,
            () => OnPrimaryClicked(lifetime).NoAwait(),
            () => OnWatchStageCutsceneClicked(lifetime).NoAwait());

        _campaign.CompletedCount.View(lifetime, _ => RefreshAll());
        _campaign.PendingRewardStageId.View(lifetime, _ => RefreshAll());

        foreach (var stage in stages)
        {
            stage.Status.View(lifetime, _ => RefreshAll());
            stage.HasPendingReward.View(lifetime, _ => RefreshAll());
        }

        RefreshAll();
        _towerView.ScrollToStage(_selectedStageId, stages.Count);

        _updater.RunUpdateAction(lifetime, _ => {
            if (_isBusy == false && Input.GetKeyDown(KeyCode.Escape))
                closeCompletion.TrySetResult();
        }).NoAwait();

        RunPendingStoryEvents(lifetime).NoAwait();

        await closeCompletion.Task;
    }

    private void BuildTopBar(
        CampaignUiFactory ui,
        Transform parent,
        IReadOnlyLifetime lifetime,
        Action onBack)
    {
        var bar = ui.CreateBorderedPanel("TopBar", parent, CampaignUiFactory.PanelBg, CampaignUiFactory.GoldDark, 2f);
        bar.rectTransform.anchorMin = new Vector2(0.015f, 0.905f);
        bar.rectTransform.anchorMax = new Vector2(0.985f, 0.985f);
        bar.rectTransform.offsetMin = Vector2.zero;
        bar.rectTransform.offsetMax = Vector2.zero;

        var backButton = ui.CreateButton("BackBtn", bar.transform, "BACK", CampaignUiFactory.PanelAlt, CampaignUiFactory.BorderDim, CampaignUiFactory.WhiteText, 22f, out _);
        var backRect = (RectTransform)backButton.transform;
        backRect.anchorMin = new Vector2(0.01f, 0.14f);
        backRect.anchorMax = new Vector2(0.11f, 0.86f);
        backRect.offsetMin = Vector2.zero;
        backRect.offsetMax = Vector2.zero;
        backButton.ListenClick(lifetime, onBack.Invoke);

        var title = ui.CreateText("Title", bar.transform, "CURSED TAVERN  -  PRISONERS IN CARDS", 28f, CampaignUiFactory.Gold, TextAlignmentOptions.Left);
        title.rectTransform.anchorMin = new Vector2(0.13f, 0.10f);
        title.rectTransform.anchorMax = new Vector2(0.66f, 0.90f);
        title.rectTransform.offsetMin = Vector2.zero;
        title.rectTransform.offsetMax = Vector2.zero;

        _progressText = ui.CreateText("Progress", bar.transform, "0 / 15 FREED", 22f, CampaignUiFactory.Green, TextAlignmentOptions.Right);
        _progressText.rectTransform.anchorMin = new Vector2(0.67f, 0.10f);
        _progressText.rectTransform.anchorMax = new Vector2(0.84f, 0.90f);
        _progressText.rectTransform.offsetMin = Vector2.zero;
        _progressText.rectTransform.offsetMax = Vector2.zero;

        var introBtn = ui.CreateButton("IntroBtn", bar.transform, "INTRO SCENE", CampaignUiFactory.VioletDark, CampaignUiFactory.Violet, CampaignUiFactory.WhiteText, 18f, out _);
        var introRect = (RectTransform)introBtn.transform;
        introRect.anchorMin = new Vector2(0.86f, 0.14f);
        introRect.anchorMax = new Vector2(0.99f, 0.86f);
        introRect.offsetMin = Vector2.zero;
        introRect.offsetMax = Vector2.zero;
        introBtn.ListenClick(lifetime, () => _cutscenePlayer.Play(lifetime, 1).NoAwait());
    }

    private async UniTask RunPendingStoryEvents(IReadOnlyLifetime lifetime)
    {
        var pendingCutscene = _campaign.PendingCutsceneId.Value;
        if (pendingCutscene > 0)
            await _cutscenePlayer.Play(lifetime, pendingCutscene);

        if (lifetime.IsTerminated)
            return;

        var pendingRewardStageId = _campaign.PendingRewardStageId.Value;
        if (pendingRewardStageId > 0)
        {
            var stage = _campaign.GetStage(pendingRewardStageId);
            if (stage != null)
            {
                await _unlockSelection.Process(lifetime, new CampaignRewardSource(_campaign, stage));
                RefreshAll();
            }
        }
    }

    private void SelectStage(int stageId)
    {
        _selectedStageId = stageId;
        RefreshAll();
    }

    private void RefreshAll()
    {
        if (_towerView == null || _sidebar == null)
            return;

        var stages = SnapshotStages();
        _progressText.text = $"{_campaign.CompletedCount.Value} / {stages.Count} FREED";
        _towerView.Refresh(stages, _selectedStageId);

        var selected = _campaign.GetStage(_selectedStageId);
        if (selected != null)
            _sidebar.Show(selected, _isBusy);
    }

    private async UniTask OnPrimaryClicked(IReadOnlyLifetime lifetime)
    {
        if (_isBusy)
            return;

        var stage = _campaign.GetStage(_selectedStageId);
        if (stage == null || stage.Status.Value == CampaignStageStatus.Locked)
            return;

        if (stage.HasPendingReward.Value)
        {
            await _unlockSelection.Process(lifetime, new CampaignRewardSource(_campaign, stage));
            RefreshAll();
            return;
        }

        _isBusy = true;
        RefreshAll();

        try
        {
            var result = await _campaign.StartStage(lifetime, stage.Id);
            if (lifetime.IsTerminated)
                return;

            _background.TriggerMatchFound();
            _gameRequested.Invoke(new GameLoadData.Match(result));
        }
        catch (Exception e) when (e is NetworkRequestException || e is TimeoutException || e is OperationCanceledException)
        {
            _log.Error(e, "Failed to start campaign stage {StageId}", stage.Id);
            _isBusy = false;
            RefreshAll();
        }
    }

    private async UniTask OnWatchStageCutsceneClicked(IReadOnlyLifetime lifetime)
    {
        var stage = _campaign.GetStage(_selectedStageId);
        if (stage == null || stage.CutsceneAfterId <= 0)
            return;

        await _cutscenePlayer.Play(lifetime, stage.CutsceneAfterId);
    }

    private List<ICampaignStageState> SnapshotStages()
    {
        var list = new List<ICampaignStageState>(_campaign.Stages.Count);
        foreach (var stage in _campaign.Stages)
            list.Add(stage);

        return list;
    }
}
