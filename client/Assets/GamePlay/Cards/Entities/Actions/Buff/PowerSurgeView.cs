using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class PowerSurgeView : MonoBehaviour
    {
        private const int TotalFrames = 26;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _card;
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

        public async UniTask Play(IReadOnlyLifetime lifetime, Vector2 center, float cellSize, Func<PowerSurgeView> take)
        {
            var layers = new[] { this, take(), take(), take(), take() };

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

                var u = (float)frame / TotalFrames;
                var spread = EaseOut(Mathf.Clamp01(u * 2.5f));
                var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);

                for (var i = 0; i < 3; i++)
                {
                    var idx = i - 1;
                    var offset = new Vector2(idx * cellSize * 1.45f * spread, (i == 1 ? 0.35f : 0.1f) * cellSize * spread);
                    var angle = -idx * 20f * spread;
                    layers[i].Show(_card, center + offset, angle, 1f, i, alpha);
                }

                var sparkAge = frame - 4;

                if (sparkAge >= 0 && sparkAge < _spark.Length)
                    layers[3].Show(_spark[sparkAge], center, 0f, 1.05f, 3, 1f);

                if (sparkAge >= 0 && sparkAge < _hit.Length)
                    layers[4].Show(_hit[sparkAge], center, 0f, 0.85f, 4, 0.95f);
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
