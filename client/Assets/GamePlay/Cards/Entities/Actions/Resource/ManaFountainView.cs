using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ManaFountainView : MonoBehaviour
    {
        private const int TotalFrames = 30;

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
            int amount,
            Func<ManaFountainView> take)
        {
            var count = Mathf.Clamp(amount, 1, 5);
            var layers = new ManaFountainView[3 + count];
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

                var ringPos = center + new Vector2(0f, -cellSize * 0.45f);
                var r1 = frame / 2;

                if (r1 < _ring.Length)
                    layers[0].Show(_ring[r1], ringPos, 0f, 0.85f, 0, 0.95f);

                var r2 = frame - 6;

                if (r2 >= 0 && r2 < _ring.Length)
                    layers[1].Show(_ring[r2], ringPos, 0f, 0.62f, 1, 0.9f);

                var hitAge = frame - 4;

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[2].Show(_hit[hitAge], center, 0f, 0.78f, 2, 0.9f);

                if (frame < 3)
                    return;

                var u = (frame - 3f) / (TotalFrames - 3f);
                var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                var rise = EaseOut(Mathf.Clamp01(u * 1.65f));

                for (var k = 0; k < count; k++)
                {
                    var ox = count > 1
                        ? ((float)k / (count - 1) - 0.5f) * cellSize * 3.2f
                        : 0f;
                    var stagger = (k % 2 == 0) ? 1.35f : 1.85f;
                    var oy = -cellSize * 0.35f + rise * cellSize * stagger;
                    layers[3 + k].Show(_crystal, center + new Vector2(ox, oy), 0f, 0.95f, 3, alpha);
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
