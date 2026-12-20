using GamePlay.Cards;
using NUnit.Framework;
using Shared;

namespace GamePlay.Tests
{
    public class CardActionDrawsTests
    {
        [Test]
        public void OrdinaryDealAndStashDoNotShowActionCues()
        {
            var draws = new CardActionDraws();
            var opening = new PlayerSnapshotRecord.CardAdd();
            var stash = new PlayerSnapshotRecord.CardAdd { IsStash = true };
            draws.Observe(Move(opening));
            draws.Observe(Move(new PlayerSnapshotRecord.CardUse(), stash));

            Assert.IsFalse(draws.Take(opening));
            Assert.IsFalse(draws.Take(stash));
        }

        [Test]
        public void TwoQueuedPlaysAndCopiedDrawMarkEachActualCardOnce()
        {
            var draws = new CardActionDraws();
            var copied = new PlayerSnapshotRecord.CardAdd();
            var first = new PlayerSnapshotRecord.CardAdd();
            var second = new PlayerSnapshotRecord.CardAdd();
            draws.Observe(Move(copied, new PlayerSnapshotRecord.CardUse()));
            draws.Observe(Move(new PlayerSnapshotRecord.CardUse(), first, second));

            Assert.IsTrue(draws.Take(copied));
            Assert.IsFalse(draws.Take(copied));
            Assert.IsTrue(draws.Take(first));
            Assert.IsTrue(draws.Take(second));
            Assert.IsFalse(draws.Take(second));
        }

        private static SharedMoveSnapshot Move(params IMoveSnapshotRecord[] records)
        {
            return new SharedMoveSnapshot { Records = records };
        }
    }
}
