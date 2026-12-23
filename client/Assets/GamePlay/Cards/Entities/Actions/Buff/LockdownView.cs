using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class LockdownView : MonoBehaviour
    {
        private const int SnapFrame = 8;
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _cuffs;
        [SerializeField] private Sprite _turnDim;
        [SerializeField] private Sprite[] _spark;

        private IUpdater _updater;
        private int _baseOrder;

        [Inject]
        public void Construct(IUpdater updater)
        {
            _updater = updater;
            _baseOrder = _renderer.sortingOrder;
        }

        public async UniTask Play(IReadOnlyLifetime lifetime, Vector2 center, float cellSize, Func<LockdownView> take)
        {
            var layers = new[] { this, take(), take() };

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
                var alpha = u < 0.74f ? 1f : Mathf.Clamp01(1f - (u - 0.74f) / 0.26f);
                var drop = (1f - EaseOut(Mathf.Clamp01((float)frame / SnapFrame))) * cellSize * 1.8f;

                // Dimmed Turn pip locked behind the steel handcuffs
                layers[0].Show(_turnDim, center, 1.05f, 0, alpha * 0.9f);
                layers[1].Show(_cuffs, center + new Vector2(0f, drop), 1.1f, 1, alpha);

                var age = frame - SnapFrame;

                if (age >= 0 && age < _spark.Length)
                    layers[2].Show(_spark[age], center, 0.85f, 2, 1f);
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
