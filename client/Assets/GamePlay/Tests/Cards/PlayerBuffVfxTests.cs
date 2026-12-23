using System;
using GamePlay.Cards;
using NUnit.Framework;
using UnityEngine;

namespace GamePlay.Tests
{
    public sealed class PlayerBuffVfxTests
    {
        [Test]
        public void HudAnchors_MatchLayout_OwnKingIsBottomLeftAndOpponentKingIsTopRight()
        {
            var otherBoard = FakeBoard.Match(new Vector2(-10f, 0f));
            var selfBoard = FakeBoard.Match(new Vector2(10f, 0f));
            var selfId = Guid.NewGuid();
            var otherId = Guid.NewGuid();
            var context = new FakeGameContext(new FakePlayer(selfId, selfBoard), new FakePlayer(otherId, otherBoard));

            var selfCenter = PlayerHudAnchor.Center(context, selfId);
            var otherCenter = PlayerHudAnchor.Center(context, otherId);
            var selfKing = PlayerHudAnchor.King(context, selfId);
            var otherKing = PlayerHudAnchor.King(context, otherId);
            var selfBuffs = PlayerHudAnchor.Buffs(context, selfId);
            var otherBuffs = PlayerHudAnchor.Buffs(context, otherId);

            Assert.Less(selfCenter.y, otherCenter.y);
            Assert.Less(selfKing.x, otherKing.x);
            Assert.Less(selfKing.y, otherKing.y);
            Assert.Greater(selfBuffs.x, selfKing.x);
            Assert.Less(otherBuffs.x, otherKing.x);
            Assert.Greater(PlayerHudAnchor.CellSize(selfBoard), 0f);
        }

        [Test]
        public void HudAnchors_MenuPreviewSharedBoard_ReturnsValidDistinctAnchors()
        {
            var sharedBoard = FakeBoard.Match(Vector2.zero);
            var selfId = Guid.NewGuid();
            var otherId = Guid.NewGuid();
            var context = new FakeGameContext(new FakePlayer(selfId, sharedBoard), new FakePlayer(otherId, sharedBoard));

            var selfKing = PlayerHudAnchor.King(context, selfId);
            var otherKing = PlayerHudAnchor.King(context, otherId);
            var center = PlayerHudAnchor.Center(context, selfId);
            var buffs = PlayerHudAnchor.Buffs(context, selfId);

            Assert.Less(selfKing.x, otherKing.x);
            Assert.Less(selfKing.y, otherKing.y);
            Assert.AreNotEqual(center, buffs);
        }
    }
}
