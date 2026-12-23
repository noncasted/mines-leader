using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class BlackoutView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _wisp;
        [SerializeField] private Sprite[] _void;
        [SerializeField] private Sprite[] _ring;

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
            BlackoutTimeline timeline,
            Func<BlackoutView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new BlackoutView[1 + timeline.Cells.Count * 2];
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

                // Layer 0: Imploding shadow ring pulling inward
                if (frame < _ring.Length * 2)
                {
                    var ringIdx = _ring.Length - 1 - Math.Min(_ring.Length - 1, frame / 2);
                    var shrink = 1.15f - 0.65f * ((float)frame / (_ring.Length * 2));
                    layers[0].Show(_ring[ringIdx], timeline.CenterWorld, frame * 10f, shrink, 0, 0.75f);
                }

                var cellSize = timeline.CellSize;
                var slot = 1;

                for (var i = 0; i < timeline.Cells.Count; i++)
                {
                    var item = timeline.Cells[i];
                    var dest = item.Cell.WorldPosition;

                    if (frame >= item.StartFrame && frame < item.ApplyFrame)
                    {
                        var u = (float)(frame - item.StartFrame) / BlackoutTimeline.TravelFrames;
                        var perp = new Vector2(-(dest.y - item.SpawnWorld.y), dest.x - item.SpawnWorld.x).normalized;
                        var curve = perp * (Mathf.Sin(u * Mathf.PI) * cellSize * 0.55f * item.SwirlSign);
                        var pos = Vector2.Lerp(item.SpawnWorld, dest, u) + curve;
                        layers[slot].Show(_wisp[(frame + i) % _wisp.Length], pos, 0f, 1f, 3, 1f);
                    }

                    slot++;

                    var voidAge = frame - item.ApplyFrame;

                    if (voidAge >= 0 && voidAge < _void.Length)
                        layers[slot].Show(_void[voidAge], dest, 0f, 0.52f, 2, 0.9f);

                    slot++;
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
