using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class PurgeView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _ring;
        [SerializeField] private Sprite[] _star;
        [SerializeField] private Sprite[] _flash;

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
            PurgeTimeline timeline,
            Func<PurgeView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new PurgeView[2 + timeline.Cells.Count];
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
                Clear();

                var center = timeline.CenterWorld;
                var scale = timeline.PulseScale;

                if (frame < _ring.Length * 2)
                    layers[0].Show(_ring[Math.Min(_ring.Length - 1, frame / 2)], center, scale * 0.85f, 1, 0.95f);

                if (frame < _flash.Length)
                    layers[1].Show(_flash[frame], center, scale * 0.75f, 2, 0.9f);

                for (var i = 0; i < timeline.Cells.Count; i++)
                {
                    var item = timeline.Cells[i];
                    var age = frame - item.TriggerFrame;

                    if (age >= 0 && age < _star.Length)
                        layers[2 + i].Show(_star[age], item.Cell.WorldPosition, 0.55f, 3, 1f);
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
