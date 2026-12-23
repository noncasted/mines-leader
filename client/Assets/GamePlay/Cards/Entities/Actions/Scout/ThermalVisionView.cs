using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ThermalVisionView : MonoBehaviour
    {
        private const float BeamSpriteWorldWidth = 64f / 12f;

        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _beam;
        [SerializeField] private Sprite[] _frame;
        [SerializeField] private Sprite[] _glow;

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
            ThermalVisionTimeline timeline,
            Func<ThermalVisionView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new ThermalVisionView[1 + timeline.Mines.Count * 2];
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

                var sweepEnd = ThermalVisionTimeline.SweepStartFrame + ThermalVisionTimeline.SweepFrames;

                if (frame >= ThermalVisionTimeline.SweepStartFrame && frame <= sweepEnd + 3)
                {
                    var u = Mathf.Clamp01((float)(frame - ThermalVisionTimeline.SweepStartFrame) / ThermalVisionTimeline.SweepFrames);
                    var y = Mathf.Lerp(timeline.TopY, timeline.BottomY, u);
                    var alpha = frame > sweepEnd ? Mathf.Clamp01(1f - (frame - sweepEnd) / 3f) : 0.95f;
                    var scaleX = timeline.BeamWidthWorld / BeamSpriteWorldWidth;
                    layers[0].Show(_beam, new Vector2(timeline.CenterX, y), new Vector3(scaleX, 1f, 1f), 2, alpha);
                }

                var slot = 1;
                var mines = timeline.Mines;

                for (var i = 0; i < mines.Count; i++)
                {
                    var mine = mines[i];
                    var age = frame - mine.TriggerFrame;
                    var pos = mine.Cell.WorldPosition;

                    if (age >= 0 && age < 14)
                    {
                        var frameSprite = _frame[(age / 2) % _frame.Length];
                        var alpha = age < 10 ? 1f : Mathf.Clamp01(1f - (age - 10) / 4f);
                        layers[slot].Show(frameSprite, pos, Vector3.one, 1, alpha);
                    }

                    slot++;

                    if (age >= 0 && age < _glow.Length)
                        layers[slot].Show(_glow[age], pos, Vector3.one, 3, 1f);

                    slot++;
                }
            }
        }

        private void Show(Sprite sprite, Vector2 position, Vector3 scale, int order, float alpha)
        {
            transform.position = position;
            transform.rotation = Quaternion.identity;
            transform.localScale = scale;
            _renderer.sortingOrder = _baseOrder + order;
            _renderer.color = new Color(1f, 1f, 1f, alpha);
            _renderer.sprite = sprite;
        }
    }
}
