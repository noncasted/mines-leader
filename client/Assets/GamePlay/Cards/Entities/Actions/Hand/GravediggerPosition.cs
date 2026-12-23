using System;
using GamePlay.Loop;
using UnityEngine;

namespace GamePlay.Cards
{
    public static class GravediggerPosition
    {
        private const float OwnRowOffset = 1.15f;
        private const float OpponentRowOffset = -0.15f;

        public static Vector2 Resolve(IGameContext context, Guid targetPlayer)
        {
            var selfBoard = context.Self.Board;
            var otherBoard = context.Other.Board;

            if (selfBoard == otherBoard)
            {
                var size = selfBoard.ConstructionDataData.Size;
                return selfBoard.Cells[new Vector2Int(size.x / 2, size.y / 2)].WorldPosition;
            }

            var isOwn = targetPlayer == context.Self.Id;
            var otherSize = otherBoard.ConstructionDataData.Size;
            var leftInner = otherBoard.Cells[new Vector2Int(otherSize.x - 1, 0)].WorldPosition.x;
            var rightInner = selfBoard.Cells[new Vector2Int(0, 0)].WorldPosition.x;
            var x = (leftInner + rightInner) * 0.5f;

            var board = isOwn ? selfBoard : otherBoard;
            var boardSize = board.ConstructionDataData.Size;
            var row = isOwn ? 0 : boardSize.y - 1;
            var edgeY = board.Cells[new Vector2Int(0, row)].WorldPosition.y;
            var y = edgeY + (isOwn ? OwnRowOffset : OpponentRowOffset);

            return new Vector2(x, y);
        }
    }
}
