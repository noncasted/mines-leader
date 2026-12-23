using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class SabotageDeckView : MonoBehaviour
    {
        private const int SlipFrame = 5;
        private const int SnapFrame = 16;
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _cardDeck;
        [SerializeField] private Sprite _cardSkull;
        [SerializeField] private Sprite[] _ring;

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
            Func<SabotageDeckView> take)
        {
            var layers = new SabotageDeckView[4];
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

                var u = (float)frame / TotalFrames;
                var alpha = u < 0.74f ? 1f : Mathf.Clamp01(1f - (u - 0.74f) / 0.26f);
                var gap = Mathf.Sin(Mathf.Clamp01(u * 1.65f) * Mathf.PI) * cellSize * 1.6f;

                layers[0].Show(_cardDeck, center + new Vector2(-cellSize * 0.55f - gap, 0f), 0f, 1f, 1, alpha);
                layers[1].Show(_cardDeck, center + new Vector2(cellSize * 0.55f + gap, 0f), 0f, 1f, 1, alpha);

                if (frame >= SlipFrame)
                {
                    var slip = EaseOut(Mathf.Clamp01((frame - SlipFrame) / 10f));
                    var oy = -cellSize * 1.9f * (1f - slip);
                    layers[2].Show(_cardSkull, center + new Vector2(0f, oy), 0f, 1.05f, 2, alpha);
                }

                var snapAge = frame - SnapFrame;

                if (snapAge >= 0 && snapAge < _ring.Length)
                    layers[3].Show(_ring[snapAge], center + new Vector2(0f, -cellSize * 0.25f), 0f, 0.72f, 0, 0.85f);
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
