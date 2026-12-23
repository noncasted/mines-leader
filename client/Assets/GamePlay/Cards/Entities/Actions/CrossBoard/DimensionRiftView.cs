using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class DimensionRiftView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _sigil;
        [SerializeField] private Sprite[] _ring;
        [SerializeField] private Sprite[] _star;
        [SerializeField] private Sprite[] _flash;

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
            DimensionRiftTimeline timeline,
            Func<DimensionRiftView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new DimensionRiftView[8];
            layers[0] = this;

            for (var i = 1; i < layers.Length; i++)
                layers[i] = take();

            try
            {
                var previous = -1;
                Draw(0);

                await _updater.Progression(lifetime, timeline.End * _frameTime, progress => {
                    var frame = Math.Min((int)(progress * timeline.End), timeline.End - 1);

                    if (frame == previous)
                        return;

                    previous = frame;
                    Draw(frame);
                });

                timeline.Advance(lifetime, timeline.End);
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
                timeline.Advance(lifetime, frame);
                Clear();

                DrawVortex(0, timeline.OwnerCenterWorld, 1f, frame);
                DrawVortex(4, timeline.TargetCenterWorld, -1f, frame);
            }

            void DrawVortex(int offset, Vector2 center, float spinSign, int frame)
            {
                var scale = timeline.VortexScale;
                var u = (float)frame / timeline.End;
                var envelope = Mathf.Sin(u * Mathf.PI);

                // Rotating arcane sigil vortex
                var sigilIdx = Math.Min(_sigil.Length - 1, (int)(u * _sigil.Length));
                var pinch = 1f - 0.35f * Mathf.Exp(-Mathf.Pow((frame - DimensionRiftTimeline.SwapFrame) / 4f, 2f));
                layers[offset].Show(
                    _sigil[sigilIdx],
                    center,
                    spinSign * frame * 16f,
                    scale * pinch * 0.9f,
                    1,
                    Mathf.Clamp01(envelope * 1.4f));

                // Void shockwave ring on swap
                var swapAge = frame - (DimensionRiftTimeline.SwapFrame - 1);

                if (swapAge >= 0 && swapAge < _ring.Length)
                    layers[offset + 1].Show(_ring[swapAge], center, 0f, scale * 0.72f, 0, 0.9f);

                if (swapAge >= 0 && swapAge < _flash.Length)
                    layers[offset + 2].Show(_flash[swapAge], center, spinSign * swapAge * 20f, scale * 0.9f, 2, 1f);

                if (swapAge >= 0 && swapAge < _star.Length)
                    layers[offset + 3].Show(_star[swapAge], center, 0f, scale * 0.85f, 3, 1f);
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
