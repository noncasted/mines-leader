using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class ZipZapLine : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private float _depth;
        [SerializeField] private float _arcLength;
        [SerializeField] private Sprite[] _charge;
        [SerializeField] private Sprite[] _impact;
        [SerializeField] private Sprite[] _last;
        [SerializeField] private Sprite[] _transfer;
        [SerializeField] private Sprite[] _live;
        [SerializeField] private Sprite[] _overload;
        [SerializeField] private Sprite[] _bolt;
        [SerializeField] private Sprite[] _discharge;

        private IUpdater _updater;

        [Inject]
        public void Construct(IUpdater updater)
        {
            _updater = updater;
        }

        // One clock drives the bolt, the contacts and the links. Pooled instances can swap roles on reuse.
        public UniTask Play(
            IReadOnlyLifetime lifetime,
            IReadOnlyList<IBoardCell> route,
            Func<ZipZapLine> take,
            IZipZapFeedback feedback)
        {
            var timeline = new ZipZapTimeline(route.Count, _charge.Length + 1, _transfer.Length, feedback);
            var contacts = new ZipZapLine[route.Count];
            var arcs = new ZipZapLine[route.Count - 1];
            var bursts = new ZipZapLine[route.Count];

            for (var i = 0; i < contacts.Length; i++)
            {
                contacts[i] = take();
                bursts[i] = take();
            }

            for (var i = 0; i < arcs.Length; i++)
                arcs[i] = take();

            var frameCount = timeline.FinalContact + _bolt.Length;
            var previous = -1;
            Draw(0);
            return _updater.Progression(lifetime, frameCount * _frameTime, progress =>
                Draw(Mathf.Min(Mathf.FloorToInt(progress * frameCount), frameCount - 1)));

            void Draw(int frame)
            {
                if (frame == previous)
                    return;

                previous = frame;
                timeline.Advance(frame);
                var final = frame - timeline.FinalContact;
                Show(final >= 0 ? _bolt[final] : null, route[route.Count / 2].WorldPosition, 2);

                for (var i = 0; i < contacts.Length; i++)
                {
                    var age = frame - timeline.Contact(i);
                    var point = route[i].WorldPosition;
                    var contact = ContactSprite(frame, age, final, i == 0, i == arcs.Length);
                    contacts[i].Show(contact, point, 1);
                    bursts[i].Show(final >= 3 ? _discharge[final - 3] : null, point, 3);

                    if (i < arcs.Length)
                        arcs[i].Connect(ArcSprite(frame, age, final), point, route[i + 1].WorldPosition);
                }
            }
        }

        private Sprite ContactSprite(int frame, int age, int final, bool first, bool last)
        {
            if (age < 0)
                return first && frame > 0 ? _charge[frame - 1] : null;

            if (final >= _last.Length)
                return null;

            return last ? _last[age] : _impact[Mathf.Min(age, _impact.Length - 1)];
        }

        private Sprite ArcSprite(int frame, int age, int final)
        {
            if (age < 0 || final >= 6)
                return null;

            if (age < _transfer.Length)
                return _transfer[age];

            var phases = final < 2 ? _live : _overload;
            return phases[frame / 2 % phases.Length];
        }

        private void Connect(Sprite sprite, Vector2 start, Vector2 end)
        {
            var delta = end - start;
            var angle = Mathf.Atan2(delta.y, delta.x) * Mathf.Rad2Deg;
            Show(sprite, (start + end) / 2, 0);
            transform.rotation = Quaternion.Euler(0, 0, angle);
            transform.localScale = new Vector3(delta.magnitude / _arcLength, 1, 1);
        }

        private void Show(Sprite sprite, Vector2 point, int layer)
        {
            // Order 1 puts effects below counters. Positive depth keeps the flags in front.
            transform.position = new Vector3(point.x, point.y, _depth * (4 - layer));
            transform.localScale = Vector3.one;
            _renderer.sprite = sprite;
        }
    }
}
