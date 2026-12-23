using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class EmbargoView : MonoBehaviour
    {
        private const int StampFrame = 7;
        private const int TotalFrames = 26;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _seal;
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

        public async UniTask Play(IReadOnlyLifetime lifetime, Vector2 center, Func<EmbargoView> take)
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

                var age = frame - StampFrame;

                if (age >= 0 && age < _ring.Length)
                    layers[0].Show(_ring[age], center, 0.72f, 0, 0.95f);

                var u = (float)frame / TotalFrames;
                var slam = frame < StampFrame
                    ? Mathf.Lerp(1.65f, 1.0f, EaseOut((float)frame / StampFrame))
                    : 1.0f;
                var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                layers[1].Show(_seal, center, slam * 1.1f, 1, alpha);

                if (age >= 0 && age < _hit.Length)
                    layers[2].Show(_hit[age], center, 0.85f, 2, 1f);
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
