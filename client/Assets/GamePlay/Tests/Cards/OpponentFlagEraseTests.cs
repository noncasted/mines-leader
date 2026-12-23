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
    public sealed class OpponentFlagEraseTests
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
        public void FlagScorch_UnflagsInStaggeredOrder_ThenUpdatesFreeCells()
        {
            var left = new Position(3, 4);
            var right = new Position(5, 4);
            var neighbour = new Position(4, 4);
            _board.Cell(neighbour.x, neighbour.y).EnsureFree(animate: false).OnMinesUpdated(2);

            var payload = new CardActionSnapshot.OpponentFlagErase
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { right, left },
                UnflaggedCells = new List<Position> { right, left },
                UpdatedFreeCells = new List<OpenedCell> { new() { Position = neighbour, MinesAround = 2 } }
            };

            var timeline = new OpponentFlagEraseTimeline(_board, _probe, payload);
            CollectionAssert.AreEqual(new[] { left, right }, timeline.Targets.Select(t => t.Position));

            timeline.Advance(_lifetime, timeline.Targets[0].UnflagFrame);
            CollectionAssert.AreEqual(new[] { left }, _probe.Unflagged);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(new[] { left, right }, _probe.Unflagged);
            Assert.AreEqual(1, _probe.Updates);
        }

        [Test]
        public void EmptyFlags_PlaysFallbackBurstAndUpdatesFreeCells()
        {
            var payload = new CardActionSnapshot.OpponentFlagErase
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { new Position(4, 4) },
                UnflaggedCells = new List<Position>(),
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new OpponentFlagEraseTimeline(_board, _probe, payload);
            Assert.IsTrue(timeline.HasFallbackBurst);
            Assert.Greater(timeline.End, 0);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(0, _probe.Unflagged.Count);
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
            private readonly List<Position> _unflagged = new();

            public IReadOnlyList<Position> Unflagged => _unflagged;
            public int Updates { get; private set; }

            public void UnflagCell(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _unflagged.Add(position);
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Updates++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
