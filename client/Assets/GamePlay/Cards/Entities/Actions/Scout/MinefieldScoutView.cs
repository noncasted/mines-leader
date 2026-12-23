using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class MinefieldScoutView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _falcon;
        [SerializeField] private Sprite _shadow;
        [SerializeField] private Sprite[] _slipstream;
        [SerializeField] private Sprite[] _ring;
        [SerializeField] private Sprite[] _glint;
        [SerializeField] private Sprite[] _feather;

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
            MinefieldScoutTimeline timeline,
            Func<MinefieldScoutView> take)
        {
            if (timeline.End <= 0)
                return;

            var totalLayers = 3 + timeline.MineCount * 2 + timeline.SafeCount;
            var layers = new MinefieldScoutView[totalLayers];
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
                    layer.transform.rotation = Quaternion.identity;
                }
            }

            void Draw(int frame)
            {
                timeline.Advance(lifetime, frame);
                Clear();

                if (frame <= timeline.FlightFrames)
                {
                    var shadowPos = timeline.ShadowPosition(frame);
                    var birdPos = timeline.BirdPosition(frame);
                    var slipPos = birdPos - timeline.Direction * (1.25f * timeline.CellSize);

                    layers[0].Show(_shadow, shadowPos, 0f, 0);
                    layers[1].Show(_slipstream[(frame / 2) % _slipstream.Length], slipPos, timeline.Angle, 1);
                    layers[2].Show(_falcon[(frame / 3) % _falcon.Length], birdPos, timeline.Angle, 4);
                }

                var slot = 3;
                var targets = timeline.Targets;

                for (var i = 0; i < targets.Count; i++)
                {
                    var target = targets[i];
                    var age = frame - target.TriggerFrame;
                    var pos = target.Cell.WorldPosition;

                    if (target.IsMine)
                    {
                        if (age >= 0 && age < _ring.Length)
                            layers[slot].Show(_ring[age], pos, 0f, 2);

                        slot++;

                        if (age >= 0 && age < _glint.Length)
                            layers[slot].Show(_glint[age], pos + Vector2.up * (0.16f * timeline.CellSize), 0f, 3);

                        slot++;
                    }
                    else if (target.Opens)
                    {
                        if (age >= 0 && age < _feather.Length)
                            layers[slot].Show(_feather[age], pos, 0f, 2);

                        slot++;
                    }
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, float angle, int order)
        {
            transform.position = position;
            transform.rotation = Quaternion.Euler(0f, 0f, angle);
            _renderer.sortingOrder = _baseOrder + order;
            _renderer.sprite = sprite;
        }
    }
}
