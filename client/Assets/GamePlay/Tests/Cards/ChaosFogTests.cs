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
    public sealed class ChaosFogTests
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
        public void ChaoticBreaches_AppliesSmokeAcrossStaggeredFrames()
        {
            var c1 = new Position(3, 3);
            var c2 = new Position(4, 3);
            var c3 = new Position(5, 4);

            var payload = new CardActionSnapshot.ChaosFog
            {
                TargetPlayer = _player,
                ActualSize = 3,
                EffectId = Guid.NewGuid(),
                TargetCells = new[] { c1, c2, c3 },
                AffectedCells = new[] { c1, c2, c3 }
            };

            var timeline = new ChaosFogTimeline(_board, _probe, payload);
            Assert.Greater(timeline.End, 0);

            timeline.Advance(_lifetime, timeline.Cells[0].ApplyFrame);
            Assert.GreaterOrEqual(_probe.Applied.Count, 1);

            timeline.Finish(_lifetime);
            Assert.AreEqual(3, _probe.Applied.Count);
        }

        [Test]
        public void NullAffectedCells_ProducesEmptyTimeline()
        {
            var payload = new CardActionSnapshot.ChaosFog
            {
                TargetPlayer = _player,
                ActualSize = 1,
                EffectId = Guid.NewGuid(),
                TargetCells = Array.Empty<Position>(),
                AffectedCells = null
            };

            var timeline = new ChaosFogTimeline(_board, _probe, payload);
            Assert.AreEqual(0, timeline.End);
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
