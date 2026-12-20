using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class TrebuchetView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private int _flightDistance;
        [SerializeField] private Sprite[] _flight;
        [SerializeField] private Sprite[] _impact;
        [SerializeField] private Sprite[] _opponentSink;
        [SerializeField] private Sprite[] _ownSink;
        [SerializeField] private Sprite[] _opponentCounts;
        [SerializeField] private Sprite[] _ownCounts;
        [SerializeField] private Sprite[] _rim;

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
            TrebuchetTimeline timeline,
            bool mirror,
            IReadOnlyList<IBoardCell> targets,
            IReadOnlyList<(IBoardCell Cell, int Count)> changes,
            Func<TrebuchetView> take,
            Action<int> close,
            Func<UniTask> updateCounts)
        {
            var first = targets[0];
            var sink = mirror ? _ownSink : _opponentSink;
            var digits = mirror ? _ownCounts : _opponentCounts;
            var pixels = _flight[0].pixelsPerUnit;
            var offset = (timeline.Center - first.BoardPosition) * first.Source.ConstructionDataData.CellSize;
            var layers = new TrebuchetView[targets.Count + changes.Count];

            for (var i = 0; i < layers.Length; i++)
                layers[i] = take();

            var previous = int.MinValue;
            await Run(-_flight.Length, TrebuchetTimeline.CountStart);
            lifetime.Token.ThrowIfCancellationRequested();
            await updateCounts();
            lifetime.Token.ThrowIfCancellationRequested();
            await Run(TrebuchetTimeline.CountStart, 30);

            UniTask Run(int start, int end)
            {
                Draw(start);
                var length = end - start;
                return _updater.Progression(lifetime, length * _frameTime, progress =>
                    Draw(start + Mathf.Min(Mathf.FloorToInt(progress * length), length - 1)));
            }

            void Draw(int frame)
            {
                if (frame == previous)
                    return;

                previous = frame;
                timeline.Advance(frame, close);
                var origin = first.WorldPosition + offset;

                // The vertical arc, shadow and trailing chips are baked into the same pixel-art frame.
                if (frame < 0)
                {
                    var dx = Mathf.Round(_flightDistance * (float)-frame / _flight.Length) / pixels;
                    origin.x += mirror ? -dx : dx;
                    Show(_flight[_flight.Length + frame], origin, true, mirror);
                }
                else
                {
                    Show(frame < _impact.Length ? _impact[frame] : null, origin, true, mirror);
                }

                var rim = Mathf.Max(0, frame - TrebuchetTimeline.RimStart);

                for (var i = 0; i < targets.Count; i++)
                {
                    var step = timeline.SinkAge(i, frame);
                    if (step < 0 || rim >= _rim.Length)
                    {
                        layers[i]._renderer.sprite = null;
                        continue;
                    }

                    var sprite = step < sink.Length ? sink[step] : _rim[rim];
                    layers[i].Show(sprite, targets[i].WorldPosition);
                }

                var age = frame - TrebuchetTimeline.CountStart;

                for (var i = 0; i < changes.Count; i++)
                {
                    var change = changes[i];
                    var sprite = age >= 0 && age < 4 ? digits[change.Count * 2 + age / 2] : null;
                    layers[targets.Count + i].Show(sprite, change.Cell.WorldPosition);
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, bool foreground = false, bool mirror = false)
        {
            transform.position = position;
            _renderer.sortingOrder = _baseOrder + (foreground ? 1 : 0);
            _renderer.flipX = mirror;
            _renderer.sprite = sprite;
        }
    }
}
