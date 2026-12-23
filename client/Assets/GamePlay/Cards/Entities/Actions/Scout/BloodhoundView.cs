using System;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class BloodhoundView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _detonation;
        [SerializeField] private Sprite[] _claw;
        [SerializeField] private Sprite[] _opponentScratch;
        [SerializeField] private Sprite[] _ownScratch;
        [SerializeField] private Sprite[] _opponentPressed;
        [SerializeField] private Sprite[] _ownPressed;
        [SerializeField] private Sprite[] _opponentReveal;
        [SerializeField] private Sprite[] _ownReveal;
        [SerializeField] private Sprite[] _opponentCounts;
        [SerializeField] private Sprite[] _ownCounts;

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
            BloodhoundTimeline timeline,
            bool own,
            Func<BloodhoundView> take,
            Action explode,
            IBoardCellsAnimator animator)
        {
            var scratch = own ? _ownScratch : _opponentScratch;
            var held = own ? _ownPressed[0] : _opponentPressed[0];
            var reveal = own ? _ownReveal : _opponentReveal;
            var counts = own ? _ownCounts : _opponentCounts;
            var targets = timeline.Targets;
            var opened = timeline.Opened;
            var mines = timeline.Mines;
            var changes = timeline.Changes;

            // The search and reveal never overlap, so the reveal reuses the same layers.
            var layers = new BloodhoundView[Math.Max(2 * targets.Count, opened.Count + changes.Count)];
            layers[0] = this;

            for (var i = 1; i < layers.Length; i++)
                layers[i] = take();

            var blasts = new BloodhoundView[mines.Count];

            for (var i = 0; i < blasts.Length; i++)
                blasts[i] = take();

            var previous = -1;
            await Run(0, BloodhoundTimeline.CascadeStart);
            lifetime.Token.ThrowIfCancellationRequested();

            // Keep the embers moving while the board outlines and opens the additional cells.
            var tail = Run(BloodhoundTimeline.CascadeStart, BloodhoundTimeline.FrameCount);
            var cascade = timeline.RevealCascade(lifetime, animator);
            await UniTask.WhenAll(tail, cascade);

            UniTask Run(int start, int end)
            {
                Draw(start);
                var length = end - start;
                return _updater.Progression(lifetime, length * _frameTime, progress =>
                    Draw(start + Mathf.Min(Mathf.FloorToInt(progress * length), length - 1)));
            }

            void Draw(int frame)
            {
                if (previous == frame)
                    return;

                previous = frame;
                timeline.Advance(lifetime, frame, explode);

                foreach (var layer in layers)
                    layer._renderer.sprite = null;

                var elapsed = frame - BloodhoundTimeline.Detonation;

                if (elapsed < 0)
                {
                    for (var i = 0; i < targets.Count; i++)
                    {
                        var age = frame - targets[i].Strike;
                        if (age < 0)
                            continue;

                        var point = targets[i].Cell.WorldPosition;
                        layers[i].Show(scratch[Math.Min(age, scratch.Length - 1)], point, i);

                        if (age < _claw.Length)
                            layers[targets.Count + i].Show(_claw[age], point, targets.Count + i);
                    }
                }
                else
                {
                    for (var i = 0; i < opened.Count; i++)
                    {
                        var tile = opened[i];
                        var age = frame - tile.Frame;

                        if (age < 0)
                            layers[i].Show(held, tile.Cell.WorldPosition, 0);
                        else if (age < reveal.Length)
                            layers[i].Show(reveal[age], tile.Cell.WorldPosition, 0);
                    }

                    var lift = frame - BloodhoundTimeline.CountStart;

                    if (lift >= 0 && lift < 4)
                    {
                        for (var i = 0; i < changes.Count; i++)
                        {
                            var change = changes[i];
                            layers[opened.Count + i].Show(counts[change.Count * 2 + lift / 2], change.Cell.WorldPosition, 0);
                        }
                    }
                }

                // Five fuse frames precede the single blast on each confirmed mine.
                var phase = elapsed + 5;
                var sprite = phase >= 0 && phase < _detonation.Length ? _detonation[phase] : null;
                for (var i = 0; i < blasts.Length; i++)
                    blasts[i].Show(sprite, mines[i].WorldPosition, 2 * targets.Count + i);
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
