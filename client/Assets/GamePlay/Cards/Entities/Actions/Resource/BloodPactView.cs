using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class BloodPactView : MonoBehaviour
    {
        private const int SplitFrame = 8;
        private const int TotalFrames = 32;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _heart;
        [SerializeField] private Sprite _heartL;
        [SerializeField] private Sprite _heartR;
        [SerializeField] private Sprite _mana;
        [SerializeField] private Sprite _turn;
        [SerializeField] private Sprite[] _spark;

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
            Func<BloodPactView> take)
        {
            var layers = new BloodPactView[8];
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

                if (frame < SplitFrame)
                {
                    var jitter = (frame % 2 == 0 ? 1f : -1f) * cellSize * 0.14f;
                    layers[0].Show(_heart, center + new Vector2(jitter, 0f), 0f, 1.05f, 2, 1f);
                    return;
                }

                var splitAge = frame - SplitFrame;

                if (splitAge < 14)
                {
                    var u = splitAge / 14f;
                    var alpha = 1f - u;
                    var spread = cellSize * (0.4f + u * 1.35f);
                    var drop = -cellSize * u * 0.65f;
                    layers[0].Show(_heartL, center + new Vector2(-spread, drop), u * 22f, 1f, 1, alpha);
                    layers[1].Show(_heartR, center + new Vector2(spread, drop), -u * 22f, 1f, 1, alpha);
                }

                if (splitAge < _spark.Length)
                    layers[2].Show(_spark[splitAge], center, 0f, 0.9f, 2, 1f);

                if (splitAge >= 2)
                {
                    var u = (splitAge - 2f) / (TotalFrames - SplitFrame - 2f);
                    var alpha = u < 0.72f ? 1f : Mathf.Clamp01(1f - (u - 0.72f) / 0.28f);

                    for (var k = 0; k < 3; k++)
                    {
                        var ang = Mathf.PI * 0.2f + k * 0.9f - u * 1.2f;
                        var rx = cellSize * (0.7f + u * 1.7f);
                        var ry = cellSize * (0.5f + u * 1.0f);
                        var pos = center + new Vector2(Mathf.Cos(ang) * rx, Mathf.Sin(ang) * ry + u * cellSize * 0.55f);
                        layers[3 + k].Show(_mana, pos, 0f, 1f, 3, alpha);
                    }

                    for (var k = 0; k < 2; k++)
                    {
                        var ang = -Mathf.PI * 0.2f - k * 2.2f + u * 1.0f;
                        var rx = cellSize * (0.8f + u * 1.45f);
                        var ry = cellSize * (0.4f + u * 0.75f);
                        var pos = center + new Vector2(Mathf.Cos(ang) * rx, Mathf.Sin(ang) * ry + u * cellSize * 0.7f);
                        layers[6 + k].Show(_turn, pos, frame * 6f, 1f, 3, alpha);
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
    }
}
