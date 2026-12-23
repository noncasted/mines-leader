using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class MysticDrawView : MonoBehaviour
    {
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _cardWin;
        [SerializeField] private Sprite _cardLose;
        [SerializeField] private Sprite[] _ring;
        [SerializeField] private Sprite[] _hit;
        [SerializeField] private Sprite[] _smoke;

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
            Func<MysticDrawView> take)
        {
            var layers = new MysticDrawView[4];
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

                var ring = isHeads ? _ring : _smoke;
                var ringIdx = frame / 2;

                if (ringIdx < ring.Length)
                    layers[0].Show(ring[ringIdx], center + new Vector2(0f, -cellSize * 0.35f), 0f, 0.8f, 0, 0.95f);

                if (isHeads && frame >= 3 && frame - 3 < _hit.Length)
                    layers[1].Show(_hit[frame - 3], center, 0f, 0.9f, 2, 1f);

                if (frame < 4)
                    return;

                var u = (frame - 4f) / (TotalFrames - 4f);
                var ease = EaseOut(Mathf.Clamp01(u * 1.9f));
                var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);

                if (isHeads)
                {
                    var ox = cellSize * 1.25f * ease;
                    var oy = cellSize * (0.4f + u * 0.75f);
                    layers[2].Show(_cardWin, center + new Vector2(-ox, oy), 12f, 1.05f, 1, alpha);
                    layers[3].Show(_cardWin, center + new Vector2(ox, oy), -12f, 1.05f, 1, alpha);
                }
                else
                {
                    var ox = cellSize * 1.2f * (1f - ease * 0.6f);
                    var oy = cellSize * (0.6f - u * 1.15f);
                    layers[2].Show(_cardLose, center + new Vector2(-ox, oy), -u * 35f, 0.9f, 1, alpha);
                    layers[3].Show(_cardLose, center + new Vector2(ox, oy), u * 35f, 0.9f, 1, alpha);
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
