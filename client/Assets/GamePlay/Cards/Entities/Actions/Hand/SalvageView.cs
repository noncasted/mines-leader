using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class SalvageView : MonoBehaviour
    {
        private const int PickFrame = 10;
        private const int TotalFrames = 28;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _cardDim;
        [SerializeField] private Sprite _cardPick;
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
            int chosenIndex,
            Func<SalvageView> take)
        {
            var chosen = Mathf.Clamp(chosenIndex, 0, 2);
            var layers = new SalvageView[5];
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
                var fan = EaseOut(Mathf.Clamp01(u * 2.5f));
                var sideAlpha = frame < 14 ? 0.85f : Mathf.Clamp01(0.85f * (1f - (frame - 14f) / 8f));
                var pickAlpha = u < 0.74f ? 1f : Mathf.Clamp01(1f - (u - 0.74f) / 0.26f);
                var pickAge = frame - PickFrame;
                var lift = pickAge > 0 ? EaseOut(Mathf.Clamp01(pickAge / 12f)) * cellSize * 1.15f : 0f;

                var chosenPos = center;

                for (var k = 0; k < 3; k++)
                {
                    var ox = (k - 1) * cellSize * 1.75f * fan;
                    var isChosen = k == chosen;

                    if (isChosen)
                    {
                        chosenPos = center + new Vector2(ox, lift);
                        var sprite = pickAge >= 0 ? _cardPick : _cardDim;
                        layers[2 + k].Show(sprite, chosenPos, 0f, pickAge >= 0 ? 1.08f : 1f, 2, pickAlpha);
                    }
                    else if (sideAlpha > 0.01f)
                    {
                        layers[2 + k].Show(_cardDim, center + new Vector2(ox, -cellSize * 0.25f), (1 - k) * 10f, 0.92f, 1, sideAlpha);
                    }
                }

                if (pickAge >= 0 && pickAge < _ring.Length)
                    layers[0].Show(_ring[pickAge], center + new Vector2(0f, -cellSize * 0.35f), 0f, 0.78f, 0, 0.9f);

                if (pickAge >= 0 && pickAge < _hit.Length)
                    layers[1].Show(_hit[pickAge], chosenPos, 0f, 0.9f, 3, 1f);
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
