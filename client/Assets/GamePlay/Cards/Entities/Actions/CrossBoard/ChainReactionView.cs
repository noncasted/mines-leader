using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    // One instance displays the impact. Other instances of the same pooled prefab draw the
    // individual trail samples and shutters, all on the same clock.
    [DisallowMultipleComponent]
    public sealed class ChainReactionView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private int _transferFrames;
        [SerializeField] private float _arcHeight;
        [SerializeField] private float _trailSpacing;
        [SerializeField] private Sprite[] _aim;
        [SerializeField] private Sprite[] _impact;
        [SerializeField] private Sprite[] _shutter;
        [SerializeField] private Sprite[] _trail;

        private const int ShutterDelay = 2;
        private const int ClosedFrame = 3;

        private IUpdater _updater;
        private int _baseOrder;

        [Inject]
        public void Construct(IUpdater updater)
        {
            _updater = updater;
            _baseOrder = _renderer.sortingOrder;
        }

        public UniTask Play(
            IReadOnlyLifetime lifetime,
            IReadOnlyList<IBoardCell> seeds,
            IReadOnlyList<(IBoardCell Cell, int Seed)> shutters,
            Func<ChainReactionView> take,
            Action<int> close)
        {
            var trail = new ChainReactionView[seeds.Count > 1 ? _trail.Length : 0];
            var covers = new ChainReactionView[shutters.Count];

            for (var i = 0; i < trail.Length; i++)
                trail[i] = take();

            for (var i = 0; i < covers.Length; i++)
                covers[i] = take();

            var lastSeed = seeds.Count - 1;
            var frameCount = _aim.Length + lastSeed * _transferFrames + ShutterDelay + _shutter.Length;
            var previous = -1;
            Draw(0);
            return _updater.Progression(lifetime, frameCount * _frameTime, progress =>
                Draw(Mathf.Min(Mathf.FloorToInt(progress * frameCount), frameCount - 1)));

            void Draw(int frame)
            {
                if (frame == previous)
                    return;

                var elapsed = frame - _aim.Length;
                var seed = Mathf.Clamp(elapsed / _transferFrames, 0, lastSeed);
                var phase = elapsed - seed * _transferFrames;
                var origin = seeds[seed].WorldPosition;
                var art = elapsed < 0 ? _aim[frame] : phase < _impact.Length ? _impact[phase] : null;
                Show(art, origin, _trail.Length + 1);

                for (var i = 0; i < trail.Length; i++)
                {
                    var t = (float)phase / _transferFrames - i * _trailSpacing;

                    if (seed == lastSeed || t < 0)
                    {
                        trail[i].Hide();
                        continue;
                    }

                    var point = Vector2.Lerp(origin, seeds[seed + 1].WorldPosition, t);
                    point.y += 4f * _arcHeight * t * (1f - t);
                    var ppu = _trail[i].pixelsPerUnit;
                    point = origin + (Vector2)Vector2Int.RoundToInt((point - origin) * ppu) / ppu;
                    trail[i].Show(_trail[i], point, _trail.Length - i);
                }

                for (var i = 0; i < covers.Length; i++)
                {
                    var start = _aim.Length + shutters[i].Seed * _transferFrames + ShutterDelay;
                    var age = frame - start;

                    // Cross the threshold even if a slow frame skipped the exact landing frame.
                    if (previous < start + ClosedFrame && age >= ClosedFrame)
                        close(i);

                    if (age >= 0 && age < _shutter.Length)
                        covers[i].Show(_shutter[age], shutters[i].Cell.WorldPosition, 0);
                    else
                        covers[i].Hide();
                }

                previous = frame;
            }
        }

        private void Show(Sprite sprite, Vector2 position, int order)
        {
            transform.position = position;
            _renderer.sortingOrder = _baseOrder + order;
            _renderer.sprite = sprite;
        }

        private void Hide()
        {
            _renderer.sprite = null;
        }
    }
}
