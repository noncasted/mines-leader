using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class MirrorMatchView : MonoBehaviour
    {
        private const int ReflectFrame = 6;
        private const int TotalFrames = 20;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _beam;
        [SerializeField] private Sprite _cardSrc;
        [SerializeField] private Sprite _cardDst;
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
            Func<MirrorMatchView> take)
        {
            var layers = new MirrorMatchView[4];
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
                var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                var beamScaleY = EaseOut(Mathf.Clamp01(u * 3f));
                layers[0].Show(_beam, center, 0f, new Vector3(1f, beamScaleY, 1f), 1, alpha);

                var ease = EaseOut(Mathf.Clamp01(u * 2.2f));
                var offsetX = cellSize * 1.35f * ease;
                layers[1].Show(_cardSrc, center + new Vector2(-offsetX, 0f), 12f, Vector3.one, 0, alpha * 0.85f);

                if (frame >= ReflectFrame)
                {
                    layers[2].Show(_cardDst, center + new Vector2(offsetX, 0f), -12f, Vector3.one, 2, alpha);

                    var hitAge = frame - ReflectFrame;

                    if (hitAge < _hit.Length)
                        layers[3].Show(_hit[hitAge], center, 0f, new Vector3(0.9f, 0.9f, 1f), 3, 1f);
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, float angle, Vector3 scale, int order, float alpha)
        {
            transform.position = position;
            transform.rotation = Quaternion.Euler(0f, 0f, angle);
            transform.localScale = scale;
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
