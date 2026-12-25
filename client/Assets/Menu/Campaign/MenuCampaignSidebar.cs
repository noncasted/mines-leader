using System;
using System.Collections.Generic;
using Internal;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Campaign;

public sealed class MenuCampaignSidebar
{
    public MenuCampaignSidebar(
        CampaignUiFactory ui,
        CampaignArtCatalog art,
        ICardsRegistry cardsRegistry,
        Transform parent,
        IReadOnlyLifetime lifetime,
        Action onPrimaryClicked,
        Action onWatchCutsceneClicked)
    {
        _art = art;
        _cardsRegistry = cardsRegistry;

        var panel = ui.CreateBorderedPanel("Sidebar", parent, CampaignUiFactory.PanelBg, CampaignUiFactory.GoldDark, 3f);
        panel.rectTransform.anchorMin = new Vector2(0.66f, 0.02f);
        panel.rectTransform.anchorMax = new Vector2(0.985f, 0.89f);
        panel.rectTransform.offsetMin = Vector2.zero;
        panel.rectTransform.offsetMax = Vector2.zero;

        _stageBadge = ui.CreateText("StageBadge", panel.transform, "STAGE 1 / 15", 22f, CampaignUiFactory.Gold, TextAlignmentOptions.Center);
        Anchor(_stageBadge.rectTransform, 0.06f, 0.91f, 0.94f, 0.97f);

        var portraitBox = ui.CreateBorderedPanel("PortraitBox", panel.transform, CampaignUiFactory.Ink1, CampaignUiFactory.BorderDim, 3f);
        Anchor(portraitBox.rectTransform, 0.28f, 0.65f, 0.72f, 0.89f);
        _portraitBorder = portraitBox;

        _portraitImage = ui.CreatePanel("Portrait", portraitBox.transform, Color.white);
        CampaignUiFactory.Stretch(_portraitImage.rectTransform, 6f, 6f, 6f, 6f);
        _portraitImage.preserveAspect = true;

        _nameText = ui.CreateText("RivalName", panel.transform, string.Empty, 30f, CampaignUiFactory.WhiteText, TextAlignmentOptions.Center);
        Anchor(_nameText.rectTransform, 0.05f, 0.57f, 0.95f, 0.64f);

        _archetypeText = ui.CreateText("Archetype", panel.transform, string.Empty, 20f, CampaignUiFactory.Gold, TextAlignmentOptions.Center);
        Anchor(_archetypeText.rectTransform, 0.05f, 0.51f, 0.95f, 0.57f);

        _healthText = ui.CreateText("Health", panel.transform, string.Empty, 22f, CampaignUiFactory.Crimson, TextAlignmentOptions.Center);
        Anchor(_healthText.rectTransform, 0.05f, 0.45f, 0.95f, 0.51f);

        var cardsTitle = ui.CreateText("CardsTitle", panel.transform, "SIGNATURE CARDS", 17f, CampaignUiFactory.SteelText, TextAlignmentOptions.Center);
        Anchor(cardsTitle.rectTransform, 0.05f, 0.40f, 0.95f, 0.45f);

        for (var i = 0; i < 3; i++)
        {
            var x0 = 0.11f + i * 0.27f;
            var slot = ui.CreateBorderedPanel($"CardSlot_{i}", panel.transform, CampaignUiFactory.Ink1, CampaignUiFactory.BorderDim, 2f);
            Anchor(slot.rectTransform, x0, 0.27f, x0 + 0.24f, 0.39f);

            var icon = ui.CreatePanel("Icon", slot.transform, Color.white);
            CampaignUiFactory.Stretch(icon.rectTransform, 6f, 6f, 6f, 6f);
            icon.preserveAspect = true;
            _cardIcons.Add(icon);
        }

        _rewardText = ui.CreateText("Reward", panel.transform, string.Empty, 18f, CampaignUiFactory.Green, TextAlignmentOptions.Center);
        _rewardText.textWrappingMode = TextWrappingModes.Normal;
        Anchor(_rewardText.rectTransform, 0.06f, 0.15f, 0.94f, 0.26f);

        _cutsceneButton = ui.CreateButton("CutsceneBtn", panel.transform, "REPLAY CUTSCENE", CampaignUiFactory.VioletDark, CampaignUiFactory.Violet, CampaignUiFactory.WhiteText, 18f, out _);
        Anchor((RectTransform)_cutsceneButton.transform, 0.12f, 0.105f, 0.88f, 0.155f);
        _cutsceneButton.ListenClick(lifetime, onWatchCutsceneClicked.Invoke);
        _cutsceneButton.gameObject.SetActive(false);

        _primaryButton = ui.CreateButton("PrimaryBtn", panel.transform, "FIGHT", CampaignUiFactory.GreenDark, CampaignUiFactory.Green, CampaignUiFactory.WhiteText, 28f, out _primaryLabel);
        Anchor((RectTransform)_primaryButton.transform, 0.10f, 0.02f, 0.90f, 0.095f);
        _primaryButton.ListenClick(lifetime, onPrimaryClicked.Invoke);
    }

    private readonly CampaignArtCatalog _art;
    private readonly ICardsRegistry _cardsRegistry;
    private readonly TMP_Text _stageBadge;
    private readonly Image _portraitBorder;
    private readonly Image _portraitImage;
    private readonly TMP_Text _nameText;
    private readonly TMP_Text _archetypeText;
    private readonly TMP_Text _healthText;
    private readonly List<Image> _cardIcons = new();
    private readonly TMP_Text _rewardText;
    private readonly Button _cutsceneButton;
    private readonly Button _primaryButton;
    private readonly TMP_Text _primaryLabel;

    public void Show(ICampaignStageState stage, bool isBusy)
    {
        var actLabel = stage.Act switch
        {
            CampaignAct.TavernHall => "ACT I - TAVERN HALL",
            CampaignAct.UpperHall => "ACT II - UPPER HALL",
            CampaignAct.CursedHall => "ACT III - CURSED SANCTUM",
            _ => "CAMPAIGN"
        };

        var status = stage.Status.Value;
        _stageBadge.text = $"STAGE {stage.Id} / 15  |  {actLabel}";
        _nameText.text = stage.OpponentName.ToUpperInvariant();
        _archetypeText.text = $"{stage.Archetype.ToUpperInvariant()}  [{stage.BotProfile.ToString().ToUpperInvariant()}]";
        _healthText.text = $"HP: {stage.OpponentHealth}   {(stage.IsBoss ? "BOSS DUEL" : "TOURNAMENT DUEL")}";

        var sprite = _art.GetPortrait(stage.PortraitKey);
        _portraitImage.sprite = sprite;
        _portraitImage.color = status == CampaignStageStatus.Locked ? new Color(0.25f, 0.25f, 0.30f, 1f) : Color.white;
        _portraitBorder.color = status switch
        {
            CampaignStageStatus.Completed => CampaignUiFactory.Green,
            CampaignStageStatus.Available => CampaignUiFactory.Gold,
            _ => CampaignUiFactory.BorderDim
        };

        for (var i = 0; i < _cardIcons.Count; i++)
        {
            var icon = _cardIcons[i];
            if (i < stage.HighlightCards.Count && _cardsRegistry.Entries.TryGetValue(stage.HighlightCards[i], out var def))
            {
                icon.sprite = def.Image;
                icon.color = status == CampaignStageStatus.Locked ? new Color(0.45f, 0.45f, 0.50f, 1f) : Color.white;
            }
            else
            {
                icon.sprite = null;
                icon.color = Color.clear;
            }
        }

        if (status == CampaignStageStatus.Completed)
        {
            _rewardText.color = stage.HasPendingReward.Value ? CampaignUiFactory.Gold : CampaignUiFactory.SteelText;
            _rewardText.text = stage.HasPendingReward.Value
                ? "REWARD READY: PICK 1 OF 3 FREED CARDS!"
                : $"FREED: {stage.FreedHint}";
        }
        else if (stage.HasCardReward)
        {
            _rewardText.color = CampaignUiFactory.Gold;
            _rewardText.text = "WIN REWARD: PICK 1 OF 3 NEW CARDS";
        }
        else if (stage.CutsceneAfterId > 0)
        {
            _rewardText.color = CampaignUiFactory.Violet;
            _rewardText.text = stage.Id == 15 ? "FINAL BOSS: SHATTER THE CURSED DECK" : "BOSS REWARD: STORY CUTSCENE + NEXT ACT";
        }
        else
        {
            _rewardText.color = CampaignUiFactory.Green;
            _rewardText.text = $"WIN REWARD: UNLOCK STAGE {stage.Id + 1}";
        }

        _cutsceneButton.gameObject.SetActive(stage.CutsceneAfterId > 0 && status == CampaignStageStatus.Completed);

        if (isBusy)
        {
            _primaryLabel.text = "STARTING...";
            _primaryButton.interactable = false;
            return;
        }

        if (stage.HasPendingReward.Value)
        {
            _primaryLabel.text = "CLAIM CARD";
            _primaryButton.interactable = true;
            return;
        }

        switch (status)
        {
            case CampaignStageStatus.Available:
                _primaryLabel.text = "FIGHT";
                _primaryButton.interactable = true;
                break;
            case CampaignStageStatus.Completed:
                _primaryLabel.text = "REPLAY";
                _primaryButton.interactable = true;
                break;
            default:
                _primaryLabel.text = "LOCKED";
                _primaryButton.interactable = false;
                break;
        }
    }

    private static void Anchor(RectTransform rect, float xMin, float yMin, float xMax, float yMax)
    {
        rect.anchorMin = new Vector2(xMin, yMin);
        rect.anchorMax = new Vector2(xMax, yMax);
        rect.offsetMin = Vector2.zero;
        rect.offsetMax = Vector2.zero;
    }
}
