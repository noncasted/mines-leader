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
    public sealed class OpponentBombTests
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
        public void SafeHit_OpensDirectTargetOnImpact_ThenShowsCascade()
        {
            var target = new Position(4, 4);
            var cascade = new Position(5, 4);
            var payload = new CardActionSnapshot.OpponentBomb
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { target },
                OpenedCells = new List<OpenedCell>
                {
                    new() { Position = target, MinesAround = 0 },
                    new() { Position = cascade, MinesAround = 1 }
                },
                UpdatedFreeCells = new List<OpenedCell>
                {
                    new() { Position = target, MinesAround = 0 },
                    new() { Position = cascade, MinesAround = 1 }
                },
                ExplodedCells = new List<Position>()
            };

            var timeline = new OpponentBombTimeline(_board, _probe, payload);
            Assert.IsFalse(timeline.IsMine);
            Assert.IsTrue(timeline.DirectOpens);

            timeline.Advance(_lifetime, OpponentBombTimeline.ImpactFrame - 1);
            Assert.IsTrue(Cell(target).IsTaken());

            timeline.Advance(_lifetime, OpponentBombTimeline.ImpactFrame);
            Assert.IsFalse(Cell(target).IsTaken());
            Assert.IsTrue(Cell(cascade).IsTaken());
            Assert.AreEqual(0, _probe.CascadeCalls);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.CascadeCalls);
            Assert.IsFalse(Cell(cascade).IsTaken());
            Assert.AreEqual(1, Count(cascade));
        }

        [Test]
        public void MineHit_ExplodesOnImpactAndDoesNotBypassExplosion()
        {
            var target = new Position(3, 3);
            var payload = new CardActionSnapshot.OpponentBomb
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { target },
                OpenedCells = new List<OpenedCell> { new() { Position = target, MinesAround = 2 } },
                UpdatedFreeCells = new List<OpenedCell> { new() { Position = target, MinesAround = 2 } },
                ExplodedCells = new List<Position> { target }
            };

            var timeline = new OpponentBombTimeline(_board, _probe, payload);
            Assert.IsTrue(timeline.IsMine);

            timeline.Advance(_lifetime, OpponentBombTimeline.ImpactFrame);
            CollectionAssert.AreEqual(new[] { target }, _probe.Exploded);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(0, _probe.CascadeCalls);
            Assert.IsFalse(Cell(target).IsTaken());
        }

        [Test]
        public void CancelBeforeImpact_StopsOpenAndCascade()
        {
            var target = new Position(2, 2);
            var payload = new CardActionSnapshot.OpponentBomb
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { target },
                OpenedCells = new List<OpenedCell> { new() { Position = target, MinesAround = 1 } },
                UpdatedFreeCells = new List<OpenedCell> { new() { Position = target, MinesAround = 1 } },
                ExplodedCells = new List<Position>()
            };

            var timeline = new OpponentBombTimeline(_board, _probe, payload);
            _lifetime.Terminate();

            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, OpponentBombTimeline.ImpactFrame));
            Assert.IsTrue(Cell(target).IsTaken());
        }

        private FakeCell Cell(Position position) => _board.Cell(position.x, position.y);
        private int Count(Position position) => ((ICellFreeState)Cell(position).State.Value).MinesAround.Value;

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
            private readonly List<Position> _exploded = new();

            public IReadOnlyList<Position> Exploded => _exploded;
            public int CascadeCalls { get; private set; }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
                => UniTask.CompletedTask;

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                CascadeCalls++;
                return UniTask.CompletedTask;
            }

            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type)
            {
                Assert.AreEqual(_player, targetPlayer);
                _exploded.Add(position);
                return UniTask.CompletedTask;
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
                => _animator.OpenCells(lifetime, targetPlayer, cells);

            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
        }
    }
}
