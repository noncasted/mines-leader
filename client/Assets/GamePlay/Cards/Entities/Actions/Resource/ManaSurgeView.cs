using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ManaSurgeView : MonoBehaviour
    {
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _crystal;
        [SerializeField] private Sprite[] _ring;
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
            Vector2 center,
            float cellSize,
            Func<ManaSurgeView> take)
        {
            var layers = new ManaSurgeView[5];
            layers[0] = this;

            for (var i = 1; i < layers.Length; i++)
                layers[i] = take();

            try
            {
                var previous = -1;
                Draw(0);

                await _updater.Progression(lifetime, TotalFrames * _frameTime, progress => {
                    var frame = Math.Min((int)(progress * TotalFrames), TotalFrames - 1);

                    if (frame == previous)
                        return;

                    previous = frame;
                    Draw(frame);
                });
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
                Clear();

                var ringIdx = frame / 2;

                if (ringIdx < _ring.Length)
                    layers[0].Show(_ring[ringIdx], center + new Vector2(0f, -cellSize * 0.35f), 0f, 0.8f, 0, 0.95f);

                var hitAge = frame - 5;

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[1].Show(_hit[hitAge], center + new Vector2(0f, cellSize * 0.35f), 0f, 0.9f, 2, 1f);

                var u = (float)frame / TotalFrames;
                var ease = EaseOut(Mathf.Clamp01(u * 2.2f));
                var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                var lift = cellSize * 0.45f * u;

                layers[2].Show(_crystal, center + new Vector2(-cellSize * 1.55f * ease, -cellSize * 0.1f + lift), 0f, 1f, 1, alpha);
                layers[3].Show(_crystal, center + new Vector2(0f, cellSize * 0.95f * ease + lift), 0f, 1.1f, 1, alpha);
                layers[4].Show(_crystal, center + new Vector2(cellSize * 1.55f * ease, -cellSize * 0.1f + lift), 0f, 1f, 1, alpha);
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
            var inv = 1f - t;
            return 1f - inv * inv * inv;
        }
    }
}
