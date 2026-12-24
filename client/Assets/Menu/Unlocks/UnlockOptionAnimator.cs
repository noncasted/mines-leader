using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;
using UnityEngine.UI;

namespace Menu.Unlocks;

public sealed class UnlockOptionAnimator
{
    private const float SealedHoverLift = 12f;
    private const float RevealedHoverLift = 38f;
    private const float HoverLerpSpeed = 14f;
    private const float FlipHalfDuration = 0.12f;
    private const float SparkBurstDuration = 0.42f;
    private const float SparkBurstDistance = 30f;

    private static readonly Color GoldHighlight = new(0.910f, 0.757f, 0.439f, 1f);

    public UnlockOptionAnimator(RectTransform cardContainer, Image[] sparks)
    {
        _cardContainer = cardContainer;
        _sparks = sparks;
        _cardBasePosition = cardContainer.anchoredPosition;
        _sparkBasePositions = new Vector2[sparks.Length];

        for (var i = 0; i < sparks.Length; i++)
            _sparkBasePositions[i] = sparks[i].rectTransform.anchoredPosition;
    }

    private readonly RectTransform _cardContainer;
    private readonly Image[] _sparks;
    private readonly Vector2 _cardBasePosition;
    private readonly Vector2[] _sparkBasePositions;

    private float _pulseTime;

    public void Tick(float delta, bool revealed, bool hovered, Color highlight)
    {
        var targetLift = hovered ? (revealed ? RevealedHoverLift : SealedHoverLift) : 0f;
        var targetPosition = _cardBasePosition + new Vector2(0f, targetLift);
        _cardContainer.anchoredPosition = Vector2.Lerp(
            _cardContainer.anchoredPosition,
            targetPosition,
            Mathf.Clamp01(delta * HoverLerpSpeed));

        if (revealed == false)
        {
            _pulseTime += delta;
            UpdateSealedSparks(_pulseTime, highlight);
        }
    }

    public void Snap(bool revealed, bool focused, Color highlight)
    {
        var lift = focused ? (revealed ? RevealedHoverLift : SealedHoverLift) : 0f;
        _cardContainer.anchoredPosition = _cardBasePosition + new Vector2(0f, lift);
        _cardContainer.localScale = Vector3.one;

        if (revealed)
            HideSparks();
        else
            UpdateSealedSparks(_pulseTime, highlight);
    }

    public void SyncSparks(bool revealed, Color highlight)
    {
        if (revealed)
            HideSparks();
        else
            UpdateSealedSparks(_pulseTime, highlight);
    }

    public async UniTask PlayFlip(IReadOnlyLifetime lifetime, IUpdater updater, Action onMidFlip)
    {
        var elapsed = 0f;

        await updater.RunUpdateAction(lifetime, FlipHalfDuration, delta => {
            elapsed += delta;
            var progress = Mathf.Clamp01(elapsed / FlipHalfDuration);
            _cardContainer.localScale = new Vector3(Mathf.Lerp(1f, 0f, progress * progress), 1f, 1f);
        });

        onMidFlip.Invoke();
        PlaySparkBurst(lifetime, updater).NoAwait();

        elapsed = 0f;
        var secondHalf = FlipHalfDuration * 1.15f;

        await updater.RunUpdateAction(lifetime, secondHalf, delta => {
            elapsed += delta;
            var progress = Mathf.Clamp01(elapsed / secondHalf);
            var eased = 1f - Mathf.Pow(1f - progress, 3f);
            var scaleY = 1f + Mathf.Sin(progress * Mathf.PI) * 0.04f;
            _cardContainer.localScale = new Vector3(eased, scaleY, 1f);
        });

        _cardContainer.localScale = Vector3.one;
    }

    private async UniTask PlaySparkBurst(IReadOnlyLifetime lifetime, IUpdater updater)
    {
        var elapsed = 0f;

        try
        {
            await updater.RunUpdateAction(lifetime, SparkBurstDuration, delta => {
                elapsed += delta;
                var progress = Mathf.Clamp01(elapsed / SparkBurstDuration);
                var alpha = 1f - progress;

                for (var i = 0; i < _sparks.Length; i++)
                {
                    var spark = _sparks[i];
                    var origin = _sparkBasePositions[i];
                    var direction = origin.sqrMagnitude > 0.01f ? origin.normalized : Vector2.up;
                    spark.rectTransform.anchoredPosition = origin + direction * (SparkBurstDistance * progress);
                    spark.color = new Color(GoldHighlight.r, GoldHighlight.g, GoldHighlight.b, alpha);
                }
            });

            HideSparks();
        }
        catch (OperationCanceledException)
        {
            // Screen closed while spark burst was playing.
        }
    }

    private void UpdateSealedSparks(float time, Color highlight)
    {
        for (var i = 0; i < _sparks.Length; i++)
        {
            var spark = _sparks[i];
            var phase = time * 2.4f + i * 1.57f;
            var alpha = 0.35f + 0.55f * (0.5f + 0.5f * Mathf.Sin(phase));
            var tint = i % 2 == 0 ? highlight : GoldHighlight;
            spark.rectTransform.anchoredPosition = _sparkBasePositions[i] + new Vector2(0f, Mathf.Sin(phase) * 5f);
            spark.color = new Color(tint.r, tint.g, tint.b, alpha);
        }
    }

    private void HideSparks()
    {
        for (var i = 0; i < _sparks.Length; i++)
        {
            var color = _sparks[i].color;
            _sparks[i].color = new Color(color.r, color.g, color.b, 0f);
            _sparks[i].rectTransform.anchoredPosition = _sparkBasePositions[i];
        }
    }
}
