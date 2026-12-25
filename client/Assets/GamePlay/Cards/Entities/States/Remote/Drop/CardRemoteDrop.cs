using Cysharp.Threading.Tasks;
using GamePlay.Services;
using GamePlay.UI;
using Internal;
using UnityEngine;

namespace GamePlay.Cards
{
    public interface ICardRemoteDrop
    {
        UniTask Enter(Vector2? dropPosition);
    }

    public class CardRemoteDrop : ICardRemoteDrop
    {
        public CardRemoteDrop(
            IReadOnlyLifetime cardLifetime,
            IUpdater updater,
            ICardTransform transform,
            ICardRenderer renderer,
            ICardDropShadow shadow,
            ICardStateLifetime stateLifetime,
            ICardDropTarget target,
            IGameCamera camera,
            ICardVfxFactory vfxFactory)
        {
            _cardLifetime = cardLifetime;
            _updater = updater;
            _transform = transform;
            _renderer = renderer;
            _shadow = shadow;
            _stateLifetime = stateLifetime;
            _target = target;
            _camera = camera;
            _vfxFactory = vfxFactory;
        }

        private readonly IReadOnlyLifetime _cardLifetime;
        private readonly IUpdater _updater;
        private readonly ICardTransform _transform;
        private readonly ICardRenderer _renderer;
        private readonly ICardDropShadow _shadow;
        private readonly ICardStateLifetime _stateLifetime;
        private readonly ICardDropTarget _target;
        private readonly IGameCamera _camera;
        private readonly ICardVfxFactory _vfxFactory;

        public UniTask Enter(Vector2? dropPosition)
        {
            var options = GamePlayAssets.CardRemoteDropOptions;
            var stateLifetime = _stateLifetime.OccupyLifetime();
            var slot = _target.Reserve();
            var landAngle = Random.Range(options.LandAngleRange.x, options.LandAngleRange.y);

            return CardDropMotion.Play(
                _updater,
                stateLifetime,
                _transform,
                _renderer,
                _shadow,
                slot,
                landAngle,
                options,
                dropPosition,
                () => CardDropImpact.Play(_cardLifetime, _camera, _vfxFactory, slot, options));
        }
    }
}
