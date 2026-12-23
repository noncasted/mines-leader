using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class HandScrambleView : MonoBehaviour
    {
        private const int CardCount = 5;
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _card;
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
            Func<HandScrambleView> take)
        {
            var layers = new HandScrambleView[2 + CardCount];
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

                if (frame < _ring.Length)
                    layers[0].Show(_ring[frame], center, 0f, 0.85f, 0, 0.95f);

                var hitAge = frame - 12;

                if (hitAge >= 0 && hitAge < _hit.Length)
                    layers[1].Show(_hit[hitAge], center, 0f, 0.9f, 2, 1f);

                var u = (float)frame / TotalFrames;
                var dist = Mathf.Sin(u * Mathf.PI) * cellSize * 2.5f;
                var alpha = u < 0.74f ? 1f : Mathf.Clamp01(1f - (u - 0.74f) / 0.26f);

                for (var k = 0; k < CardCount; k++)
                {
                    var ang = -Mathf.PI + k * (2f * Mathf.PI / CardCount) + u * 1.4f;
                    var pos = center + new Vector2(Mathf.Cos(ang) * dist, Mathf.Sin(ang) * dist * 0.6f);
                    layers[2 + k].Show(_card, pos, u * 240f + k * 60f, 1f, 1, alpha);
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
