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
    public sealed class ChaosScoutTests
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
        public void RollingDie_HorizontalLine_OpensAndFlagsInOrder_ThenShowsCascade()
        {
            var c1 = new Position(2, 4);
            var mine = new Position(4, 4);
            var c3 = new Position(6, 4);
            var cascade = new Position(6, 5);

            var payload = new CardActionSnapshot.ChaosScout
            {
                TargetPlayer = _player,
                ActualLength = 5,
                TargetCells = new List<Position> { c3, c1, mine },
                FlaggedCells = new List<Position> { mine },
                OpenedCells = new List<OpenedCell>
                {
                    new() { Position = c1, MinesAround = 1 },
                    new() { Position = c3, MinesAround = 0 },
                    new() { Position = cascade, MinesAround = 1 }
                },
                UpdatedFreeCells = new List<OpenedCell>
                {
                    new() { Position = c1, MinesAround = 1 },
                    new() { Position = c3, MinesAround = 0 },
                    new() { Position = cascade, MinesAround = 1 }
                }
            };

            var timeline = new ChaosScoutTimeline(_board, _probe, payload);
            Assert.IsFalse(timeline.IsVertical);
            CollectionAssert.AreEqual(new[] { c1, mine, c3 }, timeline.Targets.Select(t => t.Position));

            timeline.Advance(_lifetime, timeline.Targets[0].TriggerFrame);
            Assert.IsFalse(Cell(c1).IsTaken());
            Assert.AreEqual(0, _probe.Flagged.Count);

            timeline.Reveal(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(new[] { mine }, _probe.Flagged);
            Assert.AreEqual(1, _probe.CascadeCalls);
            Assert.IsFalse(Cell(cascade).IsTaken());
        }

        [Test]
        public void RollingDie_VerticalLine_DetectsVerticalOrientation()
        {
            var b1 = new Position(4, 2);
            var b2 = new Position(4, 4);
            var b3 = new Position(4, 6);

            var payload = new CardActionSnapshot.ChaosScout
            {
                TargetPlayer = _player,
                ActualLength = 5,
                TargetCells = new List<Position> { b3, b1, b2 },
                FlaggedCells = new List<Position>(),
                OpenedCells = new List<OpenedCell>(),
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new ChaosScoutTimeline(_board, _probe, payload);
            Assert.IsTrue(timeline.IsVertical);
            CollectionAssert.AreEqual(new[] { b1, b2, b3 }, timeline.Targets.Select(t => t.Position));
        }

        private FakeCell Cell(Position position) => _board.Cell(position.x, position.y);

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
            private readonly List<Position> _flagged = new();

            public IReadOnlyList<Position> Flagged => _flagged;
            public int CascadeCalls { get; private set; }

            public void FlagCell(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _flagged.Add(position);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                CascadeCalls++;
                return UniTask.CompletedTask;
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
                => _animator.OpenCells(lifetime, targetPlayer, cells);

            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
