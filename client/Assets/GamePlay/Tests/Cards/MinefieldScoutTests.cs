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
    public sealed class MinefieldScoutTests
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
        public void HorizontalLine_OpensSafeAndFlagsMinesInOrder_ThenSecondaryOutlineAndCascadeRupture()
        {
            var t0 = new Position(3, 4);
            var mine1 = new Position(4, 4);
            var t2 = new Position(5, 4);
            var mine2 = new Position(6, 4);
            var t4 = new Position(7, 4);
            var spill1 = new Position(5, 5);
            var spill2 = new Position(5, 3);

            var payload = new CardActionSnapshot.MinefieldScout
            {
                TargetPlayer = _player,
                TargetCells = new[] { t4, mine1, t0, t2, mine2 },
                RevealedCells = new[] { t4, mine1, t0, t2, mine2 },
                FlaggedCells = new[] { mine1, mine2 },
                OpenedCells = new[]
                {
                    new OpenedCell { Position = t0, MinesAround = 2 },
                    new OpenedCell { Position = t2, MinesAround = 0 },
                    new OpenedCell { Position = t4, MinesAround = 1 },
                    new OpenedCell { Position = spill1, MinesAround = 1 },
                    new OpenedCell { Position = spill2, MinesAround = 1 }
                },
                UpdatedFreeCells = new[]
                {
                    new OpenedCell { Position = t0, MinesAround = 2 },
                    new OpenedCell { Position = t2, MinesAround = 0 },
                    new OpenedCell { Position = t4, MinesAround = 1 },
                    new OpenedCell { Position = spill1, MinesAround = 1 },
                    new OpenedCell { Position = spill2, MinesAround = 1 }
                }
            };

            var timeline = new MinefieldScoutTimeline(_board, _probe, payload);
            Assert.IsFalse(timeline.IsVertical);
            Assert.AreEqual(0f, timeline.Angle, 0.001f);
            Assert.AreEqual(2, timeline.MineCount);
            Assert.AreEqual(3, timeline.SafeCount);
            CollectionAssert.AreEqual(new[] { t0, mine1, t2, mine2, t4 }, timeline.Targets.Select(t => t.Position));

            timeline.Select(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(payload.TargetCells, _probe.Selected);

            // Step through first target (safe) and second target (mine)
            timeline.Advance(_lifetime, timeline.Targets[0].TriggerFrame);
            Assert.IsTrue(Cell(t0).IsFree());
            Assert.AreEqual(1, Cell(t0).AnimatedOpens);
            Assert.AreEqual(2, Count(t0));
            Assert.IsEmpty(_probe.Flagged);

            timeline.Advance(_lifetime, timeline.Targets[1].TriggerFrame);
            CollectionAssert.AreEqual(new[] { mine1 }, _probe.Flagged);
            Assert.IsTrue(Cell(mine1).IsTaken());
            Assert.IsTrue(Cell(t2).IsTaken());

            // Finish falcon pass
            timeline.Advance(_lifetime, timeline.End);
            CollectionAssert.AreEqual(new[] { mine1, mine2 }, _probe.Flagged);
            Assert.IsTrue(Cell(t2).IsFree());
            Assert.IsTrue(Cell(t4).IsFree());
            Assert.IsTrue(Cell(spill1).IsTaken());
            Assert.IsTrue(Cell(spill2).IsTaken());

            // Secondary cascade wave outlines ONLY spill cells, then ruptures them once
            var reveal = timeline.Reveal(_lifetime);
            CollectionAssert.AreEquivalent(new[] { spill1, spill2 }, _probe.Outlined);
            Assert.IsTrue(Cell(spill1).IsTaken());
            Assert.AreEqual(0, _probe.Updates);

            _probe.Finish();
            reveal.GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.Updates);
            Assert.IsTrue(Cell(spill1).IsFree());
            Assert.IsTrue(Cell(spill2).IsFree());
            Assert.AreEqual(1, Cell(spill1).AnimatedOpens);
            Assert.AreEqual(1, Cell(spill2).AnimatedOpens);
            Assert.AreEqual(1, Cell(t0).AnimatedOpens);
            Assert.AreEqual(1, Cell(t2).AnimatedOpens);
            Assert.AreEqual(1, Cell(t4).AnimatedOpens);
        }

        [Test]
        public void VerticalLineWithGap_RotatesFlight90Degrees_AndPreservesMonotonicTriggers()
        {
            var targets = new[] { new Position(6, 8), new Position(6, 2), new Position(6, 4), new Position(6, 6) };
            var payload = new CardActionSnapshot.MinefieldScout
            {
                TargetPlayer = _player,
                TargetCells = targets,
                RevealedCells = targets,
                FlaggedCells = new[] { new Position(6, 4) },
                OpenedCells = new[]
                {
                    new OpenedCell { Position = new Position(6, 2), MinesAround = 1 },
                    new OpenedCell { Position = new Position(6, 6), MinesAround = 1 },
                    new OpenedCell { Position = new Position(6, 8), MinesAround = 1 }
                },
                UpdatedFreeCells = new[]
                {
                    new OpenedCell { Position = new Position(6, 2), MinesAround = 1 },
                    new OpenedCell { Position = new Position(6, 6), MinesAround = 1 },
                    new OpenedCell { Position = new Position(6, 8), MinesAround = 1 }
                }
            };

            var timeline = new MinefieldScoutTimeline(_board, _probe, payload);
            Assert.IsTrue(timeline.IsVertical);
            Assert.AreEqual(90f, timeline.Angle, 0.001f);
            Assert.AreEqual(Vector2.up, timeline.Direction);
            CollectionAssert.AreEqual(
                new[] { new Position(6, 2), new Position(6, 4), new Position(6, 6), new Position(6, 8) },
                timeline.Targets.Select(t => t.Position));

            for (var i = 1; i < timeline.Targets.Count; i++)
                Assert.Greater(timeline.Targets[i].TriggerFrame, timeline.Targets[i - 1].TriggerFrame);

            timeline.Advance(_lifetime, timeline.End);
            timeline.Reveal(_lifetime).GetAwaiter().GetResult();

            Assert.IsNull(_probe.Outlined);
            CollectionAssert.AreEqual(new[] { new Position(6, 4) }, _probe.Flagged);
            Assert.AreEqual(1, _probe.Updates);
        }

        [Test]
        public void CancelMidFlight_StopsRemainingCellsAndSecondaryWave()
        {
            var t0 = new Position(2, 5);
            var mine = new Position(3, 5);
            var spill = new Position(2, 6);
            var payload = new CardActionSnapshot.MinefieldScout
            {
                TargetPlayer = _player,
                TargetCells = new[] { t0, mine },
                RevealedCells = new[] { t0, mine },
                FlaggedCells = new[] { mine },
                OpenedCells = new[]
                {
                    new OpenedCell { Position = t0, MinesAround = 0 },
                    new OpenedCell { Position = spill, MinesAround = 1 }
                },
                UpdatedFreeCells = new[]
                {
                    new OpenedCell { Position = t0, MinesAround = 0 },
                    new OpenedCell { Position = spill, MinesAround = 1 }
                }
            };

            var timeline = new MinefieldScoutTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, timeline.Targets[0].TriggerFrame);
            Assert.IsTrue(Cell(t0).IsFree());
            Assert.IsEmpty(_probe.Flagged);

            _lifetime.Terminate();
            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, timeline.End));
            Assert.Throws<OperationCanceledException>(() => timeline.Reveal(_lifetime).GetAwaiter().GetResult());
            Assert.IsEmpty(_probe.Flagged);
            Assert.IsTrue(Cell(spill).IsTaken());
            Assert.AreEqual(0, _probe.Updates);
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
