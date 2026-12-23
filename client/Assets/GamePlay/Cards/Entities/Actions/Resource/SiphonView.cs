using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class SiphonView : MonoBehaviour
    {
        private const int NodeCount = 18;
        private const int OrbCount = 3;
        private const int TotalFrames = 30;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _nodeA;
        [SerializeField] private Sprite _nodeB;
        [SerializeField] private Sprite _mana;
        [SerializeField] private Sprite[] _ringDrain;
        [SerializeField] private Sprite[] _ringGain;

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
            Vector2 fromKing,
            Vector2 toKing,
            float cellSize,
            Func<SiphonView> take)
        {
            var layers = new SiphonView[2 + NodeCount + OrbCount];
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

                var delta = toKing - fromKing;
                var angle = Mathf.Atan2(delta.y, delta.x) * Mathf.Rad2Deg;
                var perp = delta.sqrMagnitude > 0.0001f
                    ? new Vector2(-delta.y, delta.x).normalized
                    : Vector2.up;

                if (frame < _ringDrain.Length)
                    layers[0].Show(_ringDrain[frame], fromKing, 0f, 0.78f, 0, 0.95f);

                var gainAge = frame - 18;

                if (gainAge >= 0 && gainAge < _ringGain.Length)
                    layers[1].Show(_ringGain[gainAge], toKing, 0f, 0.82f, 0, 0.95f);

                var u = (float)frame / TotalFrames;
                var arcAlpha = u < 0.74f ? 0.95f : Mathf.Clamp01(1f - (u - 0.74f) / 0.26f);

                for (var i = 0; i < NodeCount; i++)
                {
                    var t = (float)i / (NodeCount - 1);
                    var arc = Mathf.Sin(t * Mathf.PI) * cellSize * 1.4f;
                    var wave = Mathf.Sin(t * Mathf.PI * 3f - frame * 0.5f) * cellSize * 0.45f * Mathf.Sin(t * Mathf.PI);
                    var pos = Vector2.Lerp(fromKing, toKing, t) + Vector2.up * arc + perp * wave;
                    layers[2 + i].Show((i % 2 == 0) ? _nodeA : _nodeB, pos, angle, 0.95f, 1, arcAlpha);
                }

                for (var k = 0; k < OrbCount; k++)
                {
                    var mu = Mathf.Clamp01(u * 1.35f - k * 0.2f);

                    if (mu > 0.01f && mu < 0.99f)
                    {
                        var arc = Mathf.Sin(mu * Mathf.PI) * cellSize * 1.4f;
                        var pos = Vector2.Lerp(fromKing, toKing, mu) + Vector2.up * arc;
                        layers[2 + NodeCount + k].Show(_mana, pos, 0f, 1.05f, 2, 1f);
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
