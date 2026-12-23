using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class OpponentBombView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _bomb;
        [SerializeField] private Sprite[] _hit;
        [SerializeField] private Sprite[] _ring;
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
            OpponentBombTimeline timeline,
            Func<OpponentBombView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new OpponentBombView[3];
            layers[0] = this;
            layers[1] = take();
            layers[2] = take();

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

                var target = timeline.TargetWorld;
                var cell = timeline.CellSize;

                if (frame < OpponentBombTimeline.ImpactFrame)
                {
                    var t = (float)frame / OpponentBombTimeline.ImpactFrame;
                    var height = (1f - t * t) * cell * 3.2f;
                    var pos = target + new Vector2(0f, height);
                    var tilt = Mathf.Sin(t * Mathf.PI * 2f) * 8f;
                    var sprite = _bomb[(frame / 2) % _bomb.Length];
                    layers[0].Show(sprite, pos, tilt, 1f, 2, 1f);
                    return;
                }

                var age = frame - OpponentBombTimeline.ImpactFrame;

                if (age < _ring.Length)
                    layers[1].Show(_ring[age], target, 0f, 0.85f, 0, 0.9f);

                if (age < _hit.Length)
                    layers[0].Show(_hit[age], target, 0f, 0.85f, 2, 1f);

                if (age < _spark.Length)
                    layers[2].Show(_spark[age], target + new Vector2(0f, cell * 0.15f), 0f, 0.8f, 1, 0.95f);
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
