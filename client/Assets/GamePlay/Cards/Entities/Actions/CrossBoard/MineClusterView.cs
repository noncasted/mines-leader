using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class MineClusterView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _shell;
        [SerializeField] private Sprite[] _subBomb;
        [SerializeField] private Sprite[] _hit;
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
            MineClusterTimeline timeline,
            Func<MineClusterView> take)
        {
            if (timeline.End <= 0)
                return;

            var layers = new MineClusterView[2 + timeline.Targets.Count];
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

                var center = timeline.CenterWorld;
                var cell = timeline.CellSize;

                // Layer 0: Falling primary mortar shell before impact
                if (frame < MineClusterTimeline.ShellImpactFrame)
                {
                    var t = (float)frame / MineClusterTimeline.ShellImpactFrame;
                    var pos = center + new Vector2(0f, (1f - t * t) * cell * 2.8f);
                    layers[0].Show(_shell[(frame / 2) % _shell.Length], pos, 0f, 1f, 3, 1f);
                }

                // Layer 1: Central landing dust on shell split
                var dustAge = frame - MineClusterTimeline.ShellImpactFrame;

                if (dustAge >= 0 && dustAge < _dust.Length)
                    layers[1].Show(_dust[dustAge], center, 0f, 0.8f, 0, 0.85f);

                // Per-cell sub-bomb arc + impact burst
                var targets = timeline.Targets;

                for (var i = 0; i < targets.Count; i++)
                {
                    var target = targets[i];
                    var slot = 2 + i;
                    var dest = target.Cell.WorldPosition;

                    if (target.Ring > 0 && frame >= MineClusterTimeline.ShellImpactFrame && frame < target.TriggerFrame)
                    {
                        var flight = Math.Max(1, target.TriggerFrame - MineClusterTimeline.ShellImpactFrame);
                        var u = (float)(frame - MineClusterTimeline.ShellImpactFrame) / flight;
                        var arcHeight = Mathf.Sin(u * Mathf.PI) * cell * (0.65f + target.Ring * 0.2f);
                        var pos = Vector2.Lerp(center, dest, u) + new Vector2(0f, arcHeight);
                        layers[slot].Show(_subBomb[(frame / 2) % _subBomb.Length], pos, 0f, 0.95f, 2, 1f);
                    }
                    else
                    {
                        var age = frame - target.TriggerFrame;

                        if (age >= 0 && age < _hit.Length)
                            layers[slot].Show(_hit[age], dest, 0f, 0.6f, 2, 1f);
                    }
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
