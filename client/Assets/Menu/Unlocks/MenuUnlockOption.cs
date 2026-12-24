using System;
using Cysharp.Threading.Tasks;
using GamePlay.UI;
using Internal;
using Meta;
using Shared;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Unlocks;

[DisallowMultipleComponent]
public class MenuUnlockOption : MonoBehaviour
{
    private static readonly Color GoldHighlight = new(0.910f, 0.757f, 0.439f, 1f);
    private static readonly Color WhiteText = new(0.922f, 0.929f, 0.914f, 1f);

    [SerializeField] private RectTransform _cardContainer;
    [SerializeField] private GameObject _cardFrontRoot;
    [SerializeField] private GameObject _cardBackRoot;
    [SerializeField] private Image _highlightOutline;
    [SerializeField] private GameObject _chevron;
    [SerializeField] private GameObject _claimBadge;
    [SerializeField] private Image _lightShaft;
    [SerializeField] private Image _pedestalGlow;
    [SerializeField] private GameObject _pedestalGoldTrim;
    [SerializeField] private Image _pedestalPlate;
    [SerializeField] private TMP_Text _pedestalLabel;
    [SerializeField] private Image _frontGroupBorder;
    [SerializeField] private Image _frontTopGem;
    [SerializeField] private Image _frontNameBanner;
    [SerializeField] private Image _backTint;
    [SerializeField] private Image _icon;
    [SerializeField] private TMP_Text _name;
    [SerializeField] private TMP_Text _description;
    [SerializeField] private TMP_Text _manaCost;
    [SerializeField] private Image[] _sparks;
    [SerializeField] private UIElementPointerHandler _pointerHandler;

    private UnlockOptionAnimator _animator;
    private UnlockOptionPalette _palette;
    private IReadOnlyLifetime _lifetime;
    private IUpdater _updater;
    private Action<MenuUnlockOption> _onRevealed;
    private Action<MenuUnlockOption> _onClaimed;
    private bool _isInteractable = true;
    private bool _isRevealed;
    private bool _isFlipping;
    private bool _isHovered;

    public CardType Card { get; private set; }
    public bool IsRevealed => _isRevealed;

    public void Setup(ICardDefinition definition, string description, int manaCost)
    {
        EnsureAnimator();

        Card = definition.Type;
        _palette = UnlockOptionPalette.For(definition.Group);
        _isInteractable = true;
        _isRevealed = false;
        _isFlipping = false;
        _isHovered = false;

        _icon.sprite = definition.Image;
        _name.text = definition.Name;
        _description.text = description;
        _manaCost.text = manaCost.ToString();

        _frontGroupBorder.color = _palette.Primary;
        _frontTopGem.color = _palette.Highlight;
        _frontNameBanner.color = _palette.Deep;
        _backTint.color = _palette.Primary;
        _highlightOutline.color = _palette.Highlight;
        _pedestalGlow.color = _palette.Primary;
        _pedestalLabel.color = _palette.Highlight;

        ApplyVisualState(revealed: false, focused: false);
    }

    public void Bind(
        IReadOnlyLifetime lifetime,
        IUpdater updater,
        Action<MenuUnlockOption> onRevealed,
        Action<MenuUnlockOption> onClaimed)
    {
        _lifetime = lifetime;
        _updater = updater;
        _onRevealed = onRevealed;
        _onClaimed = onClaimed;

        _pointerHandler.IsHovered.View(lifetime, OnHoveredChanged);
        _pointerHandler.Clicked.Advise(lifetime, OnClicked);
        _updater.RunUpdateAction(lifetime, delta => _animator.Tick(delta, _isRevealed, _isHovered, _palette.Highlight)).NoAwait();
    }

    public void Reveal()
    {
        if (_isRevealed || _isFlipping)
            return;

        PlayFlip(_lifetime).NoAwait();
    }

    public void SetInteractable(bool value)
    {
        _isInteractable = value;
    }

    public void ApplyPreviewState(bool revealed, bool focused)
    {
        EnsureAnimator();
        _isRevealed = revealed;
        _isHovered = focused;

        ApplyVisualState(revealed, focused);
        _animator.Snap(revealed, focused, _palette.Highlight);
    }

    private void EnsureAnimator()
    {
        _animator ??= new UnlockOptionAnimator(_cardContainer, _sparks);
    }

    private void OnHoveredChanged(bool hovered)
    {
        _isHovered = hovered;

        if (_isFlipping == false)
            ApplyVisualState(_isRevealed, _isHovered);
    }

    private void OnClicked()
    {
        if (_isInteractable == false || _isFlipping)
            return;

        if (_isRevealed == false)
        {
            Reveal();
            return;
        }

        _onClaimed.Invoke(this);
    }

    private async UniTask PlayFlip(IReadOnlyLifetime lifetime)
    {
        _isFlipping = true;

        try
        {
            await _animator.PlayFlip(lifetime, _updater, () => {
                _isRevealed = true;
                ApplyVisualState(revealed: true, focused: _isHovered);
                _onRevealed.Invoke(this);
            });
        }
        catch (OperationCanceledException)
        {
            // Window closed mid-flip: option is being destroyed with the screen lifetime.
        }
        finally
        {
            _isFlipping = false;
        }
    }

    private void ApplyVisualState(bool revealed, bool focused)
    {
        _cardFrontRoot.SetActive(revealed);
        _cardBackRoot.SetActive(revealed == false);

        var showFocus = revealed && focused;
        _highlightOutline.gameObject.SetActive(showFocus);
        _chevron.SetActive(showFocus);
        _claimBadge.SetActive(showFocus);
        _pedestalGoldTrim.SetActive(showFocus);

        _name.color = showFocus ? GoldHighlight : WhiteText;
        _pedestalPlate.color = showFocus ? GoldHighlight : _palette.Primary;
        _pedestalLabel.text = revealed ? _palette.Label : $"{_palette.Label} · ???";

        var shaftAlpha = showFocus ? 0.92f : (focused ? 0.68f : (revealed ? 0.55f : 0.45f));
        _lightShaft.color = new Color(_palette.Shaft.r, _palette.Shaft.g, _palette.Shaft.b, shaftAlpha);

        _animator.SyncSparks(revealed, _palette.Highlight);
    }
}
