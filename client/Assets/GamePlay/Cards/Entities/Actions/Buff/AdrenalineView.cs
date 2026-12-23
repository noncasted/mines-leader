using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class AdrenalineView : MonoBehaviour
    {
        private const int ImpactFrame = 8;
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _flask;
        [SerializeField] private Sprite _turn;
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

        public async UniTask Play(IReadOnlyLifetime lifetime, Vector2 center, float cellSize, Func<AdrenalineView> take)
        {
            var layers = new[] { this, take(), take(), take(), take() };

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

                if (frame < ImpactFrame)
                {
                    var t = (float)frame / ImpactFrame;
                    var drop = (1f - t * t) * cellSize * 2.2f;
                    layers[0].Show(_flask, center + new Vector2(0f, drop), 1f, 2, 1f);
                    return;
                }

                var age = frame - ImpactFrame;

                if (age < _ring.Length)
                    layers[0].Show(_ring[age], center - new Vector2(0f, cellSize * 0.25f), 0.72f, 0, 0.95f);

                if (age < _hit.Length)
                    layers[1].Show(_hit[age], center, 0.8f, 1, 1f);

                var u = (float)age / (TotalFrames - ImpactFrame);
                var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                var spread = EaseOut(Mathf.Clamp01(u * 1.8f));

                for (var i = 0; i < 3; i++)
                {
                    var ox = (i - 1) * cellSize * 1.8f * spread;
                    var arc = Mathf.Sin(Mathf.Clamp01(u * 1.5f) * Mathf.PI) * cellSize * (i == 1 ? 1.1f : 0.7f);
                    var lift = u * cellSize * 0.45f;
                    layers[2 + i].Show(_turn, center + new Vector2(ox, arc + lift), 1f, 3, alpha);
                }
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
