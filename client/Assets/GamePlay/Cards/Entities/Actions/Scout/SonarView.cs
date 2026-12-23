using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class SonarView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _grid;
        [SerializeField] private Sprite _beam;
        [SerializeField] private Sprite[] _brackets;
        [SerializeField] private Sprite[] _blip;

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
            SonarTimeline timeline,
            Func<SonarView> take)
        {
            if (timeline.End <= 0)
                return;

            var totalLayers = 2 + timeline.Mines.Count * 2;
            var layers = new SonarView[totalLayers];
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
                    layer.transform.rotation = Quaternion.identity;
                    layer.transform.localScale = Vector3.one;
                }
            }

            void Draw(int frame)
            {
                timeline.Advance(lifetime, frame);
                Clear();

                var center = timeline.CenterWorld;
                var scale = timeline.RadarScale;
                var gridScale = scale;
                var gridAlpha = 1f;

                if (frame < SonarTimeline.SweepStartFrame)
                {
                    var k = EaseOut((float)frame / SonarTimeline.SweepStartFrame);
                    gridScale = scale * Math.Max(0.1f, k);
                    gridAlpha = k;
                }
                else if (frame >= SonarTimeline.FadeStartFrame)
                {
                    gridAlpha = Mathf.Clamp01(1f - (frame - SonarTimeline.FadeStartFrame) / 8f);
                }

                // Layer 0: Circular phosphor-lime tactical radar grid.
                layers[0].Show(_grid, center, 0f, gridScale, 0, gridAlpha);

                // Layer 1: Rotating 360-degree clockwise sweep beam.
                var sweepEnd = SonarTimeline.SweepStartFrame + SonarTimeline.SweepFrames;

                if (frame >= SonarTimeline.SweepStartFrame && frame <= sweepEnd)
                {
                    var u = (float)(frame - SonarTimeline.SweepStartFrame) / SonarTimeline.SweepFrames;
                    layers[1].Show(_beam, center, -u * 360f, scale, 1, 1f);
                }

                // Per-mine radar blips and locking corner reticle brackets.
                var slot = 2;
                var mines = timeline.Mines;

                for (var i = 0; i < mines.Count; i++)
                {
                    var mine = mines[i];
                    var age = frame - mine.TriggerFrame;
                    var pos = mine.Cell.WorldPosition;

                    if (age >= 0 && age < 14)
                    {
                        var bracketIndex = age < 2 ? 0 : (age < 8 ? 1 : 2);
                        var bracketAlpha = age < 10 ? 1f : Mathf.Clamp01(1f - (age - 10) / 4f);
                        layers[slot].Show(_brackets[bracketIndex], pos, 0f, 1f, 2, bracketAlpha);
                    }

                    slot++;

                    if (age >= 0 && age < _blip.Length)
                        layers[slot].Show(_blip[age], pos, 0f, 1f, 3, 1f);

                    slot++;
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, float angle, float scale, int order, float alpha)
        {
            transform.position = position;
            transform.rotation = Quaternion.Euler(0f, 0f, angle);
            transform.localScale = new Vector3(scale, scale, 1f);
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
    }
}
