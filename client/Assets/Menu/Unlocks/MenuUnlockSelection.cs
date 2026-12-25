using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Global.UI;
using Internal;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Unlocks;

public interface IMenuUnlockSelection : IUIState
{
    UniTask Process(IReadOnlyLifetime lifetime, IAchievementTier tier);
    UniTask Process(IReadOnlyLifetime lifetime, IMenuRewardSource source);
}

[DisallowMultipleComponent]
public class MenuUnlockSelection :
    MonoBehaviour,
    IMenuUnlockSelection,
    ISceneService,
    IUIStateAsyncEnterHandler
{
    private const float RevealStaggerSeconds = 0.09f;

    [SerializeField] private RectTransform _optionsRoot;
    [SerializeField] private TMP_Text _title;
    [SerializeField] private TMP_Text _status;
    [SerializeField] private TMP_Text _hint;
    [SerializeField] private Button _revealAllButton;

    private readonly List<MenuUnlockOption> _options = new();

    private IAchievementRewards _rewards;
    private ICardsRegistry _cards;
    private ICardDescriptionProvider _descriptions;
    private ICardConfigs _configs;
    private IUIStateMachine _stateMachine;
    private IUpdater _updater;
    private ILog _log;
    private IMenuRewardSource _source;
    private bool _isOpen;
    private bool _isClaiming;
    private bool _isRevealingAll;

    public IUIConstraints Constraints { get; } = UIConstraints.Game;

    [Inject]
    internal void Construct(
        IAchievementRewards rewards,
        ICardsRegistry cards,
        ICardDescriptionProvider descriptions,
        ICardConfigs configs,
        IUIStateMachine stateMachine,
        IUpdater updater,
        ILog<MenuUnlockSelection> log)
    {
        _log = log;
        _rewards = rewards;
        _cards = cards;
        _descriptions = descriptions;
        _configs = configs;
        _stateMachine = stateMachine;
        _updater = updater;
    }

    public void Create(IScopeBuilder builder)
    {
        gameObject.SetActive(false);

        builder.RegisterComponent(this)
               .As<IMenuUnlockSelection>();
    }

    public UniTask Process(IReadOnlyLifetime lifetime, IAchievementTier tier)
    {
        return Process(lifetime, new AchievementRewardSource(_rewards, tier));
    }

    public async UniTask Process(IReadOnlyLifetime lifetime, IMenuRewardSource source)
    {
        if (_isOpen)
            return;

        _isOpen = true;
        _source = source;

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
        handle.AttachGameObject(gameObject);

        var lifetime = handle.InnerLifetime;
        var completion = new UniTaskCompletionSource();

        _isClaiming = false;
        _isRevealingAll = false;

        lifetime.Listen(() => completion.TrySetResult());
        lifetime.Listen(ClearOptions);

        _title.text = "UNVEIL YOUR REWARD";
        _status.text = "LOADING REWARD...";
        _hint.text = string.Empty;
        _revealAllButton.gameObject.SetActive(false);

        var options = await _source.GetOptions();

        if (lifetime.IsTerminated)
            return;

        if (options == null)
        {
            _log.Error("Failed to load rewards for {Label}", _source.Label);
            return;
        }

        if (options.Count == 0)
        {
            _log.Info("No cards left for {Label}", _source.Label);
            return;
        }

        BuildOptions(lifetime, options, completion);
        UpdateRevealProgress();

        _revealAllButton.ListenClick(lifetime, () => RevealAll(lifetime).NoAwait());
        _updater.RunUpdateAction(lifetime, _ => OnShortcutTick(lifetime)).NoAwait();

        await completion.Task;
    }

    private void BuildOptions(
        IReadOnlyLifetime lifetime,
        IReadOnlyList<CardType> cards,
        UniTaskCompletionSource completion)
    {
        ClearOptions();

        var configs = _configs.Value?.All;

        foreach (var card in cards)
        {
            if (_cards.Entries.TryGetValue(card, out var definition) == false)
                continue;

            var manaCost = configs != null && configs.TryGetValue(card, out var config) ? config.ManaCost : 0;
            var option = Instantiate(MenuPrefabs.MenuUnlocksOption, _optionsRoot);
            option.Setup(definition, _descriptions.GetDescription(card), manaCost);
            option.Bind(lifetime, _updater, _ => UpdateRevealProgress(), picked => Claim(lifetime, picked, completion).NoAwait());

            _options.Add(option);
        }
    }

    private void OnShortcutTick(IReadOnlyLifetime lifetime)
    {
        if (_isClaiming || _isRevealingAll || CountRevealed() >= _options.Count)
            return;

        if (Input.GetKeyDown(KeyCode.Space))
            RevealAll(lifetime).NoAwait();
    }

    private async UniTask RevealAll(IReadOnlyLifetime lifetime)
    {
        if (_isClaiming || _isRevealingAll || CountRevealed() >= _options.Count)
            return;

        _isRevealingAll = true;
        _revealAllButton.interactable = false;

        try
        {
            foreach (var option in _options)
            {
                if (option.IsRevealed)
                    continue;

                option.Reveal();
                await _updater.RunDelay(lifetime, RevealStaggerSeconds);
            }
        }
        catch (OperationCanceledException)
        {
        }
        finally
        {
            _isRevealingAll = false;
            _revealAllButton.interactable = true;
        }
    }

    private void UpdateRevealProgress()
    {
        var revealed = CountRevealed();
        var total = _options.Count;
        var allRevealed = revealed >= total;
        var label = _source.Label;

        _title.text = allRevealed ? "REWARD UNLOCKED" : "UNVEIL YOUR REWARD";
        _status.text = allRevealed
            ? $"{label}  |  ALL {total} REVEALED"
            : $"{label}  |  {revealed} OF {total} REVEALED";
        _hint.text = allRevealed
            ? "CLICK A REVEALED RELIC TO CLAIM"
            : "FLIP SEALED CARDS OR CLAIM ANY REVEALED RELIC";

        _revealAllButton.gameObject.SetActive(allRevealed == false && _isClaiming == false);
    }

    private int CountRevealed()
    {
        var count = 0;

        foreach (var option in _options)
        {
            if (option.IsRevealed)
                count++;
        }

        return count;
    }

    private async UniTask Claim(
        IReadOnlyLifetime lifetime,
        MenuUnlockOption picked,
        UniTaskCompletionSource completion)
    {
        _isClaiming = true;
        SetOptionsInteractable(false);
        _revealAllButton.gameObject.SetActive(false);
        _title.text = "UNLOCKING...";
        _hint.text = "ADDING RELIC TO YOUR COLLECTION";

        var claimed = false;

        try
        {
            claimed = await _source.Claim(picked.Card);
        }
        catch (Exception e) when (e is NetworkRequestException || e is TimeoutException || e is OperationCanceledException)
        {
            _log.Error(e, "Claim failed");
        }

        if (lifetime.IsTerminated)
            return;

        if (claimed == false)
        {
            _isClaiming = false;
            UpdateRevealProgress();
            _hint.text = "FAILED TO UNLOCK, TRY AGAIN";
            SetOptionsInteractable(true);
            return;
        }

        completion.TrySetResult();
    }

    private void SetOptionsInteractable(bool value)
    {
        foreach (var option in _options)
            option.SetInteractable(value);
    }

    private void ClearOptions()
    {
        foreach (var option in _options)
        {
            if (option != null)
                Destroy(option.gameObject);
        }

        _options.Clear();
    }
}
