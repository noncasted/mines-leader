using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class SoulLinkView : MonoBehaviour
    {
        private const int LinkCount = 16;
        private const int ConnectFrame = 12;
        private const int TotalFrames = 30;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _linkA;
        [SerializeField] private Sprite _linkB;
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
            Vector2 casterKing,
            Vector2 targetKing,
            float cellSize,
            Func<SoulLinkView> take)
        {
            var layers = new SoulLinkView[4 + LinkCount];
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

                var delta = targetKing - casterKing;
                var angle = Mathf.Atan2(delta.y, delta.x) * Mathf.Rad2Deg;
                var perp = delta.sqrMagnitude > 0.0001f
                    ? new Vector2(-delta.y, delta.x).normalized
                    : Vector2.up;

                var extend = EaseOut(Mathf.Clamp01((float)frame / ConnectFrame));
                var u = (float)frame / TotalFrames;
                var chainAlpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);
                var visibleLinks = Math.Max(1, (int)(LinkCount * extend));

                for (var i = 0; i < visibleLinks; i++)
                {
                    var t = (float)i / (LinkCount - 1);
                    var wave = Mathf.Sin(t * Mathf.PI * 4f + frame * 0.55f) * cellSize * 0.45f * Mathf.Sin(t * Mathf.PI);
                    var pos = Vector2.Lerp(casterKing, targetKing, t) + perp * wave;
                    var sprite = (i % 2 == 0) ? _linkA : _linkB;
                    layers[4 + i].Show(sprite, pos, angle, 1f, 1, chainAlpha);
                }

                var ringAge = frame - ConnectFrame;

                if (ringAge >= 0 && ringAge < _ring.Length)
                {
                    layers[0].Show(_ring[ringAge], casterKing, 0f, 0.78f, 0, 0.95f);
                    layers[1].Show(_ring[ringAge], targetKing, 0f, 0.78f, 0, 0.95f);
                }

                if (ringAge >= 0 && ringAge < _hit.Length)
                {
                    layers[2].Show(_hit[ringAge], casterKing, 0f, 0.75f, 2, 1f);
                    layers[3].Show(_hit[ringAge], targetKing, 0f, 0.75f, 2, 1f);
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
