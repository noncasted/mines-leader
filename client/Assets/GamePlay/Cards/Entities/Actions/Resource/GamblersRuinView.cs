using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class GamblersRuinView : MonoBehaviour
    {
        private const int SpinFrames = 12;
        private const int TotalFrames = 32;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _wheel;
        [SerializeField] private Sprite _cardWin;
        [SerializeField] private Sprite _cardLose;
        [SerializeField] private Sprite _mana;
        [SerializeField] private Sprite[] _spark;
        [SerializeField] private Sprite[] _ringLose;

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
            bool isHeads,
            Func<GamblersRuinView> take)
        {
            var layers = new GamblersRuinView[7];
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

                if (frame < 20)
                {
                    var wu = frame / 20f;
                    var alpha = frame < 14 ? 1f : Mathf.Clamp01(1f - (frame - 14) / 6f);
                    layers[0].Show(_wheel, center, -wu * 720f, 0.95f, 1, alpha);
                }

                var age = frame - SpinFrames;

                if (age < 0)
                    return;

                var u = (float)age / (TotalFrames - SpinFrames);
                var ease = EaseOut(Mathf.Clamp01(u * 1.9f));
                var alphaOut = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);

                if (isHeads)
                {
                    if (age < _spark.Length)
                        layers[1].Show(_spark[age], center, 0f, 0.95f, 2, 1f);

                    for (var k = 0; k < 3; k++)
                    {
                        var ox = (k - 1) * cellSize * 1.65f * ease;
                        var oy = cellSize * (0.7f + u * 0.6f);
                        layers[2 + k].Show(_cardWin, center + new Vector2(ox, oy), (1 - k) * 14f, 1f, 3, alphaOut);
                    }

                    layers[5].Show(_mana, center + new Vector2(-cellSize * 0.9f * ease, cellSize * (0.1f + u * 0.85f)), 0f, 1f, 3, alphaOut);
                    layers[6].Show(_mana, center + new Vector2(cellSize * 0.9f * ease, cellSize * (0.1f + u * 0.85f)), 0f, 1f, 3, alphaOut);
                }
                else
                {
                    if (age < _ringLose.Length)
                        layers[1].Show(_ringLose[age], center, 0f, 0.78f, 0, 0.95f);

                    for (var k = 0; k < 2; k++)
                    {
                        var sgn = k == 0 ? -1f : 1f;
                        var ox = sgn * cellSize * 1.3f * ease;
                        var oy = -cellSize * u * u * 1.1f;
                        layers[2 + k].Show(_cardLose, center + new Vector2(ox, oy), -sgn * u * 35f, 0.95f, 2, alphaOut);
                    }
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
