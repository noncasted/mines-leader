using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class CarpetBombView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _roller;
        [SerializeField] private Sprite[] _debris;
        [SerializeField] private Sprite[] _dust;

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
            CarpetBombTimeline timeline,
            Func<CarpetBombView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new CarpetBombView[1 + timeline.Targets.Count * 2];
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

                var rollEnd = CarpetBombTimeline.RollStartFrame + timeline.RollFrames;

                if (frame >= CarpetBombTimeline.RollStartFrame && frame <= rollEnd + 3)
                {
                    var u = Mathf.Clamp01((float)(frame - CarpetBombTimeline.RollStartFrame) / timeline.RollFrames);
                    var pos = Vector2.Lerp(timeline.StartWorld, timeline.EndWorld, u);
                    var alpha = frame > rollEnd ? Mathf.Clamp01(1f - (frame - rollEnd) / 3f) : 1f;
                    var sprite = _roller[(frame / 2) % _roller.Length];
                    layers[0].Show(sprite, pos, timeline.RollerAngle, 0.95f, 3, alpha);
                }

                var slot = 1;
                var targets = timeline.Targets;

                for (var i = 0; i < targets.Count; i++)
                {
                    var target = targets[i];
                    var age = frame - target.TriggerFrame;
                    var pos = target.Cell.WorldPosition;

                    if (age >= 0 && age < _debris.Length)
                        layers[slot].Show(_debris[age], pos, 0f, 0.65f, 2, 1f);

                    slot++;

                    if (age >= 0 && age < _dust.Length)
                        layers[slot].Show(_dust[age], pos, 0f, 0.65f, 1, 0.85f);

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
