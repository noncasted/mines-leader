using GamePlay.Boards;
using UnityEngine;

namespace GamePlay.Background
{
    public interface IGameBackground
    {
        void SetActiveTurn(GameBackgroundSide side);
        void TriggerDamage(GameBackgroundSide side);
        void TriggerExplosion(GameBackgroundSide side, Vector2 screenUv, CellExplosionType type);
    }
}
