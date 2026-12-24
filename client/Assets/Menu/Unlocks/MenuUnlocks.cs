using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Global.UI;
using Internal;
using Meta;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Unlocks;

public interface IMenuUnlocks : IUIState
{
}

public class MenuUnlocks : IMenuUnlocks, IScopeSetup, IUIStateAsyncEnterHandler
{
    public MenuUnlocks(
        IAchievements achievements,
        IMenuUnlockSelection selection,
        ICardsRegistry cards,
        MenuUnlocksBindings bindings)
    {
        _achievements = achievements;
        _selection = selection;
        _cards = cards;
        _gridRoot = bindings.Rows.Viewport.Content.RectTransform;
        _gameObject = bindings.GameObject;
        _summaryText = bindings.Header.Summary.TextMeshProUGUI;
        _claimNextButton = bindings.Header.ClaimNextButton.Button;
        _claimNextButtonRoot = bindings.Header.ClaimNextButton.GameObject;
        _claimNextLabel = bindings.Header.ClaimNextButton.Label.TextMeshProUGUI;

        _gameObject.SetActive(false);
    }

    private readonly RectTransform _gridRoot;
    private readonly GameObject _gameObject;
    private readonly TMP_Text _summaryText;
    private readonly Button _claimNextButton;
    private readonly GameObject _claimNextButtonRoot;
    private readonly TMP_Text _claimNextLabel;
    private readonly List<EntryView> _entries = new();

    private readonly IAchievements _achievements;
    private readonly IMenuUnlockSelection _selection;
    private readonly ICardsRegistry _cards;

    private IReadOnlyLifetime _scopeLifetime;
    private IReadOnlyLifetime _screenLifetime;

    public IUIConstraints Constraints { get; } = UIConstraints.Game;

    public void OnSetup(IReadOnlyLifetime lifetime)
    {
        _scopeLifetime = lifetime;
        _achievements.Rows.View(lifetime, (rowLifetime, row) => BuildEntry(lifetime, rowLifetime, row));
    }

    public UniTask OnEntered(IUIStateHandle handle)
    {
        handle.AttachGameObject(_gameObject);

        _screenLifetime = handle.InnerLifetime;
        handle.InnerLifetime.Listen(() => _screenLifetime = null);

        _claimNextButton.ListenClick(_screenLifetime, OnClaimNextClicked);

        foreach (var entry in _entries)
            Bind(entry);

        RefreshHeaderAndOrder();
        return UniTask.CompletedTask;
    }

    private void BuildEntry(IReadOnlyLifetime screenLifetime, IReadOnlyLifetime rowLifetime, IAchievementRow row)
    {
        var lifetime = rowLifetime.Child();
        screenLifetime.Listen(lifetime.Terminate);

        var view = Object.Instantiate(MenuPrefabs.MenuUnlocksEntry, _gridRoot);
        view.name = $"Tablet_{row.Type}";
        view.Setup(row, _cards, _entries.Count);

        var entry = new EntryView(view, lifetime);
        _entries.Add(entry);
        Bind(entry);
        RefreshHeaderAndOrder();

        lifetime.Listen(() => {
            _entries.RemoveAll(item => item.Lifetime == lifetime);

            if (view != null)
                Object.Destroy(view.gameObject);

            RefreshHeaderAndOrder();
        });
    }

    private void Bind(EntryView entry)
    {
        if (_screenLifetime == null)
            return;

        entry.View.Bind(_screenLifetime.Intersect(entry.Lifetime), OnClaimClicked, RefreshHeaderAndOrder);
    }

    private void RefreshHeaderAndOrder()
    {
        if (_screenLifetime == null)
            return;

        _entries.Sort(CompareEntries);

        var claimedTotal = 0;
        var tiersTotal = 0;
        var readyCount = 0;

        for (var i = 0; i < _entries.Count; i++)
        {
            var view = _entries[i].View;
            view.transform.SetSiblingIndex(i);
            claimedTotal += view.ClaimedCount;
            tiersTotal += view.TotalCount;
            readyCount += view.ReadyCount;
        }

        _summaryText.text = $"{claimedTotal} / {tiersTotal} RELICS CLAIMED";
        _claimNextButtonRoot.SetActive(readyCount > 0);

        if (readyCount > 0)
            _claimNextLabel.text = $"CLAIM NEXT ({readyCount})";
    }

    private void OnClaimNextClicked()
    {
        for (var i = 0; i < _entries.Count; i++)
        {
            var availableTier = _entries[i].View.AvailableTier;

            if (availableTier != null)
            {
                OnClaimClicked(availableTier);
                return;
            }
        }
    }

    private static int CompareEntries(EntryView left, EntryView right)
    {
        var leftBucket = left.View.IsReady ? 0 : (left.View.IsMastered ? 2 : 1);
        var rightBucket = right.View.IsReady ? 0 : (right.View.IsMastered ? 2 : 1);
        var bucketOrder = leftBucket.CompareTo(rightBucket);

        return bucketOrder != 0
            ? bucketOrder
            : left.View.OrderIndex.CompareTo(right.View.OrderIndex);
    }

    private void OnClaimClicked(IAchievementTier tier)
    {
        _selection.Process(_scopeLifetime, tier).NoAwait();
    }

    private readonly struct EntryView
    {
        public EntryView(MenuUnlockEntry view, IReadOnlyLifetime lifetime)
        {
            View = view;
            Lifetime = lifetime;
        }

        public MenuUnlockEntry View { get; }
        public IReadOnlyLifetime Lifetime { get; }
    }
}
