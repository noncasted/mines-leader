using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class FortuneBlastView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _coin;
        [SerializeField] private Sprite[] _hit;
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
            FortuneBlastTimeline timeline,
            Func<FortuneBlastView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new FortuneBlastView[timeline.Drops.Count * 2];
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

                for (var i = 0; i < timeline.Drops.Count; i++)
                {
                    var drop = timeline.Drops[i];
                    var dest = drop.Cell.WorldPosition;

                    if (frame >= drop.StartFrame && frame < drop.ImpactFrame)
                    {
                        var t = (float)(frame - drop.StartFrame) / FortuneBlastTimeline.FallFrames;
                        var pos = dest + new Vector2(0f, (1f - t * t) * cellSize * 2.2f);
                        layers[slot].Show(_coin[(frame + i) % _coin.Length], pos, 1f, 3, 1f);
                    }
                    else
                    {
                        var age = frame - drop.ImpactFrame;

                        if (age >= 0 && age < _hit.Length)
                            layers[slot].Show(_hit[age], dest, 0.55f, 2, 1f);
                    }

                    slot++;

                    var sparkAge = frame - drop.ImpactFrame;

                    if (sparkAge >= 0 && sparkAge < _spark.Length)
                        layers[slot].Show(_spark[sparkAge], dest, 0.45f, 1, 0.9f);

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
