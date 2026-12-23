using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class FocusView : MonoBehaviour
    {
        private const int LockFrame = 12;
        private const int TotalFrames = 26;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _lens;
        [SerializeField] private Sprite _eye;
        [SerializeField] private Sprite[] _hit;

        private IUpdater _updater;
        private int _baseOrder;

        [Inject]
        public void Construct(IUpdater updater)
        {
            _updater = updater;
            _baseOrder = _renderer.sortingOrder;
        }

        public async UniTask Play(IReadOnlyLifetime lifetime, Vector2 center, Func<FocusView> take)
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

                if (frame <= LockFrame)
                {
                    var u = (float)frame / LockFrame;
                    var scale = Mathf.Lerp(1.25f, 0.3f, EaseOut(u));
                    layers[0].Show(_lens, center, frame * 12f, scale, 0, 0.95f);
                }

                if (frame >= LockFrame - 3)
                {
                    var u = (float)(frame - (LockFrame - 3)) / (TotalFrames - (LockFrame - 3));
                    var alpha = u < 0.7f ? 1f : Mathf.Clamp01(1f - (u - 0.7f) / 0.3f);
                    layers[1].Show(_eye, center, 0f, 1.05f, 1, alpha);
                }

                var hitAge = frame - LockFrame;

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[2].Show(_hit[hitAge], center, 0f, 0.85f, 2, 1f);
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
