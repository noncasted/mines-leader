using System;
using GamePlay.Cards;
using Internal;
using NUnit.Framework;
using Shared;
using UnityEngine;

namespace GamePlay.Tests
{
    public sealed class GravediggerTests
    {
        [Test]
        public void Resolve_LocalAndRemote_SeparateVerticallyInsideCenterPit()
        {
            var selfId = Guid.NewGuid();
            var otherId = Guid.NewGuid();
            var selfBoard = FakeBoard.Match(new Vector2(10.5f, 0f));
            var otherBoard = FakeBoard.Match(new Vector2(-10.5f, 0f));
            var context = new FakeGameContext(new FakePlayer(selfId, selfBoard), new FakePlayer(otherId, otherBoard));

            var local = GravediggerPosition.Resolve(context, selfId);
            var remote = GravediggerPosition.Resolve(context, otherId);

            Assert.AreEqual(0f, local.x, 0.001f);
            Assert.AreEqual(0f, remote.x, 0.001f);
            Assert.AreEqual(-6.35f, local.y, 0.001f);
            Assert.AreEqual(7.35f, remote.y, 0.001f);
            Assert.Greater(remote.y, local.y);
        }

        [Test]
        public void Resolve_SingleBoardPreview_CentersOnBoard()
        {
            var playerId = Guid.NewGuid();
            var board = FakeBoard.Match(new Vector2(2f, -1f));
            var player = new FakePlayer(playerId, board);
            var context = new FakeGameContext(player, player);

            var position = GravediggerPosition.Resolve(context, playerId);
            var expected = board.Cells[new Vector2Int(8, 8)].WorldPosition;

            Assert.AreEqual(expected.x, position.x, 0.001f);
            Assert.AreEqual(expected.y, position.y, 0.001f);
        }

        [Test]
        public void CardActionDraws_MarksGravediggerAndMirrorMatchCopy_OnlyOnce()
        {
            var playerId = Guid.NewGuid();
            var draws = new CardActionDraws();

            var graveDraw = new PlayerSnapshotRecord.CardAdd { PlayerId = playerId, CardId = Guid.NewGuid(), Type = CardType.Trebuchet };
            var mirrorGraveDraw = new PlayerSnapshotRecord.CardAdd { PlayerId = playerId, CardId = Guid.NewGuid(), Type = CardType.Bloodhound };
            var scavengerDraw = new PlayerSnapshotRecord.CardAdd { PlayerId = playerId, CardId = Guid.NewGuid(), Type = CardType.Shield };
            var ordinaryDraw = new PlayerSnapshotRecord.CardAdd { PlayerId = playerId, CardId = Guid.NewGuid(), Type = CardType.Sonar };
            var stashAdd = new PlayerSnapshotRecord.CardAdd { PlayerId = playerId, CardId = Guid.NewGuid(), Type = CardType.Gravedigger, IsStash = true };

            draws.Observe(Move(
                new PlayerSnapshotRecord.CardUse { PlayerId = playerId, Data = new CardActionSnapshot.Gravedigger { TargetPlayer = playerId } },
                graveDraw,
                stashAdd));

            draws.Observe(Move(
                mirrorGraveDraw,
                new PlayerSnapshotRecord.CardUse
                {
                    PlayerId = playerId,
                    Data = new CardActionSnapshot.MirrorMatch
                    {
                        TargetPlayer = playerId,
                        CopiedCard = CardType.Gravedigger,
                        CopiedAction = new CardActionSnapshot.Gravedigger { TargetPlayer = playerId }
                    }
                }));

            draws.Observe(Move(
                new PlayerSnapshotRecord.CardUse { PlayerId = playerId, Data = new CardActionSnapshot.Scavenger { TargetPlayer = playerId } },
                scavengerDraw));

            draws.Observe(Move(ordinaryDraw));

            Assert.IsTrue(draws.Take(graveDraw, out var fromGrave));
            Assert.IsTrue(fromGrave);
            Assert.IsFalse(draws.Take(graveDraw, out fromGrave));
            Assert.IsFalse(fromGrave);

            Assert.IsTrue(draws.Take(mirrorGraveDraw, out fromGrave));
            Assert.IsTrue(fromGrave);

            Assert.IsTrue(draws.Take(scavengerDraw, out fromGrave));
            Assert.IsFalse(fromGrave);

            Assert.IsFalse(draws.Take(ordinaryDraw, out fromGrave));
            Assert.IsFalse(fromGrave);

            Assert.IsFalse(draws.Take(stashAdd, out fromGrave));
            Assert.IsFalse(fromGrave);
        }

        [Test]
        public void Snapshot_CancelledBeforeStart_ThrowsWithoutSpawning()
        {
            var selfId = Guid.NewGuid();
            var otherId = Guid.NewGuid();
            var context = new FakeGameContext(
                new FakePlayer(selfId, FakeBoard.Match(new Vector2(10.5f, 0f))),
                new FakePlayer(otherId, FakeBoard.Match(new Vector2(-10.5f, 0f))));
            var factory = new CountingVfxFactory();
            var snapshot = new CardGravediggerAction.Snapshot(context, factory);
            var lifetime = new Lifetime();
            lifetime.Terminate();

            Assert.Throws<OperationCanceledException>(() =>
                snapshot.Sync(lifetime, new CardActionSnapshot.Gravedigger { TargetPlayer = selfId }).GetAwaiter().GetResult());
            Assert.AreEqual(0, factory.Created);
        }

        private static SharedMoveSnapshot Move(params IMoveSnapshotRecord[] records)
        {
            return new SharedMoveSnapshot { Records = records };
        }

        private sealed class CountingVfxFactory : ICardVfxFactory
        {
            public int Created { get; private set; }

            public T Create<T>(IReadOnlyLifetime lifetime, T prefab, Vector2 position, float angle = 0) where T : MonoBehaviour
            {
                Created++;
                throw new InvalidOperationException("Should not be called on a cancelled lifetime");
            }
        }
    }
}
