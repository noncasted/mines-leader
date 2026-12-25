using System;
using Cysharp.Threading.Tasks;
using Global.UI;
using Internal;
using Menu.Common;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace Menu.Campaign;

public interface IMenuCampaignCutscenePlayer : IUIState
{
    UniTask Play(IReadOnlyLifetime lifetime, int cutsceneId);
}

public class MenuCampaignCutscenePlayer : IMenuCampaignCutscenePlayer, IUIStateAsyncEnterHandler
{
    public MenuCampaignCutscenePlayer(
        ICampaign campaign,
        CampaignArtCatalog art,
        CampaignCutsceneCatalog catalog,
        IUIStateMachine stateMachine,
        IUpdater updater,
        MenuCanvasBindings canvasBindings,
        ILog<MenuCampaignCutscenePlayer> log)
    {
        _campaign = campaign;
        _art = art;
        _catalog = catalog;
        _stateMachine = stateMachine;
        _updater = updater;
        _canvasBindings = canvasBindings;
        _log = log;
    }

    private readonly ICampaign _campaign;
    private readonly CampaignArtCatalog _art;
    private readonly CampaignCutsceneCatalog _catalog;
    private readonly IUIStateMachine _stateMachine;
    private readonly IUpdater _updater;
    private readonly MenuCanvasBindings _canvasBindings;
    private readonly ILog _log;

    private CampaignCutsceneCatalog.Scene _activeScene;
    private bool _isPlaying;

    public IUIConstraints Constraints { get; } = UIConstraints.Game;

    public async UniTask Play(IReadOnlyLifetime lifetime, int cutsceneId)
    {
        if (_isPlaying)
            return;

        if (_catalog.TryGetScene(cutsceneId, out var scene) == false)
            return;

        _isPlaying = true;
        _activeScene = scene;

        try
        {
            await _stateMachine.ProcessChild(lifetime, _stateMachine.Base, this);
        }
        finally
        {
            _isPlaying = false;
        }
    }

    public async UniTask OnEntered(IUIStateHandle handle)
    {
        var lifetime = handle.InnerLifetime;
        var font = _canvasBindings.Play.SearchView.Idle.Text.TextMeshProUGUI.font;
        var ui = new CampaignUiFactory(font);

        var rootPanel = ui.CreatePanel("CampaignCutscene", _canvasBindings.RectTransform, CampaignUiFactory.Ink0);
        CampaignUiFactory.Stretch(rootPanel.rectTransform);
        rootPanel.transform.SetAsLastSibling();

        lifetime.Listen(() => {
            if (rootPanel != null)
                Object.Destroy(rootPanel.gameObject);
        });

        var frameHolder = ui.CreateBorderedPanel("FrameHolder", rootPanel.transform, CampaignUiFactory.Ink1, CampaignUiFactory.GoldDark, 4f);
        frameHolder.rectTransform.anchorMin = new Vector2(0.08f, 0.14f);
        frameHolder.rectTransform.anchorMax = new Vector2(0.92f, 0.88f);
        frameHolder.rectTransform.offsetMin = Vector2.zero;
        frameHolder.rectTransform.offsetMax = Vector2.zero;
        frameHolder.gameObject.AddComponent<RectMask2D>();

        var stageImage = ui.CreatePanel("Diorama", frameHolder.transform, Color.white);
        CampaignUiFactory.Stretch(stageImage.rectTransform, 6f, 6f, 6f, 6f);
        stageImage.preserveAspect = true;

        var titleText = ui.CreateText("Title", rootPanel.transform, _activeScene.Title, 32f, CampaignUiFactory.Gold, TextAlignmentOptions.Center);
        titleText.rectTransform.anchorMin = new Vector2(0.1f, 0.90f);
        titleText.rectTransform.anchorMax = new Vector2(0.9f, 0.97f);
        titleText.rectTransform.offsetMin = Vector2.zero;
        titleText.rectTransform.offsetMax = Vector2.zero;

        var progressText = ui.CreateText("Progress", rootPanel.transform, string.Empty, 22f, CampaignUiFactory.SteelText, TextAlignmentOptions.Left);
        progressText.rectTransform.anchorMin = new Vector2(0.08f, 0.04f);
        progressText.rectTransform.anchorMax = new Vector2(0.45f, 0.11f);
        progressText.rectTransform.offsetMin = Vector2.zero;
        progressText.rectTransform.offsetMax = Vector2.zero;

        var nextButton = ui.CreateButton("NextButton", rootPanel.transform, "NEXT", CampaignUiFactory.GreenDark, CampaignUiFactory.Green, CampaignUiFactory.WhiteText, 24f, out var nextLabel);
        var nextRect = (RectTransform)nextButton.transform;
        nextRect.anchorMin = new Vector2(0.62f, 0.04f);
        nextRect.anchorMax = new Vector2(0.76f, 0.11f);
        nextRect.offsetMin = Vector2.zero;
        nextRect.offsetMax = Vector2.zero;

        var skipButton = ui.CreateButton("SkipButton", rootPanel.transform, "SKIP", CampaignUiFactory.PanelAlt, CampaignUiFactory.BorderDim, CampaignUiFactory.SteelText, 24f, out _);
        var skipRect = (RectTransform)skipButton.transform;
        skipRect.anchorMin = new Vector2(0.78f, 0.04f);
        skipRect.anchorMax = new Vector2(0.92f, 0.11f);
        skipRect.offsetMin = Vector2.zero;
        skipRect.offsetMax = Vector2.zero;

        var skipped = false;
        var beatIndex = 0;
        var beatElapsed = 0f;
        var done = new UniTaskCompletionSource();

        lifetime.Listen(() => done.TrySetResult());

        void AdvanceBeat()
        {
            beatIndex++;
            beatElapsed = 0f;

            if (beatIndex >= _activeScene.Beats.Count)
            {
                done.TrySetResult();
                return;
            }

            ApplyBeat(stageImage, progressText, nextLabel, beatIndex);
        }

        void SkipAll()
        {
            skipped = true;
            done.TrySetResult();
        }

        nextButton.ListenClick(lifetime, AdvanceBeat);
        skipButton.ListenClick(lifetime, SkipAll);

        ApplyBeat(stageImage, progressText, nextLabel, 0);

        _updater.RunUpdateAction(lifetime, delta => {
            if (skipped || beatIndex >= _activeScene.Beats.Count)
                return;

            if (Input.GetKeyDown(KeyCode.Escape))
            {
                SkipAll();
                return;
            }

            if (Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.Return))
            {
                AdvanceBeat();
                return;
            }

            var beat = _activeScene.Beats[beatIndex];
            beatElapsed += delta;
            var t = Mathf.Clamp01(beatElapsed / beat.DurationSeconds);

            var scale = Mathf.Lerp(1f, beat.ZoomTo, t);
            stageImage.rectTransform.localScale = new Vector3(scale, scale, 1f);
            stageImage.rectTransform.anchoredPosition = new Vector2(Mathf.Lerp(-beat.PanX, beat.PanX, t), 0f);

            var fadeIn = Mathf.Clamp01(beatElapsed / 0.25f);
            stageImage.color = new Color(1f, 1f, 1f, fadeIn);

            if (beatElapsed >= beat.DurationSeconds)
                AdvanceBeat();
        }).NoAwait();

        await done.Task;

        if (_campaign.IsCutsceneWatched(_activeScene.Id) == false)
            MarkWatchedSafe(_activeScene.Id).NoAwait();
    }

    private void ApplyBeat(Image image, TMP_Text progress, TMP_Text nextLabel, int index)
    {
        var beat = _activeScene.Beats[index];
        image.sprite = _art.GetCutsceneBeat(beat.SpriteKey);
        image.rectTransform.localScale = Vector3.one;
        image.rectTransform.anchoredPosition = Vector2.zero;
        image.color = new Color(1f, 1f, 1f, 0f);

        progress.text = $"SCENE {_activeScene.Id}  |  SHOT {index + 1} / {_activeScene.Beats.Count}";
        nextLabel.text = index == _activeScene.Beats.Count - 1 ? "CONTINUE" : "NEXT";
    }

    private async UniTask MarkWatchedSafe(int cutsceneId)
    {
        try
        {
            await _campaign.MarkCutsceneWatched(cutsceneId);
        }
        catch (Exception e) when (e is NetworkRequestException || e is TimeoutException || e is OperationCanceledException)
        {
            _log.Warning("Failed to persist cutscene {CutsceneId} watched state: {Message}", cutsceneId, e.Message);
        }
    }
}
