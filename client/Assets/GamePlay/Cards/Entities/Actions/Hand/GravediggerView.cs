using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class GravediggerView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime;
        [SerializeField] private Sprite[] _dig;
        [SerializeField] private Sprite[] _settle;

        private IUpdater _updater;

        [Inject]
        public void Construct(IUpdater updater)
        {
            _updater = updater;
        }

        public UniTask PlayDig(IReadOnlyLifetime lifetime)
        {
            return PlayFrames(lifetime, _dig);
        }

        public async UniTask PlaySettle(IReadOnlyLifetime lifetime)
        {
            try
            {
                await PlayFrames(lifetime, _settle);
            }
            finally
            {
                Clear();
            }
        }

        public void Clear()
        {
            _renderer.sprite = null;
        }

        private UniTask PlayFrames(IReadOnlyLifetime lifetime, Sprite[] frames)
        {
            lifetime.Token.ThrowIfCancellationRequested();

            var previous = 0;
            _renderer.sprite = frames[0];

            return _updater.Progression(lifetime, frames.Length * _frameTime, progress => {
                var frame = Math.Min((int)(progress * frames.Length), frames.Length - 1);

                if (frame == previous)
                    return;

                previous = frame;
                _renderer.sprite = frames[frame];
            });
        }
    }
}
