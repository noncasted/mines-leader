using System;
using System.Collections.Generic;
using Internal;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Campaign;

public sealed class MenuCampaignTowerView
{
    private sealed class NodeView
    {
        public NodeView(
            int stageId,
            Image border,
            Image portrait,
            GameObject lantern,
            GameObject packBadge,
            Image railPip,
            TMP_Text statusText)
        {
            StageId = stageId;
            Border = border;
            Portrait = portrait;
            Lantern = lantern;
            PackBadge = packBadge;
            RailPip = railPip;
            StatusText = statusText;
        }

        public int StageId { get; }
        public Image Border { get; }
        public Image Portrait { get; }
        public GameObject Lantern { get; }
        public GameObject PackBadge { get; }
        public Image RailPip { get; }
        public TMP_Text StatusText { get; }
    }

    private const float RowStepY = 148f;
    private const float DividerHeight = 86f;
    private const float PaddingY = 96f;

    public MenuCampaignTowerView(
        CampaignUiFactory ui,
        CampaignArtCatalog art,
        IReadOnlyList<ICampaignStageState> stages,
        Transform parent,
        IReadOnlyLifetime lifetime,
        Action<int> onStageSelected)
    {
        _art = art;

        var viewportPanel = ui.CreateBorderedPanel("TowerViewport", parent, CampaignUiFactory.Ink1, CampaignUiFactory.BorderDim, 3f);
        Anchor(viewportPanel.rectTransform, 0.015f, 0.02f, 0.625f, 0.89f);

        var scrollObject = ui.CreateRect("ScrollRect", viewportPanel.transform);
        CampaignUiFactory.Stretch(scrollObject, 4f, 4f, 4f, 4f);
        scrollObject.gameObject.AddComponent<RectMask2D>();
        _scrollRect = scrollObject.gameObject.AddComponent<ScrollRect>();
        _scrollRect.horizontal = false;
        _scrollRect.vertical = true;
        _scrollRect.movementType = ScrollRect.MovementType.Clamped;
        _scrollRect.scrollSensitivity = 48f;

        var totalHeight = PaddingY * 2f + stages.Count * RowStepY + DividerHeight * 3f;
        var content = ui.CreateRect("Content", scrollObject);
        content.anchorMin = new Vector2(0f, 0f);
        content.anchorMax = new Vector2(1f, 0f);
        content.pivot = new Vector2(0.5f, 0f);
        content.sizeDelta = new Vector2(0f, totalHeight);
        content.anchoredPosition = Vector2.zero;

        _scrollRect.viewport = scrollObject;
        _scrollRect.content = content;

        BuildActBackgrounds(ui, content, totalHeight);
        BuildRail(ui, parent);

        for (var i = 0; i < stages.Count; i++)
        {
            var stage = stages[i];
            var y = ComputeStageY(i);
            var xFrac = stage.IsBoss ? 0.50f : (i % 2 == 0 ? 0.30f : 0.70f);
            var node = CreateStageNode(ui, content, stage, xFrac, y, totalHeight, lifetime, onStageSelected);
            _nodes[stage.Id] = node;
        }
    }

    private readonly CampaignArtCatalog _art;
    private readonly ScrollRect _scrollRect;
    private readonly Dictionary<int, NodeView> _nodes = new();
    private RectTransform _railRoot;

    public void Refresh(IReadOnlyList<ICampaignStageState> stages, int selectedStageId)
    {
        foreach (var stage in stages)
        {
            if (_nodes.TryGetValue(stage.Id, out var node) == false)
                continue;

            var status = stage.Status.Value;
            var isSelected = stage.Id == selectedStageId;

            node.Border.color = isSelected
                ? CampaignUiFactory.Gold
                : status switch
                {
                    CampaignStageStatus.Completed => CampaignUiFactory.Green,
                    CampaignStageStatus.Available => CampaignUiFactory.GoldDark,
                    _ => CampaignUiFactory.BorderDim
                };

            node.Portrait.color = status == CampaignStageStatus.Locked
                ? new Color(0.28f, 0.28f, 0.34f, 1f)
                : Color.white;

            node.Lantern.SetActive(status == CampaignStageStatus.Completed);
            node.PackBadge.SetActive(stage.HasCardReward && stage.RewardClaimed.Value == false);

            node.StatusText.text = status switch
            {
                CampaignStageStatus.Completed => stage.HasPendingReward.Value ? "CLAIM CARD!" : "FREED",
                CampaignStageStatus.Available => "NEXT DUEL",
                _ => "LOCKED"
            };
            node.StatusText.color = status switch
            {
                CampaignStageStatus.Completed => stage.HasPendingReward.Value ? CampaignUiFactory.Gold : CampaignUiFactory.Green,
                CampaignStageStatus.Available => CampaignUiFactory.Gold,
                _ => CampaignUiFactory.SteelText
            };

            node.RailPip.color = isSelected
                ? CampaignUiFactory.WhiteText
                : status switch
                {
                    CampaignStageStatus.Completed => CampaignUiFactory.Green,
                    CampaignStageStatus.Available => CampaignUiFactory.Gold,
                    _ => CampaignUiFactory.BorderDim
                };
        }
    }

    public void ScrollToStage(int stageId, int totalStages)
    {
        if (totalStages <= 1)
            return;

        var normalized = Mathf.Clamp01((stageId - 1f) / (totalStages - 1f));
        _scrollRect.verticalNormalizedPosition = normalized;
    }

    private void BuildActBackgrounds(CampaignUiFactory ui, RectTransform content, float totalHeight)
    {
        var actBands = new (CampaignAct Act, string Title, float Y0, float Y1, Color BannerColor)[]
        {
            (CampaignAct.TavernHall, "ACT I  -  TAVERN HALL", 0f, 0.34f, CampaignUiFactory.GreenDark),
            (CampaignAct.UpperHall, "ACT II  -  UPPER HALL", 0.34f, 0.67f, CampaignUiFactory.BurgDark),
            (CampaignAct.CursedHall, "ACT III  -  CURSED SANCTUM", 0.67f, 1.00f, CampaignUiFactory.VioletDark),
        };

        foreach (var band in actBands)
        {
            var bandRect = ui.CreateRect($"Band_{band.Act}", content);
            bandRect.anchorMin = new Vector2(0f, band.Y0);
            bandRect.anchorMax = new Vector2(1f, band.Y1);
            bandRect.offsetMin = Vector2.zero;
            bandRect.offsetMax = Vector2.zero;

            var tile = _art.GetActTile(band.Act);
            if (tile != null)
            {
                var raw = bandRect.gameObject.AddComponent<RawImage>();
                raw.texture = tile;
                raw.uvRect = new Rect(0f, 0f, 10f, 10f);
                raw.color = new Color(0.85f, 0.85f, 0.85f, 1f);
            }
            else
            {
                var bg = bandRect.gameObject.AddComponent<Image>();
                bg.color = band.BannerColor;
            }

            var header = ui.CreateBorderedPanel($"Header_{band.Act}", bandRect, band.BannerColor, CampaignUiFactory.GoldDark, 2f);
            header.rectTransform.anchorMin = new Vector2(0.08f, 0.01f);
            header.rectTransform.anchorMax = new Vector2(0.92f, 0.01f);
            header.rectTransform.pivot = new Vector2(0.5f, 0f);
            header.rectTransform.sizeDelta = new Vector2(0f, 44f);
            header.rectTransform.anchoredPosition = new Vector2(0f, 8f);

            var label = ui.CreateText("Title", header.transform, band.Title, 22f, CampaignUiFactory.Gold, TextAlignmentOptions.Center);
            CampaignUiFactory.Stretch(label.rectTransform);
        }
    }

    private void BuildRail(CampaignUiFactory ui, Transform parent)
    {
        var rail = ui.CreateBorderedPanel("ProgressRail", parent, CampaignUiFactory.Ink1, CampaignUiFactory.BorderDim, 2f);
        Anchor(rail.rectTransform, 0.630f, 0.02f, 0.654f, 0.89f);
        _railRoot = rail.rectTransform;
    }

    private NodeView CreateStageNode(
        CampaignUiFactory ui,
        RectTransform content,
        ICampaignStageState stage,
        float xFrac,
        float y,
        float totalHeight,
        IReadOnlyLifetime lifetime,
        Action<int> onStageSelected)
    {
        var width = stage.IsBoss ? 340f : 290f;
        var height = stage.IsBoss ? 116f : 102f;

        var outer = ui.CreateBorderedPanel($"Stage_{stage.Id}", content, CampaignUiFactory.PanelBg, CampaignUiFactory.BorderDim, 3f);
        outer.rectTransform.anchorMin = new Vector2(xFrac, 0f);
        outer.rectTransform.anchorMax = new Vector2(xFrac, 0f);
        outer.rectTransform.pivot = new Vector2(0.5f, 0.5f);
        outer.rectTransform.sizeDelta = new Vector2(width, height);
        outer.rectTransform.anchoredPosition = new Vector2(0f, y);

        var button = outer.gameObject.AddComponent<Button>();
        button.targetGraphic = outer;
        var capturedId = stage.Id;
        button.ListenClick(lifetime, () => onStageSelected(capturedId));

        var portraitBg = ui.CreatePanel("PortraitBg", outer.transform, CampaignUiFactory.Ink1);
        Anchor(portraitBg.rectTransform, 0.03f, 0.12f, 0.30f, 0.88f);

        var portrait = ui.CreatePanel("Portrait", portraitBg.transform, Color.white);
        CampaignUiFactory.Stretch(portrait.rectTransform, 3f, 3f, 3f, 3f);
        portrait.sprite = _art.GetPortrait(stage.PortraitKey);
        portrait.preserveAspect = true;

        var title = ui.CreateText("Name", outer.transform, $"#{stage.Id} {stage.OpponentName.ToUpperInvariant()}", 19f, CampaignUiFactory.WhiteText, TextAlignmentOptions.Left);
        Anchor(title.rectTransform, 0.34f, 0.54f, 0.94f, 0.88f);

        var role = ui.CreateText("Role", outer.transform, $"{stage.Archetype}  |  {stage.OpponentHealth} HP", 15f, CampaignUiFactory.SteelText, TextAlignmentOptions.Left);
        Anchor(role.rectTransform, 0.34f, 0.30f, 0.94f, 0.54f);

        var statusText = ui.CreateText("Status", outer.transform, "LOCKED", 15f, CampaignUiFactory.Gold, TextAlignmentOptions.Left);
        Anchor(statusText.rectTransform, 0.34f, 0.08f, 0.72f, 0.30f);

        var lantern = ui.CreatePanel("Lantern", outer.transform, Color.white);
        Anchor(lantern.rectTransform, 0.86f, 0.10f, 0.95f, 0.36f);
        lantern.sprite = _art.GetLantern();
        lantern.preserveAspect = true;
        lantern.gameObject.SetActive(false);

        var packBadge = ui.CreatePanel("PackBadge", outer.transform, CampaignUiFactory.GoldDark);
        Anchor(packBadge.rectTransform, 0.68f, 0.10f, 0.96f, 0.34f);
        var packLabel = ui.CreateText("PackText", packBadge.transform, "+CARD", 13f, CampaignUiFactory.WhiteText, TextAlignmentOptions.Center);
        CampaignUiFactory.Stretch(packLabel.rectTransform);
        packBadge.gameObject.SetActive(false);

        if (stage.IsBoss)
        {
            var crown = ui.CreatePanel("Crown", outer.transform, Color.white);
            Anchor(crown.rectTransform, 0.87f, 0.68f, 0.96f, 0.90f);
            crown.sprite = _art.GetCrown();
            crown.preserveAspect = true;
        }

        var pip = ui.CreatePanel($"Pip_{stage.Id}", _railRoot, CampaignUiFactory.BorderDim);
        var pipFrac = (stage.Id - 0.5f) / 15f;
        pip.rectTransform.anchorMin = new Vector2(0.18f, pipFrac - 0.022f);
        pip.rectTransform.anchorMax = new Vector2(0.82f, pipFrac + 0.022f);
        pip.rectTransform.offsetMin = Vector2.zero;
        pip.rectTransform.offsetMax = Vector2.zero;

        return new NodeView(stage.Id, outer, portrait, lantern.gameObject, packBadge.gameObject, pip, statusText);
    }

    private static float ComputeStageY(int index)
    {
        var actOffset = (index / 5) * DividerHeight;
        return PaddingY + 40f + index * RowStepY + actOffset;
    }

    private static void Anchor(RectTransform rect, float xMin, float yMin, float xMax, float yMax)
    {
        rect.anchorMin = new Vector2(xMin, yMin);
        rect.anchorMax = new Vector2(xMax, yMax);
        rect.offsetMin = Vector2.zero;
        rect.offsetMax = Vector2.zero;
    }
}
