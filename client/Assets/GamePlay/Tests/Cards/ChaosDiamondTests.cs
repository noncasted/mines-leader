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
    public sealed class ChaosDiamondTests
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
        public void PrismPulse_OpensSafeAndFlagsMinesOutward_ThenRunsCascade()
        {
            var center = new Position(4, 4);
            var mine = new Position(5, 4);
            var farLeft = new Position(3, 4);
            var cascade = new Position(2, 4);

            var payload = new CardActionSnapshot.ChaosDiamond
            {
                TargetPlayer = _player,
                ActualSize = 2,
                TargetCells = new List<Position> { farLeft, mine, center },
                FlaggedCells = new List<Position> { mine },
                OpenedCells = new List<OpenedCell>
                {
                    new() { Position = center, MinesAround = 1 },
                    new() { Position = farLeft, MinesAround = 0 },
                    new() { Position = cascade, MinesAround = 1 }
                },
                UpdatedFreeCells = new List<OpenedCell>
                {
                    new() { Position = center, MinesAround = 1 },
                    new() { Position = farLeft, MinesAround = 0 },
                    new() { Position = cascade, MinesAround = 1 }
                }
            };

            var timeline = new ChaosDiamondTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, ChaosDiamondTimeline.PulseStartFrame);
            Assert.IsFalse(Cell(center).IsTaken());
            Assert.AreEqual(0, _probe.Flagged.Count);

            timeline.Advance(_lifetime, timeline.End);
            CollectionAssert.AreEqual(new[] { mine }, _probe.Flagged);
            Assert.IsFalse(Cell(farLeft).IsTaken());
            Assert.IsTrue(Cell(cascade).IsTaken());

            timeline.Reveal(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.CascadeCalls);
            Assert.IsFalse(Cell(cascade).IsTaken());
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
