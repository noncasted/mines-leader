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
    public sealed class BlackoutTests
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
        public void ShadowSwarm_AppliesBlackoutWhenWispsArrive()
        {
            var c1 = new Position(4, 4);
            var c2 = new Position(5, 4);
            var c3 = new Position(4, 5);

            var payload = new CardActionSnapshot.Blackout
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new List<Position> { c1, c2, c3 },
                AffectedCells = new List<Position> { c1, c2, c3 }
            };

            var timeline = new BlackoutTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, BlackoutTimeline.TravelFrames - 1);
            Assert.AreEqual(0, _probe.Applied.Count);

            timeline.Advance(_lifetime, timeline.Cells[0].ApplyFrame);
            Assert.AreEqual(1, _probe.Applied.Count);

            timeline.Finish(_lifetime);
            Assert.AreEqual(3, _probe.Applied.Count);
        }

        [Test]
        public void NullAffectedCells_ProducesEmptyTimeline()
        {
            var payload = new CardActionSnapshot.Blackout
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new List<Position> { new Position(4, 4) },
                AffectedCells = null
            };

            var timeline = new BlackoutTimeline(_board, _probe, payload);
            Assert.AreEqual(0, timeline.End);
            Assert.AreEqual(0, timeline.Cells.Count);
        }

        [Test]
        public void CancelMidSwarm_StopsRemainingBlackoutEffects()
        {
            var c1 = new Position(4, 4);
            var c2 = new Position(5, 4);
            var payload = new CardActionSnapshot.Blackout
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new List<Position> { c1, c2 },
                AffectedCells = new List<Position> { c1, c2 }
            };

            var timeline = new BlackoutTimeline(_board, _probe, payload);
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
                Assert.AreEqual(CellEffectType.Blackout, type);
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
