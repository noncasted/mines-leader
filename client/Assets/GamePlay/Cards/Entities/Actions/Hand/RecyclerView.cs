using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class RecyclerView : MonoBehaviour
    {
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _cardOld;
        [SerializeField] private Sprite _cardNew;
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
            Func<RecyclerView> take)
        {
            var layers = new RecyclerView[5];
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

                if (frame < 16)
                {
                    var uOld = frame / 16f;
                    var pos = center + new Vector2(-cellSize * 2.5f * uOld, -cellSize * 0.65f * uOld);
                    layers[0].Show(_cardOld, pos, uOld * 45f, 1f, 1, 1f - uOld);
                }

                var ringAge = frame - 4;

                if (ringAge >= 0 && ringAge < _ring.Length)
                    layers[1].Show(_ring[ringAge], center + new Vector2(0f, -cellSize * 0.35f), 0f, 0.78f, 0, 0.95f);

                var hitAge = frame - 7;

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[2].Show(_hit[hitAge], center + new Vector2(cellSize * 0.9f, cellSize * 0.35f), 0f, 0.8f, 3, 1f);

                if (frame >= 7)
                {
                    var uNew = (frame - 7f) / (TotalFrames - 7f);
                    var ease = EaseOut(Mathf.Clamp01(uNew * 1.85f));
                    var alpha = uNew < 0.72f ? 1f : Mathf.Clamp01(1f - (uNew - 0.72f) / 0.28f);
                    var lift = cellSize * 0.55f * uNew;

                    layers[3].Show(_cardNew, center + new Vector2(cellSize * 0.65f * ease, cellSize * 0.35f + lift), 6f, 1.02f, 2, alpha);
                    layers[4].Show(_cardNew, center + new Vector2(cellSize * 1.85f * ease, cellSize * 0.1f + lift), -10f, 1.02f, 2, alpha);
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
