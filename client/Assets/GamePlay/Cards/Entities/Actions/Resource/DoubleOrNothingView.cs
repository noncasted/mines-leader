using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class DoubleOrNothingView : MonoBehaviour
    {
        private const int SplitFrame = 8;
        private const int TotalFrames = 30;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _crystal;
        [SerializeField] private Sprite _crystalDim;
        [SerializeField] private Sprite[] _ringWin;
        [SerializeField] private Sprite[] _ringLose;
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
            Vector2 center,
            float cellSize,
            bool isHeads,
            Func<DoubleOrNothingView> take)
        {
            var layers = new DoubleOrNothingView[4];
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

                if (frame < SplitFrame)
                {
                    var u = (float)frame / SplitFrame;
                    layers[0].Show(_crystal, center, 0f, 0.85f + 0.4f * u, 2, 1f);
                    return;
                }

                var age = frame - SplitFrame;
                var ring = isHeads ? _ringWin : _ringLose;

                if (age < ring.Length)
                    layers[0].Show(ring[age], center + new Vector2(0f, -cellSize * 0.25f), 0f, 0.78f, 0, 0.95f);

                if (isHeads && age < _spark.Length)
                    layers[1].Show(_spark[age], center, 0f, 0.95f, 1, 1f);

                var uOut = (float)age / (TotalFrames - SplitFrame);
                var ease = EaseOut(Mathf.Clamp01(uOut * 1.9f));
                var alpha = uOut < 0.72f ? 1f : Mathf.Clamp01(1f - (uOut - 0.72f) / 0.28f);

                if (isHeads)
                {
                    var offsetX = cellSize * 1.65f * ease;
                    var liftY = cellSize * 0.65f * uOut;
                    layers[2].Show(_crystal, center + new Vector2(-offsetX, liftY), 0f, 1.05f, 2, alpha);
                    layers[3].Show(_crystal, center + new Vector2(offsetX, liftY), 0f, 1.05f, 2, alpha);
                }
                else
                {
                    var offsetX = cellSize * 1.4f * ease;
                    var dropY = -cellSize * 0.9f * uOut * uOut;
                    layers[2].Show(_crystalDim, center + new Vector2(-offsetX, dropY), uOut * 40f, 0.9f, 2, alpha);
                    layers[3].Show(_crystalDim, center + new Vector2(offsetX, dropY), -uOut * 40f, 0.9f, 2, alpha);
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
