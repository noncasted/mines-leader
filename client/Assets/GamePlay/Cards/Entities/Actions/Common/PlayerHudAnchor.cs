using System;
using GamePlay.Boards;
using GamePlay.Loop;
using UnityEngine;

namespace GamePlay.Cards
{
    public static class PlayerHudAnchor
    {
        public static Vector2 Center(IGameContext context, Guid targetPlayer)
        {
            return GravediggerPosition.Resolve(context, targetPlayer);
        }

        public static Vector2 King(IGameContext context, Guid targetPlayer)
        {
            var selfBoard = context.Self.Board;
            var otherBoard = context.Other.Board;
            var isOwn = targetPlayer == context.Self.Id;
            var cell = CellSize(selfBoard);

            if (selfBoard == otherBoard)
            {
                var size = selfBoard.ConstructionDataData.Size;
                var corner = isOwn
                    ? new Vector2Int(0, 0)
                    : new Vector2Int(size.x - 1, size.y - 1);
                return selfBoard.Cells[corner].WorldPosition;
            }

            if (isOwn)
            {
                var bottomLeft = otherBoard.Cells[new Vector2Int(0, 0)].WorldPosition;
                return bottomLeft + new Vector2(-cell * 0.4f, -cell * 1.6f);
            }

            var selfSize = selfBoard.ConstructionDataData.Size;
            var topRight = selfBoard.Cells[new Vector2Int(selfSize.x - 1, selfSize.y - 1)].WorldPosition;
            return topRight + new Vector2(cell * 0.4f, cell * 1.4f);
        }

        public static Vector2 Buffs(IGameContext context, Guid targetPlayer)
        {
            var selfBoard = context.Self.Board;
            var otherBoard = context.Other.Board;
            var isOwn = targetPlayer == context.Self.Id;
            var cell = CellSize(selfBoard);

            if (selfBoard == otherBoard)
            {
                var center = Center(context, targetPlayer);
                return center + new Vector2(isOwn ? -cell * 2f : cell * 2f, 0f);
            }

            var king = King(context, targetPlayer);
            return king + (isOwn ? new Vector2(cell * 5.2f, -cell * 0.25f) : new Vector2(-cell * 7.2f, cell * 0.25f));
        }

        public static float CellSize(IBoard board)
        {
            var size = board.ConstructionDataData.Size;

            if (size.x > 1)
            {
                var a = board.Cells[new Vector2Int(0, 0)].WorldPosition;
                var b = board.Cells[new Vector2Int(1, 0)].WorldPosition;
                return Vector2.Distance(a, b);
            }

            return 1f;
        }
    }
}
