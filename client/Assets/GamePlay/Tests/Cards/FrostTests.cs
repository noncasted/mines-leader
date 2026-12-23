using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Cards;
using Internal;
using NUnit.Framework;
using Shared;
using UnityEngine;

namespace GamePlay.Tests
{
    public sealed class FrostTests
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
        public void IceSpikes_FreezesCenterFirst_ThenExpandsOutwardByRing()
        {
            var center = new Position(4, 4);
            var near = new Position(5, 4);
            var farRight = new Position(6, 4);
            var farLeft = new Position(2, 4);

            var payload = new CardActionSnapshot.Frost
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new[] { farRight, farLeft, near, center },
                AffectedCells = new[] { farRight, farLeft, near, center },
                FrozenCells = new List<Position> { farRight, farLeft, near, center }
            };

            var timeline = new FrostTimeline(_board, _probe, payload);
            Assert.AreEqual(center, timeline.Cells[0].Position);
            Assert.AreEqual(near, timeline.Cells[1].Position);

            timeline.Advance(_lifetime, timeline.Cells[0].ApplyFrame);
            CollectionAssert.AreEqual(new[] { center }, _probe.Applied);

            timeline.Finish(_lifetime);
            Assert.AreEqual(4, _probe.Applied.Count);
        }

        [Test]
        public void CancelMidFreeze_StopsRemainingFrostEffects()
        {
            var center = new Position(4, 4);
            var left = new Position(2, 4);
            var right = new Position(6, 4);

            var payload = new CardActionSnapshot.Frost
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new[] { center, left, right },
                AffectedCells = new[] { center, left, right },
                FrozenCells = new List<Position> { center, left, right }
            };

            var timeline = new FrostTimeline(_board, _probe, payload);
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
                Assert.AreEqual(CellEffectType.Frost, type);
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
