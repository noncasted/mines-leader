using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ChaosDiamondView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _prism;
        [SerializeField] private Sprite[] _hit;
        [SerializeField] private Sprite[] _spark;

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
            ChaosDiamondTimeline timeline,
            Func<ChaosDiamondView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new ChaosDiamondView[3];
            layers[0] = this;
            layers[1] = take();
            layers[2] = take();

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
                var pulseEnd = ChaosDiamondTimeline.PulseStartFrame + timeline.PulseFrames;

                if (frame >= ChaosDiamondTimeline.PulseStartFrame && frame <= pulseEnd)
                {
                    var u = (float)(frame - ChaosDiamondTimeline.PulseStartFrame) / timeline.PulseFrames;
                    var scale = Mathf.Lerp(0.15f, timeline.MaxScale, u);
                    var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                    layers[0].Show(_prism, center, scale, 3, alpha);
                }

                var hitAge = frame - ChaosDiamondTimeline.PulseStartFrame;

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[1].Show(_hit[hitAge], center, 0.85f, 2, 1f);

                if (hitAge >= 0 && hitAge < _spark.Length)
                    layers[2].Show(_spark[hitAge], center, 0.9f, 1, 0.9f);
            }
        }

        private void Show(Sprite sprite, Vector2 position, float scale, int order, float alpha)
        {
            transform.position = position;
            transform.rotation = Quaternion.identity;
            transform.localScale = new Vector3(scale, scale, 1f);
            _renderer.sortingOrder = _baseOrder + order;
            _renderer.color = new Color(1f, 1f, 1f, alpha);
            _renderer.sprite = sprite;
        }
    }
}
