using UnityEngine;

namespace GamePlay.Boards
{
    public readonly struct BoardCellExplosion
    {
        public BoardCellExplosion(Vector2Int position, Vector2 worldPosition, CellExplosionType type)
        {
            Position = position;
            WorldPosition = worldPosition;
            Type = type;
        }

        public Vector2Int Position { get; }
        public Vector2 WorldPosition { get; }
        public CellExplosionType Type { get; }
    }
}
