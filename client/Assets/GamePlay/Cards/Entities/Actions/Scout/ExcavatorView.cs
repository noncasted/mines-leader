using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ExcavatorView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _auger;
        [SerializeField] private Sprite _crest;
        [SerializeField] private Sprite[] _debris;
        [SerializeField] private Sprite[] _dust;
        [SerializeField] private Sprite[] _spark;
        [SerializeField] private Sprite[] _hit;

        private IUpdater _updater;
        private int _baseOrder;

        [Inject]
        public void Construct(IUpdater updater)
        {
            _updater = updater;
            _baseOrder = _renderer.sortingOrder;
        }

        public async UniTask Play(
            IReadOnlyLifetime lifetime,
            ExcavatorTimeline timeline,
            Func<ExcavatorView> take)
        {
            if (timeline.End <= 0)
                return;

            var totalLayers = 2 + timeline.Arms.Count + timeline.MineCount * 2 + timeline.ArmSafeCount;
            var layers = new ExcavatorView[totalLayers];
            layers[0] = this;

            for (var i = 1; i < layers.Length; i++)
                layers[i] = take();

            try
            {
                var previous = -1;
                Draw(0);

                await _updater.Progression(lifetime, timeline.End * _frameTime, progress => {
                    var frame = Math.Min((int)(progress * timeline.End), timeline.End - 1);

                    if (frame == previous)
                        return;

                    previous = frame;
                    Draw(frame);
                });

                timeline.Advance(lifetime, timeline.End);
            }
            finally
            {
                Clear();
            }

            void Clear()
            {
                foreach (var layer in layers)
                {
                    layer._renderer.sprite = null;
                    layer._renderer.color = Color.white;
                }
            }

            void Draw(int frame)
            {
                timeline.Advance(lifetime, frame);
                Clear();

                var center = timeline.CenterWorld;
                var cell = timeline.CellSize;

                // Layer 0: Spinning steel auger plunging into center, vibrating, then retracting.
                if (frame <= ExcavatorTimeline.DrillEndFrame)
                {
                    float offsetY;
                    var offsetX = 0f;
                    var alpha = 1f;

                    if (frame < 6)
                    {
                        var k = EaseOut(frame / 6f);
                        offsetY = (2.15f - k * 1.55f) * cell;
                    }
                    else if (frame < ExcavatorTimeline.DrillRetractStart)
                    {
                        offsetY = (0.60f - (frame % 2 == 0 ? 0.08f : 0f)) * cell;
                        offsetX = (frame % 2 == 0 ? 0.08f : 0f) * cell;
                    }
                    else
                    {
                        var k = EaseInOut((frame - ExcavatorTimeline.DrillRetractStart) / 6f);
                        offsetY = (0.60f + k * 2.0f) * cell;

                        if (frame >= 18)
                            alpha = Mathf.Clamp01(1f - (frame - 18) / 4f);
                    }

                    layers[0].Show(_auger[(frame / 2) % _auger.Length], center + new Vector2(offsetX, offsetY), 4, alpha);
                }

                // Layer 1: Center earthen debris burst on drill impact.
                var debrisAge = frame - ExcavatorTimeline.DebrisStartFrame;

                if (debrisAge >= 0 && debrisAge < _debris.Length)
                    layers[1].Show(_debris[debrisAge], center + Vector2.up * (0.16f * cell), 1);

                // Layers 2..: Churning soil crests travelling outward along each active cross arm.
                var slot = 2;
                var arms = timeline.Arms;

                for (var i = 0; i < arms.Count; i++)
                {
                    var arm = arms[i];
                    var armEnd = ExcavatorTimeline.DrillImpactFrame + arm.Reach * ExcavatorTimeline.FramesPerRing + 4;

                    if (frame >= ExcavatorTimeline.DrillImpactFrame && frame <= armEnd)
                    {
                        var travelFrames = Math.Max(1f, arm.Reach * ExcavatorTimeline.FramesPerRing);
                        var dist = Math.Min(arm.Reach + 0.15f, (frame - ExcavatorTimeline.DrillImpactFrame) / travelFrames * (arm.Reach + 0.15f));
                        var fadeStart = ExcavatorTimeline.DrillImpactFrame + arm.Reach * ExcavatorTimeline.FramesPerRing;
                        var alpha = frame <= fadeStart ? 1f : Mathf.Clamp01(1f - (frame - fadeStart) / 4f);
                        layers[slot].Show(_crest, center + arm.Direction * (dist * cell), 2, alpha);
                    }

                    slot++;
                }

                // Per-target mine sparks & safe arm dust kicks.
                var targets = timeline.Targets;

                for (var i = 0; i < targets.Count; i++)
                {
                    var target = targets[i];
                    var age = frame - target.TriggerFrame;
                    var pos = target.Cell.WorldPosition;

                    if (target.IsMine)
                    {
                        if (age >= 0 && age < _hit.Length)
                            layers[slot].Show(_hit[age], pos + Vector2.up * (0.08f * cell), 3);

                        slot++;

                        if (age >= 0 && age < _spark.Length)
                            layers[slot].Show(_spark[age], pos + Vector2.up * (0.16f * cell), 3);

                        slot++;
                    }
                    else if (target.Opens && !target.IsCenter)
                    {
                        if (age >= 0 && age < _dust.Length)
                            layers[slot].Show(_dust[age], pos + Vector2.down * (0.16f * cell), 2, 0.75f);

                        slot++;
                    }
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, int order, float alpha = 1f)
        {
            transform.position = position;
            _renderer.sortingOrder = _baseOrder + order;
            _renderer.color = new Color(1f, 1f, 1f, alpha);
            _renderer.sprite = sprite;
        }

        private static float EaseOut(float t)
        {
            t = Mathf.Clamp01(t);
            var inv = 1f - t;
            return 1f - inv * inv * inv;
        }

        private static float EaseInOut(float t)
        {
            t = Mathf.Clamp01(t);
            return t * t * (3f - 2f * t);
        }
    }
}
