using System;
using System.Collections.Generic;
using System.Text.RegularExpressions;
using Internal;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Unlocks;

[DisallowMultipleComponent]
public class MenuUnlockEntry : MonoBehaviour
{
    private const string GoldHex = "#E8C170";
    private const string MutedHex = "#819796";

    private static readonly Regex TargetNumberRegex = new(@"\b\d+(?:\.\d+)?[KM]?\b", RegexOptions.Compiled);

    private static readonly Color PipTaken = new(0.659f, 0.792f, 0.345f, 1f);
    private static readonly Color PipReady = new(0.910f, 0.757f, 0.439f, 1f);
    private static readonly Color PipActive = new(0.451f, 0.745f, 0.827f, 1f);
    private static readonly Color PipLocked = new(0.125f, 0.180f, 0.216f, 1f);
    private static readonly Color TitleReady = new(0.910f, 0.757f, 0.439f, 1f);
    private static readonly Color TitleMastered = new(0.816f, 0.855f, 0.569f, 1f);
    private static readonly Color TitleActive = new(0.506f, 0.592f, 0.588f, 1f);

    [SerializeField] private GameObject _activeBackground;
    [SerializeField] private Image _activeGlow;
    [SerializeField] private GameObject _readyBackground;
    [SerializeField] private GameObject _masteredBackground;
    [SerializeField] private Image _glyphImage;
    [SerializeField] private Sprite[] _glyphSprites;
    [SerializeField] private TMP_Text _seriesTitle;
    [SerializeField] private Image[] _pipBodies;
    [SerializeField] private GameObject[] _pipHighlights;
    [SerializeField] private GameObject _readyBody;
    [SerializeField] private TMP_Text _readyKicker;
    [SerializeField] private TMP_Text _readyDescription;
    [SerializeField] private Button _unveilButton;
    [SerializeField] private Button _tabletButton;
    [SerializeField] private GameObject _activeBody;
    [SerializeField] private TMP_Text _activeDescription;
    [SerializeField] private TMP_Text _activeTier;
    [SerializeField] private Image _progressFill;
    [SerializeField] private TMP_Text _progressCounter;
    [SerializeField] private GameObject[] _earnedSlotRoots;
    [SerializeField] private Image[] _earnedSlotFrames;
    [SerializeField] private Image[] _earnedSlotIcons;
    [SerializeField] private GameObject _masteredBody;
    [SerializeField] private TMP_Text _masteredKicker;
    [SerializeField] private GameObject[] _masteredSlotRoots;
    [SerializeField] private Image[] _masteredSlotFrames;
    [SerializeField] private Image[] _masteredSlotIcons;

    private readonly List<CardType> _earnedCards = new();

    private IAchievementRow _row;
    private ICardsRegistry _cards;
    private UnlockSeriesVisuals _visuals;
    private Action _onStateChanged;

    public IAchievementTier AvailableTier { get; private set; }
    public bool IsReady => AvailableTier != null;
    public bool IsMastered { get; private set; }
    public int ClaimedCount { get; private set; }
    public int ReadyCount { get; private set; }
    public int TotalCount => _row == null ? 0 : _row.Tiers.Count;
    public int OrderIndex { get; private set; }

    public void Setup(IAchievementRow row, ICardsRegistry cards, int orderIndex)
    {
        _row = row;
        _cards = cards;
        OrderIndex = orderIndex;
        _visuals = UnlockSeriesVisuals.For(row.Type);

        _seriesTitle.text = row.Name.ToUpperInvariant();
        _glyphImage.sprite = _glyphSprites[_visuals.GlyphIndex];
        _glyphImage.color = _visuals.Accent;
        _activeGlow.color = _visuals.Glow;

        RefreshDisplay();
    }

    public void Bind(
        IReadOnlyLifetime lifetime,
        Action<IAchievementTier> onClaimClicked,
        Action onStateChanged)
    {
        _onStateChanged = onStateChanged;
        RefreshDisplay();

        foreach (var tier in _row.Tiers)
        {
            tier.Progress.Advise(lifetime, _ => OnTierUpdated());
            tier.Status.Advise(lifetime, _ => OnTierUpdated());
            tier.RewardCard.Advise(lifetime, _ => OnTierUpdated());
        }

        _unveilButton.ListenClick(lifetime, InvokeClaim);
        _tabletButton.ListenClick(lifetime, InvokeClaim);

        void InvokeClaim()
        {
            if (AvailableTier == null)
                return;

            onClaimClicked.Invoke(AvailableTier);
        }
    }

    private void OnTierUpdated()
    {
        RefreshDisplay();
        _onStateChanged?.Invoke();
    }

    private void RefreshDisplay()
    {
        var tiers = _row.Tiers;
        IAchievementTier available = null;
        IAchievementTier inProgress = null;
        var claimed = 0;
        var ready = 0;
        _earnedCards.Clear();

        for (var i = 0; i < tiers.Count; i++)
        {
            var tier = tiers[i];
            var status = tier.Status.Value;

            if (i < _pipBodies.Length)
            {
                _pipBodies[i].gameObject.SetActive(true);
                ApplyPipStatus(i, status);
            }

            if (status == AchievementStatus.Taken)
            {
                claimed++;

                if (tier.RewardCard.Value.HasValue)
                    _earnedCards.Add(tier.RewardCard.Value.Value);
            }
            else if (status == AchievementStatus.Available)
            {
                ready++;

                if (available == null)
                    available = tier;
            }
            else if (status == AchievementStatus.InProgress && inProgress == null)
            {
                inProgress = tier;
            }
        }

        for (var i = tiers.Count; i < _pipBodies.Length; i++)
            _pipBodies[i].gameObject.SetActive(false);

        ClaimedCount = claimed;
        ReadyCount = ready;
        AvailableTier = available;
        IsMastered = available == null && inProgress == null && claimed >= tiers.Count;

        ApplyModeRoots(IsReady, IsMastered);
        _tabletButton.interactable = IsReady;

        if (IsReady)
        {
            _readyKicker.text = $"TIER {UnlockSeriesVisuals.ToRoman(available.Tier)} UNLOCKED";
            _readyDescription.text = FormatObjectiveRichText(FormatTierDescription(available));
        }
        else if (IsMastered)
        {
            _masteredKicker.text = $"SANCTUARY MASTERED · {tiers.Count} / {tiers.Count}";
            PopulateEarnedSlots(_masteredSlotRoots, _masteredSlotFrames, _masteredSlotIcons);
        }
        else
        {
            var current = inProgress ?? tiers[0];
            var target = current.Target;
            var progress = target > 0 && current.Progress.Value > target ? target : current.Progress.Value;

            _activeDescription.text = FormatObjectiveRichText(FormatTierDescription(current));
            _activeTier.text = $"TIER {UnlockSeriesVisuals.ToRoman(current.Tier)}";
            _progressFill.fillAmount = target > 0 ? Mathf.Clamp01((float)progress / target) : 0f;
            _progressCounter.text = $"<color={GoldHex}>{UnlockSeriesVisuals.FormatCount(progress)}</color><color={MutedHex}> / {UnlockSeriesVisuals.FormatCount(target)}</color>";
            PopulateEarnedSlots(_earnedSlotRoots, _earnedSlotFrames, _earnedSlotIcons);
        }
    }

    private void ApplyModeRoots(bool isReady, bool isMastered)
    {
        var isActive = isReady == false && isMastered == false;

        _readyBackground.SetActive(isReady);
        _masteredBackground.SetActive(isMastered);
        _activeBackground.SetActive(isActive);
        _activeGlow.gameObject.SetActive(isActive);

        _readyBody.SetActive(isReady);
        _masteredBody.SetActive(isMastered);
        _activeBody.SetActive(isActive);

        _seriesTitle.color = isReady ? TitleReady : (isMastered ? TitleMastered : TitleActive);
    }

    private void ApplyPipStatus(int index, AchievementStatus status)
    {
        _pipBodies[index].color = status switch
        {
            AchievementStatus.Taken => PipTaken,
            AchievementStatus.Available => PipReady,
            AchievementStatus.InProgress => PipActive,
            AchievementStatus.Locked => PipLocked,
            _ => throw new ArgumentOutOfRangeException(nameof(status), status, null)
        };

        _pipHighlights[index].SetActive(status == AchievementStatus.Available);
    }

    private void PopulateEarnedSlots(GameObject[] roots, Image[] frames, Image[] icons)
    {
        var startIndex = _earnedCards.Count > roots.Length ? _earnedCards.Count - roots.Length : 0;

        for (var i = 0; i < roots.Length; i++)
        {
            var cardIndex = startIndex + i;
            ICardDefinition definition = null;
            var hasCard = cardIndex < _earnedCards.Count && _cards.Entries.TryGetValue(_earnedCards[cardIndex], out definition);
            roots[i].SetActive(hasCard);

            if (hasCard == false)
                continue;

            frames[i].color = UnlockOptionPalette.For(definition.Group).Primary;
            icons[i].sprite = definition.Image;
        }
    }

    private string FormatTierDescription(IAchievementTier tier)
    {
        return string.IsNullOrEmpty(tier.Description)
            ? $"{_row.Name} {tier.Tier}"
            : tier.Description;
    }

    private static string FormatObjectiveRichText(string description)
    {
        return TargetNumberRegex.Replace(description.ToUpperInvariant(), $"<color={GoldHex}>$0</color>");
    }
}
