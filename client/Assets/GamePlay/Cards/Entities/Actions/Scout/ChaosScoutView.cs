using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ChaosScoutView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _die;
        [SerializeField] private Sprite[] _dust;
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
            ChaosScoutTimeline timeline,
            Func<ChaosScoutView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new ChaosScoutView[1 + timeline.Targets.Count];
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

                var rollEnd = ChaosScoutTimeline.RollStartFrame + timeline.RollFrames;
                var cellSize = timeline.CellSize;

                if (frame >= ChaosScoutTimeline.RollStartFrame && frame <= rollEnd + 3)
                {
                    var u = Mathf.Clamp01((float)(frame - ChaosScoutTimeline.RollStartFrame) / timeline.RollFrames);
                    var basePos = Vector2.Lerp(timeline.StartWorld, timeline.EndWorld, u);
                    var bounce = Mathf.Abs(Mathf.Sin(u * Mathf.PI * Math.Max(2, timeline.Targets.Count))) * cellSize * 0.45f;
                    var perp = timeline.IsVertical ? Vector2.left : Vector2.up;
                    var alpha = frame > rollEnd ? Mathf.Clamp01(1f - (frame - rollEnd) / 3f) : 1f;
                    layers[0].Show(_die[(frame / 2) % _die.Length], basePos + perp * bounce, -frame * 28f, 1f, 3, alpha);
                }

                for (var i = 0; i < timeline.Targets.Count; i++)
                {
                    var target = timeline.Targets[i];
                    var age = frame - target.TriggerFrame;
                    var pos = target.Cell.WorldPosition;

                    if (target.IsMine)
                    {
                        if (age >= 0 && age < _spark.Length)
                            layers[1 + i].Show(_spark[age], pos, 0f, 0.6f, 2, 1f);
                    }
                    else
                    {
                        if (age >= 0 && age < _dust.Length)
                            layers[1 + i].Show(_dust[age], pos - new Vector2(0f, cellSize * 0.15f), 0f, 0.55f, 1, 0.85f);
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
