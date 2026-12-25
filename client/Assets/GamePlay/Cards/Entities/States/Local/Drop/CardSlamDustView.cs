using System;
using Cysharp.Threading.Tasks;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    [DisallowMultipleComponent]
    public sealed class CardSlamDustView : MonoBehaviour
    {
        [SerializeField] private SpriteRenderer _renderer;
        [SerializeField] private float _frameTime = 0.028f;
        [SerializeField] private Sprite[] _frames;

        private IUpdater _updater;

        [Inject]
        public void Construct(IUpdater updater)
        {
            _updater = updater;
        }

        public async UniTask Play(
            IReadOnlyLifetime lifetime,
            Vector2 position,
            string sortingLayer,
            int sortingOrder)
        {
            if (_frames.Length == 0)
                return;

            transform.position = position;
            transform.rotation = Quaternion.identity;
            transform.localScale = Vector3.one;
            _renderer.sortingLayerName = sortingLayer;
            _renderer.sortingOrder = sortingOrder;
            _renderer.color = Color.white;

            try
            {
                var previous = -1;
                _renderer.sprite = _frames[0];

                await _updater.Progression(lifetime, _frames.Length * _frameTime, progress => {
                    var frame = Math.Min((int)(progress * _frames.Length), _frames.Length - 1);

                    if (frame == previous)
                        return;

                    previous = frame;
                    _renderer.sprite = _frames[frame];
                });
            }
            finally
            {
                _renderer.sprite = null;
            }
        }
    }
}
