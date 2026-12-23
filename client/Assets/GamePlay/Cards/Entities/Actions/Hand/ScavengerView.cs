using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ScavengerView : MonoBehaviour
    {
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _cardBlue;
        [SerializeField] private Sprite _cardLime;
        [SerializeField] private Sprite _cardRed;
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
            Func<ScavengerView> take)
        {
            var layers = new ScavengerView[6];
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

                if (frame >= 1 && frame - 1 < _ring.Length)
                    layers[0].Show(_ring[frame - 1], center + new Vector2(0f, -cellSize * 0.35f), 0f, 0.8f, 0, 0.95f);

                var u = (float)frame / TotalFrames;
                var fan = EaseOut(Mathf.Clamp01(u * 2.2f));
                var alpha = u < 0.74f ? 1f : Mathf.Clamp01(1f - (u - 0.74f) / 0.26f);
                var lift = cellSize * 0.45f * u;

                layers[1].Show(_cardBlue, center + new Vector2(-cellSize * 1.35f * fan, cellSize * 0.25f + lift), 18f, 1f, 1, alpha);
                layers[2].Show(_cardLime, center + new Vector2(0f, cellSize * 0.65f * fan + lift), 0f, 1.05f, 2, alpha);
                layers[3].Show(_cardRed, center + new Vector2(cellSize * 1.35f * fan, cellSize * 0.25f + lift), -18f, 1f, 1, alpha);

                var hitAge = frame - 6;

                if (hitAge >= 0 && hitAge < _hit.Length)
                {
                    layers[4].Show(_hit[hitAge], center + new Vector2(-cellSize * 1.5f, cellSize * 0.85f), 0f, 0.75f, 3, 1f);
                    layers[5].Show(_hit[hitAge], center + new Vector2(cellSize * 1.5f, cellSize * 0.15f), 0f, 0.75f, 3, 1f);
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
            var inv = 1f - t;
            return 1f - inv * inv * inv;
        }
    }
}
