using System;
using System.Collections.Generic;
using System.Linq;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Cards;
using Internal;
using NUnit.Framework;
using Shared;
using UnityEngine;

namespace GamePlay.Tests
{
    public sealed class SmokeTests
    {
        private Lifetime _lifetime;
        private FakeBoard _board;
        private Probe _probe;
        private Guid _player;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _player = Guid.NewGuid();
            _board = FakeBoard.Match(Vector2.zero);
            _probe = new Probe(_player);
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [Test]
        public void GroundVent_AppliesSmokeOutwardFromCenter()
        {
            var center = new Position(4, 4);
            var ring1 = new Position(5, 4);
            var ring2 = new Position(6, 4);
            var left2 = new Position(2, 4);

            var payload = new CardActionSnapshot.Smoke
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new[] { left2, ring2, ring1, center },
                AffectedCells = new[] { left2, ring2, ring1, center }
            };

            var timeline = new SmokeTimeline(_board, _probe, payload);
            Assert.AreEqual(center, timeline.Cells[0].Position);
            Assert.AreEqual(ring1, timeline.Cells[1].Position);

            timeline.Advance(_lifetime, timeline.Cells[0].ApplyFrame);
            CollectionAssert.AreEqual(new[] { center }, _probe.Applied);

            timeline.Finish(_lifetime);
            Assert.AreEqual(4, _probe.Applied.Count);
        }

        [Test]
        public void CancelMidVent_StopsOuterSmokeEffects()
        {
            var center = new Position(4, 4);
            var outer = new Position(6, 4);
            var leftOuter = new Position(2, 4);

            var payload = new CardActionSnapshot.Smoke
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new[] { center, outer, leftOuter },
                AffectedCells = new[] { center, outer, leftOuter }
            };

            var timeline = new SmokeTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, timeline.Cells[0].ApplyFrame);
            _lifetime.Terminate();

            Assert.Throws<OperationCanceledException>(() => timeline.Finish(_lifetime));
            Assert.AreEqual(1, _probe.Applied.Count);
        }

        private sealed class Probe : IBoardCellsAnimator
        {
            public Probe(Guid player) => _player = player;

            private readonly Guid _player;
            private readonly List<Position> _applied = new();

            public IReadOnlyList<Position> Applied => _applied;

            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                Assert.AreEqual(CellEffectType.Smoke, type);
                _applied.Add(position);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells) => throw new NotSupportedException();
            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
