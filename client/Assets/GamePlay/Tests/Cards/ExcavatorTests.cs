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
    public sealed class ExcavatorTests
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
        public void Cross_DrillsCenterThenRingsOutward_ThenSecondaryOutlineAndCascadeRupture()
        {
            var center = new Position(5, 4);
            var left1 = new Position(4, 4);
            var leftMine = new Position(3, 4);
            var right1 = new Position(6, 4);
            var rightMine = new Position(7, 4);
            var up1 = new Position(5, 5);
            var up2 = new Position(5, 6);
            var downMine = new Position(5, 3);
            var down2 = new Position(5, 2);
            var spill1 = new Position(4, 5);
            var spill2 = new Position(3, 5);

            var targets = new[] { down2, rightMine, center, left1, up1, leftMine, downMine, right1, up2 };
            var opened = new[]
            {
                new OpenedCell { Position = center, MinesAround = 1 },
                new OpenedCell { Position = left1, MinesAround = 0 },
                new OpenedCell { Position = right1, MinesAround = 2 },
                new OpenedCell { Position = up1, MinesAround = 1 },
                new OpenedCell { Position = up2, MinesAround = 1 },
                new OpenedCell { Position = down2, MinesAround = 1 },
                new OpenedCell { Position = spill1, MinesAround = 1 },
                new OpenedCell { Position = spill2, MinesAround = 1 }
            };

            var payload = new CardActionSnapshot.Excavator
            {
                TargetPlayer = _player,
                TargetCells = targets,
                FlaggedCells = new[] { leftMine, rightMine, downMine },
                OpenedCells = opened,
                UpdatedFreeCells = opened
            };

            var timeline = new ExcavatorTimeline(_board, _probe, payload);
            Assert.AreEqual(center, timeline.CenterGrid);
            Assert.AreEqual(4, timeline.Arms.Count);
            Assert.AreEqual(2, timeline.MaxReach);
            Assert.AreEqual(3, timeline.MineCount);
            Assert.AreEqual(5, timeline.ArmSafeCount);

            timeline.Select(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(targets, _probe.Selected);

            // Ring 0 (center) opens first at DrillImpactFrame
            timeline.Advance(_lifetime, ExcavatorTimeline.DrillImpactFrame);
            Assert.IsTrue(Cell(center).IsFree());
            Assert.IsTrue(Cell(left1).IsTaken());
            Assert.IsEmpty(_probe.Flagged);

            // Ring 1 opens safe cells and flags downMine
            timeline.Advance(_lifetime, ExcavatorTimeline.DrillImpactFrame + ExcavatorTimeline.FramesPerRing);
            Assert.IsTrue(Cell(left1).IsFree());
            Assert.IsTrue(Cell(right1).IsFree());
            Assert.IsTrue(Cell(up1).IsFree());
            CollectionAssert.AreEqual(new[] { downMine }, _probe.Flagged);
            Assert.IsTrue(Cell(up2).IsTaken());

            // Ring 2 completes the cross, leaving cascade cells closed for secondary outline
            timeline.Advance(_lifetime, timeline.End);
            CollectionAssert.AreEquivalent(new[] { downMine, leftMine, rightMine }, _probe.Flagged);
            Assert.IsTrue(Cell(up2).IsFree());
            Assert.IsTrue(Cell(down2).IsFree());
            Assert.IsTrue(Cell(spill1).IsTaken());
            Assert.IsTrue(Cell(spill2).IsTaken());

            // Secondary cascade outlines ONLY spill cells, then ruptures them once
            var reveal = timeline.Reveal(_lifetime);
            CollectionAssert.AreEquivalent(new[] { spill1, spill2 }, _probe.Outlined);
            Assert.AreEqual(0, _probe.Updates);

            _probe.Finish();
            reveal.GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.Updates);
            Assert.AreEqual(1, Cell(spill1).AnimatedOpens);
            Assert.AreEqual(1, Cell(spill2).AnimatedOpens);
            Assert.AreEqual(1, Cell(center).AnimatedOpens);
            Assert.AreEqual(1, Cell(left1).AnimatedOpens);
        }

        [Test]
        public void ClippedCrossWithoutCenter_ResolvesModeCenterAndOnlyActiveArms()
        {
            // Center (4,4) already open; only right (5,4),(6,4),(7,4) and up (4,5),(4,6) remain (Max-style radius 3)
            var targets = new[]
            {
                new Position(5, 4), new Position(6, 4), new Position(7, 4),
                new Position(4, 5), new Position(4, 6)
            };
            var opened = targets.Select(p => new OpenedCell { Position = p, MinesAround = 1 }).ToArray();
            var payload = new CardActionSnapshot.Excavator
            {
                TargetPlayer = _player,
                TargetCells = targets,
                FlaggedCells = Array.Empty<Position>(),
                OpenedCells = opened,
                UpdatedFreeCells = opened
            };

            var timeline = new ExcavatorTimeline(_board, _probe, payload);
            Assert.AreEqual(new Position(4, 4), timeline.CenterGrid);
            Assert.AreEqual(2, timeline.Arms.Count);
            Assert.AreEqual(3, timeline.MaxReach);

            timeline.Advance(_lifetime, timeline.End);
            timeline.Reveal(_lifetime).GetAwaiter().GetResult();
            Assert.IsNull(_probe.Outlined);
            Assert.IsTrue(targets.All(p => Cell(p).IsFree()));
        }

        [Test]
        public void CancelMidDrill_StopsRemainingRingsAndSecondaryWave()
        {
            var center = new Position(5, 5);
            var mine = new Position(6, 5);
            var spill = new Position(4, 5);
            var payload = new CardActionSnapshot.Excavator
            {
                TargetPlayer = _player,
                TargetCells = new[] { center, mine },
                FlaggedCells = new[] { mine },
                OpenedCells = new[]
                {
                    new OpenedCell { Position = center, MinesAround = 0 },
                    new OpenedCell { Position = spill, MinesAround = 1 }
                },
                UpdatedFreeCells = new[]
                {
                    new OpenedCell { Position = center, MinesAround = 0 },
                    new OpenedCell { Position = spill, MinesAround = 1 }
                }
            };

            var timeline = new ExcavatorTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, ExcavatorTimeline.DrillImpactFrame);
            Assert.IsTrue(Cell(center).IsFree());
            Assert.IsEmpty(_probe.Flagged);

            _lifetime.Terminate();
            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, timeline.End));
            Assert.Throws<OperationCanceledException>(() => timeline.Reveal(_lifetime).GetAwaiter().GetResult());
            Assert.IsEmpty(_probe.Flagged);
            Assert.IsTrue(Cell(spill).IsTaken());
            Assert.AreEqual(0, _probe.Updates);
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
            private readonly UniTaskCompletionSource _outline = new();
            private readonly List<Position> _flagged = new();

            public IReadOnlyList<Position> Selected { get; private set; }
            public IReadOnlyList<Position> Outlined { get; private set; }
            public IReadOnlyList<Position> Flagged => _flagged;
            public int Updates { get; private set; }

            public void Finish() => _outline.TrySetResult();

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                Assert.AreEqual(_player, targetPlayer);
                Selected = positions;
                return UniTask.CompletedTask;
            }

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                Assert.AreEqual(_player, targetPlayer);
                Outlined = positions;
                return _outline.Task;
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Updates++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public void FlagCell(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _flagged.Add(position);
                _animator.FlagCell(targetPlayer, position);
            }

            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
