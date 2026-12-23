using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class CardThiefView : MonoBehaviour
    {
        private const int PopStart = 12;
        private const int TotalFrames = 32;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _cardStolen;
        [SerializeField] private Sprite _cardGained;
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
            Vector2 fromCenter,
            Vector2 toCenter,
            float cellSize,
            Func<CardThiefView> take)
        {
            var layers = new CardThiefView[5];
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

                var r1 = frame / 2;

                if (r1 < _ring.Length)
                    layers[0].Show(_ring[r1], fromCenter, 0f, 0.8f, 0, 0.95f);

                if (frame >= 2 && frame < 13)
                {
                    var u = (frame - 2f) / 11f;
                    var pos = fromCenter + new Vector2(0f, cellSize * (0.9f - u * 1.0f));
                    layers[1].Show(_cardStolen, pos, u * 12f, 1f - 0.3f * u, 2, 1f - u);
                }

                var age2 = frame - PopStart;

                if (age2 < 0)
                    return;

                var r2 = age2 / 2;

                if (r2 < _ring.Length)
                    layers[2].Show(_ring[r2], toCenter + new Vector2(0f, -cellSize * 0.25f), 0f, 0.84f, 0, 0.95f);

                if (age2 >= 2 && age2 - 2 < _hit.Length)
                    layers[3].Show(_hit[age2 - 2], toCenter + new Vector2(0f, cellSize * 0.45f), 0f, 0.85f, 3, 1f);

                if (age2 >= 2)
                {
                    var u = (age2 - 2f) / (TotalFrames - PopStart - 2f);
                    var lift = EaseOut(Mathf.Clamp01(u * 1.85f)) * cellSize * 1.55f;
                    var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                    layers[4].Show(_cardGained, toCenter + new Vector2(0f, -cellSize * 0.6f + lift), 0f, 1.05f, 2, alpha);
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
