using UnityEngine;

namespace GamePlay.Boards
{
    public readonly struct BoardCellExplosion
    {
        public required Vector2Int Position { get; init; }
        public required Vector2 WorldPosition { get; init; }
        public required CellExplosionType Type { get; init; }
    }
}
