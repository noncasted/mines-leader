using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class TrebuchetAimerView : MonoBehaviour
    {
        private const int AimFrames = 14;
        private const int FlyFrames = 10;
        private const int TotalFrames = 30;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _crosshair;
        [SerializeField] private Sprite _orb;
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
            Vector2 buffsAnchor,
            float cellSize,
            Func<TrebuchetAimerView> take)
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

                if (frame <= AimFrames)
                {
                    var u = (float)frame / AimFrames;
                    var scale = Mathf.Lerp(1.35f, 0.72f, EaseOut(u));
                    layers[0].Show(_crosshair, center, frame * 8f, scale, 1, 1f);
                }

                if (frame >= AimFrames && frame <= AimFrames + FlyFrames)
                {
                    var u = (float)(frame - AimFrames) / FlyFrames;
                    var pos = Vector2.Lerp(center, buffsAnchor, u) + new Vector2(0f, Mathf.Sin(u * Mathf.PI) * cellSize * 1.4f);
                    layers[1].Show(_orb, pos, 0f, 1.1f, 2, 1f);
                }

                var hitAge = frame - (AimFrames + FlyFrames);

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[2].Show(_hit[hitAge], buffsAnchor, 0f, 0.75f, 3, 1f);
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
