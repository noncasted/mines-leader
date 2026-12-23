using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class OpponentFlagReshuffleView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _cloud;
        [SerializeField] private Sprite[] _swirl;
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
            OpponentFlagReshuffleTimeline timeline,
            Func<OpponentFlagReshuffleView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new OpponentFlagReshuffleView[4];
            layers[0] = this;
            layers[1] = take();
            layers[2] = take();
            layers[3] = take();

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

                var center = timeline.CenterWorld;
                var scale = timeline.TwisterScale;
                var cell = timeline.CellSize;
                var u = (float)frame / timeline.End;
                var envelope = Mathf.Sin(u * Mathf.PI);

                // Central swirling dust cloud
                var cloudIdx = Math.Min(_cloud.Length - 1, (int)(u * _cloud.Length * 1.4f) % _cloud.Length);
                var cloudScale = scale * (0.75f + 0.45f * envelope);
                layers[0].Show(_cloud[cloudIdx], center, -frame * 18f, cloudScale, 2, Mathf.Clamp01(envelope * 1.35f));

                // Expanding / spinning smoke shockwave ring
                var swirlIdx = Math.Min(_swirl.Length - 1, (frame / 2) % _swirl.Length);
                layers[1].Show(_swirl[swirlIdx], center, frame * 12f, scale * 0.72f, 1, Mathf.Clamp01(envelope * 1.15f));

                // Two orbiting dust puffs
                var orbitRadius = cell * (1.25f - 0.55f * envelope) * scale;
                var dustIdx = (frame / 2) % _dust.Length;

                for (var k = 0; k < 2; k++)
                {
                    var ang = frame * 0.42f + k * Mathf.PI;
                    var offset = new Vector2(Mathf.Cos(ang), Mathf.Sin(ang)) * orbitRadius;
                    layers[2 + k].Show(_dust[dustIdx], center + offset, ang * Mathf.Rad2Deg, 0.65f * scale, 0, Mathf.Clamp01(envelope * 1.2f));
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
