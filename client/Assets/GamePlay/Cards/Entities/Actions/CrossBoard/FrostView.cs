using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class FrostView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _spike;
        [SerializeField] private Sprite[] _crystal;
        [SerializeField] private Sprite[] _shatter;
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
            FrostTimeline timeline,
            Func<FrostView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new FrostView[2 + timeline.Cells.Count * 2];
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

                var center = timeline.CenterWorld;
                var cellSize = timeline.CellSize;

                // Layer 0: Central erupting ice spikes
                if (frame < _spike.Length)
                    layers[0].Show(_spike[frame], center + new Vector2(0f, cellSize * 0.25f), 0.72f, 3, 1f);

                // Layer 1: Ice shatter mist burst
                var shatterAge = frame - 3;

                if (shatterAge >= 0 && shatterAge < _shatter.Length)
                    layers[1].Show(_shatter[shatterAge], center + new Vector2(0f, cellSize * 0.1f), 0.6f, 2, 0.85f);

                // Per-cell growing ice crystals + frost impact flash
                var slot = 2;

                for (var i = 0; i < timeline.Cells.Count; i++)
                {
                    var item = timeline.Cells[i];
                    var age = frame - item.StartFrame;
                    var pos = item.Cell.WorldPosition;

                    if (age >= 0 && age < 11)
                    {
                        var stage = Math.Min(_crystal.Length - 1, age / 2);
                        var alpha = age < 7 ? 1f : Mathf.Clamp01(1f - (age - 7) / 4f);
                        layers[slot].Show(_crystal[stage], pos + new Vector2(0f, cellSize * 0.08f), 1f, 2, alpha);
                    }

                    slot++;

                    var hitAge = frame - item.ApplyFrame;

                    if (hitAge >= 0 && hitAge < _hit.Length)
                        layers[slot].Show(_hit[hitAge], pos, 0.55f, 1, 0.9f);

                    slot++;
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, float scale, int order, float alpha)
        {
            transform.position = position;
            transform.rotation = Quaternion.identity;
            transform.localScale = new Vector3(scale, scale, 1f);
            _renderer.sortingOrder = _baseOrder + order;
            _renderer.color = new Color(1f, 1f, 1f, alpha);
            _renderer.sprite = sprite;
        }
    }
}
