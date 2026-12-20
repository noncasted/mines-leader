using Cysharp.Threading.Tasks;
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
            IUpdater updater,
            ICardTransform transform,
            ICardRenderer renderer,
            ICardStateLifetime stateLifetime,
            ICardDropTarget target)
        {
            _updater = updater;
            _transform = transform;
            _renderer = renderer;
            _stateLifetime = stateLifetime;
            _target = target;
        }

        private readonly IUpdater _updater;
        private readonly ICardTransform _transform;
        private readonly ICardRenderer _renderer;
        private readonly ICardStateLifetime _stateLifetime;
        private readonly ICardDropTarget _target;

        public UniTask Enter(Vector2? dropPosition)
        {
            var options = GamePlayAssets.CardRemoteDropOptions;

            var stateLifetime = _stateLifetime.OccupyLifetime();

            var slot = _target.Reserve();
            var twistAngle = Random.Range(options.TwistAngleRange.x, options.TwistAngleRange.y);

            return CardDropMotion.Play(
                _updater,
                stateLifetime,
                _transform,
                _renderer,
                slot,
                twistAngle,
                options,
                dropPosition);
        }
    }
}
