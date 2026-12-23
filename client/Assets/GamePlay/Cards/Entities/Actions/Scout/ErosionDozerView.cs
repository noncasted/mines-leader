using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ErosionDozerView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _heave;
        [SerializeField] private Sprite[] _opponentLift;
        [SerializeField] private Sprite _mine;
        [SerializeField] private Sprite _ownOpen;
        [SerializeField] private Sprite _opponentOpen;
        [SerializeField] private Sprite[] _ownCounts;
        [SerializeField] private Sprite[] _opponentCounts;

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
            ErosionDozerTimeline timeline,
            bool own,
            Func<ErosionDozerView> take)
        {
            var open = own ? _ownOpen : _opponentOpen;
            var digits = own ? _ownCounts : _opponentCounts;
            var targets = timeline.Targets;
            var mines = timeline.Mines;
            var changes = timeline.Changes;
            var layers = new ErosionDozerView[Math.Max(targets.Count + 2 * mines.Count, changes.Count)];
            layers[0] = this;

            for (var i = 1; i < layers.Length; i++)
                layers[i] = take();

            await Run(0, timeline.Detonation, DrawSoil);
            lifetime.Token.ThrowIfCancellationRequested();

            var fragments = Scatter();
            var explosions = timeline.Explode(lifetime);
            await UniTask.WhenAll(fragments, explosions);

            await timeline.Reveal(lifetime);
            await Run(0, 8, DrawCounts);

            async UniTask Scatter()
            {
                await Run(timeline.Detonation, timeline.End, DrawSoil);
                lifetime.Token.ThrowIfCancellationRequested();
                Clear();
            }

            UniTask Run(int start, int end, Action<int> draw)
            {
                var previous = start;
                draw(start);
                var length = end - start;

                return _updater.Progression(lifetime, length * _frameTime, progress => {
                    var frame = start + Math.Min((int)(progress * length), length - 1);

                    if (frame == previous)
                        return;

                    previous = frame;
                    draw(frame);
                });
            }

            void Clear()
            {
                foreach (var layer in layers)
                    layer._renderer.sprite = null;
            }

            void DrawSoil(int frame)
            {
                timeline.Advance(lifetime, frame);
                Clear();

                // Each strip contains one tile's tumble and a different set of ballistic chip paths.
                const int length = ErosionDozerTimeline.SoilFrames;
                var variants = _heave.Length / length;
                for (var i = 0; i < targets.Count; i++)
                {
                    var age = frame - timeline.Start(i);

                    if (age < 0 || age >= length)
                        continue;

                    var variant = i % variants;
                    var liftFrames = _opponentLift.Length / variants;
                    var sprite = !own && age < liftFrames
                        ? _opponentLift[variant * liftFrames + age]
                        : _heave[variant * length + age];
                    var order = frame < timeline.Detonation ? i + 1 : 0;
                    layers[i].Show(sprite, targets[i].Cell.WorldPosition, order);
                }

                // Remove both overlays before the cell renderer takes over for the explosion.
                if (frame >= timeline.Detonation)
                    return;

                for (var i = 0; i < mines.Count; i++)
                {
                    var position = mines[i].Cell.WorldPosition;

                    if (frame >= mines[i].Start)
                        layers[targets.Count + i].Show(open, position, 0);

                    if (frame >= timeline.Detonation - ErosionDozerTimeline.MineFrames)
                        layers[targets.Count + mines.Count + i].Show(_mine, position, targets.Count + 1);
                }
            }

            void DrawCounts(int frame)
            {
                for (var i = 0; i < changes.Count; i++)
                {
                    var change = changes[i];
                    layers[i].Show(digits[change.Count * 2 + frame / 4], change.Cell.WorldPosition, 0);
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, int order)
        {
            transform.position = position;
            _renderer.sortingOrder = _baseOrder + order;
            _renderer.sprite = sprite;
        }
    }
}
