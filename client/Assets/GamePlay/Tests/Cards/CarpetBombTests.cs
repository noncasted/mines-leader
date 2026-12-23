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
    public sealed class CarpetBombTests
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
            _probe = new Probe(_board, _player);
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [Test]
        public void HorizontalLine_RollsLeftToRightAndClosesCellsInOrder()
        {
            var c1 = new Position(2, 4);
            var c2 = new Position(4, 4);
            var c3 = new Position(6, 4);

            var payload = new CardActionSnapshot.CarpetBomb
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { c3, c1, c2 },
                TakenCells = new List<Position> { c3, c1, c2 },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new CarpetBombTimeline(_board, _probe, payload);
            Assert.IsFalse(timeline.IsVertical);
            Assert.AreEqual(0f, timeline.RollerAngle);
            CollectionAssert.AreEqual(new[] { c1, c2, c3 }, timeline.Targets.Select(t => t.Position));

            timeline.Advance(_lifetime, timeline.Targets[0].TriggerFrame);
            CollectionAssert.AreEqual(new[] { c1 }, _probe.Taken);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(new[] { c1, c2, c3 }, _probe.Taken);
            Assert.AreEqual(1, _probe.Updates);
        }

        [Test]
        public void VerticalLine_RotatesRoller90DegreesAndClosesBottomToTop()
        {
            var b1 = new Position(4, 2);
            var b2 = new Position(4, 4);
            var b3 = new Position(4, 6);

            var payload = new CardActionSnapshot.CarpetBomb
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { b3, b1, b2 },
                TakenCells = new List<Position> { b3, b1, b2 },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new CarpetBombTimeline(_board, _probe, payload);
            Assert.IsTrue(timeline.IsVertical);
            Assert.AreEqual(90f, timeline.RollerAngle);
            CollectionAssert.AreEqual(new[] { b1, b2, b3 }, timeline.Targets.Select(t => t.Position));

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(new[] { b1, b2, b3 }, _probe.Taken);
        }

        private sealed class Probe : IBoardCellsAnimator
        {
            public Probe(FakeBoard board, Guid player)
            {
                _player = player;
                var context = new FakeGameContext(new FakePlayer(player, board), new FakePlayer(Guid.NewGuid(), null));
                _animator = new BoardCellsAnimator(context, new SilentAudioPlayer());
            }

            private readonly Guid _player;
            private readonly BoardCellsAnimator _animator;
            private readonly List<Position> _taken = new();

            public IReadOnlyList<Position> Taken => _taken;
            public int Updates { get; private set; }

            public void EnsureTaken(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _taken.Add(position);
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Updates++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
