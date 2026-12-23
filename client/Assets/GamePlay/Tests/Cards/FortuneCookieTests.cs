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
    public sealed class FortuneCookieTests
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
        public void GoldenPillars_HighlightsRevealedMinesInStaggeredOrder()
        {
            var left = new Position(2, 4);
            var right = new Position(6, 3);

            var payload = new CardActionSnapshot.FortuneCookie
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                RevealedMines = new List<Position> { right, left },
                TargetCells = new List<Position> { right, left },
                AffectedCells = new[] { right, left }
            };

            var timeline = new FortuneCookieTimeline(_board, _probe, payload);
            CollectionAssert.AreEqual(new[] { left, right }, timeline.Mines.Select(m => m.Position));

            timeline.Advance(_lifetime, timeline.Mines[0].ApplyFrame);
            CollectionAssert.AreEqual(new[] { left }, _probe.Applied);

            timeline.Finish(_lifetime);
            CollectionAssert.AreEqual(new[] { left, right }, _probe.Applied);
        }

        [Test]
        public void NullAffectedCells_ProducesEmptyTimeline()
        {
            var payload = new CardActionSnapshot.FortuneCookie
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                RevealedMines = new List<Position>(),
                TargetCells = new List<Position>(),
                AffectedCells = null
            };

            var timeline = new FortuneCookieTimeline(_board, _probe, payload);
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
                Assert.AreEqual(CellEffectType.MineHighlight, type);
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
