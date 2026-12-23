using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class FortuneCookieView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite _pillar;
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
            FortuneCookieTimeline timeline,
            Func<FortuneCookieView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new FortuneCookieView[timeline.Mines.Count * 2];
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

                for (var i = 0; i < timeline.Mines.Count; i++)
                {
                    var item = timeline.Mines[i];
                    var age = frame - item.StartFrame;
                    var pos = item.Cell.WorldPosition;

                    if (age >= 0 && age < FortuneCookieTimeline.PillarDuration)
                    {
                        var u = (float)age / FortuneCookieTimeline.PillarDuration;
                        var widthPulse = Mathf.Sin(u * Mathf.PI);
                        var pillarCenter = pos + new Vector2(0f, cellSize * 2.5f);
                        layers[slot].Show(_pillar, pillarCenter, new Vector3(0.35f + widthPulse * 0.75f, 1f, 1f), 2, Mathf.Clamp01(widthPulse * 1.4f));
                    }

                    slot++;

                    var glowAge = frame - item.ApplyFrame;

                    if (glowAge >= 0 && glowAge < _glow.Length)
                        layers[slot].Show(_glow[glowAge], pos, new Vector3(0.65f, 0.65f, 1f), 3, 1f);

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
