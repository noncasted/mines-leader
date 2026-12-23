using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ShieldView : MonoBehaviour
    {
        private const int TotalFrames = 28;
        private const int ImpactFrame = 8;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _shield;
        [SerializeField] private Sprite[] _ring;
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

        public async UniTask Play(IReadOnlyLifetime lifetime, Vector2 center, float cellSize, Func<ShieldView> take)
        {
            var layers = new[] { this, take(), take(), take() };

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

                var age = frame - ImpactFrame;

                if (age >= 0 && age < _ring.Length)
                    layers[0].Show(_ring[age], center - new Vector2(0f, cellSize * 0.5f), 0.72f, 0, 0.95f);

                var u = (float)frame / TotalFrames;
                var drop = (1f - EaseOut(Mathf.Clamp01(u * 3.2f))) * cellSize * 2f;
                var alpha = u < 0.76f ? 1f : Mathf.Clamp01(1f - (u - 0.76f) / 0.24f);
                layers[1].Show(_shield, center + new Vector2(0f, drop), 1.05f, 1, alpha);

                if (age >= 0 && age < _spark.Length)
                    layers[2].Show(_spark[age], center, 0.85f, 2, 1f);

                var hitAge = age - 1;

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[3].Show(_hit[hitAge], center + new Vector2(-cellSize * 0.45f, cellSize * 0.15f), 0.65f, 3, 1f);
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

        private static float EaseOut(float t)
        {
            var inv = 1f - t;
            return 1f - inv * inv * inv;
        }
    }
}
