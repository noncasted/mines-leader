using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class FogOfWarView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _mist;
        [SerializeField] private Sprite[] _wisp;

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
            FogOfWarTimeline timeline,
            Func<FogOfWarView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new FogOfWarView[timeline.Cells.Count * 2];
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

                var cellSize = timeline.CellSize;
                var slot = 0;

                for (var i = 0; i < timeline.Cells.Count; i++)
                {
                    var item = timeline.Cells[i];
                    var age = frame - item.StartFrame;
                    var pos = item.Cell.WorldPosition;

                    if (age >= 0 && age < _wisp.Length)
                        layers[slot].Show(_wisp[age], pos - new Vector2(0f, cellSize * 0.1f), 0.48f, 1, 0.78f);

                    slot++;

                    if (age >= 0 && age < _mist.Length)
                    {
                        var rise = cellSize * (0.04f + age * 0.04f);
                        layers[slot].Show(_mist[age], pos + new Vector2(0f, rise), 0.48f, 2, 0.82f);
                    }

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
