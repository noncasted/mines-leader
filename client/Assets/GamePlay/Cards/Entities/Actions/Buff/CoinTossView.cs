using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class CoinTossView : MonoBehaviour
    {
        private const int TotalFrames = 24;
        private const int PipCount = 5;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _turnWin;
        [SerializeField] private Sprite _turnLose;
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
            Func<CoinTossView> take)
        {
            var layers = new CoinTossView[2 + PipCount];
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

                var ring = isHeads ? _ringWin : _ringLose;
                var pip = isHeads ? _turnWin : _turnLose;

                if (frame < ring.Length)
                    layers[0].Show(ring[frame], center, 0f, 0.72f, 0, 0.95f);

                if (isHeads && frame >= 1 && frame - 1 < _spark.Length)
                    layers[1].Show(_spark[frame - 1], center, 0f, 0.9f, 1, 1f);

                var u = (float)frame / TotalFrames;
                var alpha = u < 0.7f ? 1f : Mathf.Clamp01(1f - (u - 0.7f) / 0.3f);

                for (var k = 0; k < PipCount; k++)
                {
                    var ang = Mathf.PI * 0.15f + k * (Mathf.PI * 0.7f / (PipCount - 1));
                    var spread = cellSize * (isHeads ? 2.6f : 1.7f) * u;
                    var dx = Mathf.Cos(ang) * spread;
                    var dy = isHeads
                        ? Mathf.Sin(ang) * cellSize * 2.1f * u - u * u * cellSize * 1.4f
                        : -u * u * cellSize * 1.6f + Mathf.Sin(ang) * cellSize * 0.45f * u;
                    var spin = isHeads ? (k - 2) * frame * 6f : (k - 2) * frame * 12f;
                    layers[2 + k].Show(pip, center + new Vector2(dx, dy), spin, isHeads ? 1f : 0.85f, 2, alpha);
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
    }
}
