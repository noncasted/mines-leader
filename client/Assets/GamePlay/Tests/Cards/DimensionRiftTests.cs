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
    public sealed class DimensionRiftTests
    {
        private Lifetime _lifetime;
        private FakeBoard _ownerBoard;
        private FakeBoard _targetBoard;
        private Probe _probe;
        private Guid _owner;
        private Guid _target;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _owner = Guid.NewGuid();
            _target = Guid.NewGuid();
            _ownerBoard = FakeBoard.Match(Vector2.zero);
            _targetBoard = FakeBoard.Match(new Vector2(12f, 0f));
            _probe = new Probe(_owner, _ownerBoard, _target, _targetBoard);
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [Test]
        public void TwinVortices_SwapsBothBoardsAtSwapFrame_ThenUpdatesCounts()
        {
            var cellA = new Position(4, 4);
            var cellB = new Position(5, 4);

            var payload = new CardActionSnapshot.DimensionRift
            {
                OwnerPlayer = _owner,
                TargetPlayer = _target,
                TargetCells = new List<Position> { cellA, cellB },
                OwnerTakenCells = new List<Position> { cellA },
                OwnerFlaggedCells = new List<Position> { cellA },
                OwnerUnflaggedCells = new List<Position>(),
                OwnerOpenedCells = new List<OpenedCell> { new() { Position = cellB, MinesAround = 1 } },
                OwnerUpdatedFreeCells = new List<OpenedCell>(),
                TargetTakenCells = new List<Position> { cellB },
                TargetFlaggedCells = new List<Position>(),
                TargetUnflaggedCells = new List<Position> { cellB },
                TargetOpenedCells = new List<OpenedCell> { new() { Position = cellA, MinesAround = 2 } },
                TargetUpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new DimensionRiftTimeline(_ownerBoard, _targetBoard, _probe, payload);
            Assert.AreNotEqual(timeline.OwnerCenterWorld, timeline.TargetCenterWorld);

            timeline.Advance(_lifetime, DimensionRiftTimeline.SwapFrame - 1);
            Assert.AreEqual(0, _probe.TakenCalls);

            timeline.Advance(_lifetime, DimensionRiftTimeline.SwapFrame);
            Assert.AreEqual(2, _probe.TakenCalls);
            Assert.AreEqual(1, _probe.FlaggedCalls);
            Assert.AreEqual(1, _probe.UnflaggedCalls);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(4, _probe.OpenCalls);
        }

        [Test]
        public void CancelBeforeSwap_LeavesBothBoardsUntouched()
        {
            var cellA = new Position(4, 4);
            var payload = new CardActionSnapshot.DimensionRift
            {
                OwnerPlayer = _owner,
                TargetPlayer = _target,
                TargetCells = new List<Position> { cellA },
                OwnerTakenCells = new List<Position> { cellA },
                OwnerFlaggedCells = new List<Position>(),
                OwnerUnflaggedCells = new List<Position>(),
                OwnerOpenedCells = new List<OpenedCell>(),
                OwnerUpdatedFreeCells = new List<OpenedCell>(),
                TargetTakenCells = new List<Position>(),
                TargetFlaggedCells = new List<Position>(),
                TargetUnflaggedCells = new List<Position>(),
                TargetOpenedCells = new List<OpenedCell>(),
                TargetUpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new DimensionRiftTimeline(_ownerBoard, _targetBoard, _probe, payload);
            _lifetime.Terminate();

            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, DimensionRiftTimeline.SwapFrame));
            Assert.AreEqual(0, _probe.TakenCalls);
        }

        private sealed class Probe : IBoardCellsAnimator
        {
            public Probe(Guid owner, FakeBoard ownerBoard, Guid target, FakeBoard targetBoard)
            {
                var context = new FakeGameContext(new FakePlayer(owner, ownerBoard), new FakePlayer(target, targetBoard));
                _animator = new BoardCellsAnimator(context, new SilentAudioPlayer());
            }

            private readonly BoardCellsAnimator _animator;

            public int TakenCalls { get; private set; }
            public int FlaggedCalls { get; private set; }
            public int UnflaggedCalls { get; private set; }
            public int OpenCalls { get; private set; }

            public void EnsureTaken(Guid targetPlayer, Position position) => TakenCalls++;
            public void FlagCell(Guid targetPlayer, Position position) => FlaggedCalls++;
            public void UnflagCell(Guid targetPlayer, Position position) => UnflaggedCalls++;

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                OpenCalls++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
