using System;
using Cysharp.Threading.Tasks;
using GamePlay.UI;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    public interface ICardDropOptions
    {
        float Time { get; }
        float AnticipationEnd { get; }
        float ArcEnd { get; }
        float SlamEnd { get; }
        float SettleEnd { get; }
        float AnticipationOffset { get; }
        float AnticipationAngle { get; }
        float LiftHeight { get; }
        float ArcSideOffset { get; }
        float PeakScale { get; }
        float BankAngle { get; }
        Vector2 LandAngleRange { get; }
        Vector2 SquashScale { get; }
        Vector2 RestShadowOffset { get; }
        Vector2 PeakShadowOffset { get; }
        float ShakeTime { get; }
        float ShakeIntensity { get; }
        Color ImpactFlashColor { get; }
        CardSlamDustView SlamDustPrefab { get; }
    }

    public static class CardDropMotion
    {
        private const float FlashDuration = 0.08f;

        public static UniTask Play(
            IUpdater updater,
            IReadOnlyLifetime lifetime,
            ICardTransform transform,
            ICardRenderer renderer,
            ICardDropShadow shadow,
            CardDropSlot slot,
            float landAngle,
            ICardDropOptions options,
            Vector2? dropPosition,
            Action onImpact)
        {
            renderer.SetSortingLayer(CardSorting.OverlayLayer);
            renderer.SetSortingOrder(slot.SortingOrder);

            var startPosition = transform.Position;
            var startRotation = transform.Rotation;
            var startScale = transform.Scale;
            var startSpritesColor = renderer.SpritesColor;

            var endPosition = slot.Position;
            var travel = endPosition - startPosition;
            var travelDir = travel.sqrMagnitude > 0.0001f ? travel.normalized : Vector2.up;
            var anticipationPos = startPosition - travelDir * options.AnticipationOffset;
            var slamApexPos = endPosition + Vector2.up * options.LiftHeight;

            var midPoint = Vector2.Lerp(anticipationPos, slamApexPos, 0.5f);
            var sideOffset = Vector2.right * options.ArcSideOffset;
            var control = dropPosition.HasValue
                ? Vector2.Lerp(midPoint + sideOffset, dropPosition.Value, 0.35f)
                : midPoint + sideOffset;

            var duration = Mathf.Max(0.01f, options.Time);
            var elapsed = 0f;
            var impacted = false;
            var flashCleared = false;

            return updater.RunUpdateAction(lifetime, duration, delta => {
                elapsed += delta;
                var t = Mathf.Clamp01(elapsed / duration);

                Vector2 position;
                Vector2 scale;
                float rotation;
                Vector2 shadowOffset;
                float shadowAlpha;

                if (t < options.AnticipationEnd)
                {
                    var u = EaseOutQuad(t / options.AnticipationEnd);
                    position = Vector2.Lerp(startPosition, anticipationPos, u);
                    scale = Vector2.Lerp(startScale, new Vector2(1.05f, 0.93f), u);
                    rotation = Mathf.LerpAngle(startRotation, options.AnticipationAngle, u);
                    shadowOffset = options.RestShadowOffset * 0.6f;
                    shadowAlpha = Mathf.Lerp(0.25f, 0.45f, u);
                }
                else if (t < options.ArcEnd)
                {
                    var u = (t - options.AnticipationEnd) / (options.ArcEnd - options.AnticipationEnd);
                    var moveU = EaseOutCubic(u);
                    position = EvaluateQuadratic(anticipationPos, control, slamApexPos, moveU);
                    var height = Mathf.Sin(moveU * Mathf.PI * 0.85f);
                    var sx = Mathf.Lerp(0.95f, options.PeakScale, moveU);
                    var sy = Mathf.Lerp(1.08f, options.PeakScale, moveU);
                    scale = new Vector2(sx, sy);
                    rotation = Mathf.LerpAngle(options.AnticipationAngle, landAngle, moveU)
                               + Mathf.Sin(moveU * Mathf.PI) * options.BankAngle;
                    shadowOffset = Vector2.Lerp(options.RestShadowOffset, options.PeakShadowOffset, height);
                    shadowAlpha = 0.50f;
                }
                else if (t < options.SlamEnd)
                {
                    var u = EaseInCubic((t - options.ArcEnd) / (options.SlamEnd - options.ArcEnd));
                    position = Vector2.Lerp(slamApexPos, endPosition, u);
                    scale = Vector2.Lerp(Vector2.one * options.PeakScale, options.SquashScale, u);
                    rotation = landAngle;
                    shadowOffset = Vector2.Lerp(options.PeakShadowOffset, options.RestShadowOffset, u);
                    shadowAlpha = Mathf.Lerp(0.50f, 0.60f, u);
                }
                else
                {
                    if (impacted == false)
                    {
                        impacted = true;
                        onImpact?.Invoke();
                    }

                    position = endPosition;
                    rotation = landAngle;
                    shadowOffset = options.RestShadowOffset;
                    shadowAlpha = 0.52f;

                    if (t < options.SettleEnd)
                    {
                        var u = EaseOutCubic((t - options.SlamEnd) / (options.SettleEnd - options.SlamEnd));
                        scale = Vector2.Lerp(options.SquashScale, Vector2.one, u);
                    }
                    else
                    {
                        scale = Vector2.one;
                    }

                    var flashU = (t - options.SlamEnd) / FlashDuration;

                    if (flashU < 1f)
                    {
                        var flashWeight = (1f - flashU) * 0.45f;
                        renderer.SetAllColor(Color.Lerp(startSpritesColor, options.ImpactFlashColor, flashWeight));
                    }
                    else if (flashCleared == false)
                    {
                        flashCleared = true;
                        renderer.SetAllColor(startSpritesColor);
                    }
                }

                transform.SetPosition(position);
                transform.SetRotation(rotation);
                transform.SetScale(scale);
                shadow.Set(position + shadowOffset, rotation, scale, shadowAlpha);
            });
        }

        private static Vector2 EvaluateQuadratic(Vector2 start, Vector2 control, Vector2 end, float t)
        {
            var oneMinus = 1f - t;
            return oneMinus * oneMinus * start
                   + 2f * oneMinus * t * control
                   + t * t * end;
        }

        private static float EaseOutQuad(float t)
        {
            t = Mathf.Clamp01(t);
            return 1f - (1f - t) * (1f - t);
        }

        private static float EaseOutCubic(float t)
        {
            t = Mathf.Clamp01(t);
            var inv = 1f - t;
            return 1f - inv * inv * inv;
        }

        private static float EaseInCubic(float t)
        {
            t = Mathf.Clamp01(t);
            return t * t * t;
        }
    }
}
