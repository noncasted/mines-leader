using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class OpponentFlagEraseView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _flame;
        [SerializeField] private Sprite[] _smoke;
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
            OpponentFlagEraseTimeline timeline,
            Func<OpponentFlagEraseView> take)
        {
            if (timeline.End <= 0)
                return;

            var totalLayers = timeline.HasFallbackBurst ? 2 : Math.Max(1, timeline.Targets.Count * 3);
            var layers = new OpponentFlagEraseView[totalLayers];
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

                if (timeline.HasFallbackBurst)
                {
                    if (frame < _spark.Length)
                        layers[0].Show(_spark[frame], timeline.FallbackCenterWorld, 0.7f, 1, 0.85f);

                    if (frame >= 2 && frame - 2 < _smoke.Length)
                        layers[1].Show(_smoke[frame - 2], timeline.FallbackCenterWorld, 0.55f, 0, 0.75f);

                    return;
                }

                var cell = timeline.CellSize;
                var slot = 0;

                for (var i = 0; i < timeline.Targets.Count; i++)
                {
                    var target = timeline.Targets[i];
                    var age = frame - target.StartFrame;
                    var pos = target.Cell.WorldPosition;

                    if (age >= 0 && age < _spark.Length)
                        layers[slot].Show(_spark[age], pos, 0.55f, 2, 1f);

                    slot++;

                    if (age >= 0 && age < _flame.Length)
                        layers[slot].Show(_flame[age], pos + new Vector2(0f, cell * 0.3f), 0.55f, 3, 1f);

                    slot++;

                    var smokeAge = age - 4;

                    if (smokeAge >= 0 && smokeAge < _smoke.Length)
                    {
                        var driftY = cell * (0.25f + smokeAge * 0.08f);
                        layers[slot].Show(_smoke[smokeAge], pos + new Vector2(0f, driftY), 0.5f, 1, 0.85f);
                    }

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
