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
    public sealed class BloodhoundTests
    {
        private static readonly Position Top = new(8, 9);
        private static readonly Position Left = new(7, 8);
        private static readonly Position Middle = new(8, 8);
        private static readonly Position Right = new(9, 8);
        private static readonly Position Bottom = new(8, 7);
        private static readonly Position Spill = new(9, 9);
        private static readonly Position Neighbour = new(8, 10);

        private Lifetime _lifetime;
        private FakeBoard _board;
        private int _sounds;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _board = FakeBoard.Match(Vector2.zero);
            _sounds = 0;
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [Test]
        public void Cross_StrokesAndOpeningFollowTheStudy_ChangedNeighbourIsSeparate()
        {
            var timeline = Cross();
            CollectionAssert.AreEqual(new[] { 11, 0, 5, 8, 3 }, timeline.Targets.Select(tile => tile.Strike));
            Assert.AreEqual(1, timeline.Changes.Count);
            Assert.AreSame(Cell(Neighbour), timeline.Changes[0].Cell);

            timeline.Advance(_lifetime, 16, Detonate);
            Assert.IsTrue(Cell(Top).IsTaken());
            Assert.AreEqual(0, _sounds);
            timeline.Advance(_lifetime, 17, Detonate);
            Assert.AreEqual(1, _sounds);
            Assert.IsTrue(Cell(Top).IsFree());
            Assert.IsTrue(Cell(Middle).IsTaken());
            timeline.Advance(_lifetime, 18, Detonate);
            Assert.IsTrue(Cell(Middle).IsFree());
            Assert.IsTrue(Cell(Left).IsTaken());
            Assert.IsTrue(Cell(Right).IsTaken());
            timeline.Advance(_lifetime, 19, Detonate);
            Assert.IsTrue(Cell(Left).IsFree());
            Assert.IsTrue(Cell(Right).IsFree());
            Assert.IsTrue(Cell(Bottom).IsTaken());
            timeline.Advance(_lifetime, 20, Detonate);
            Assert.IsTrue(Cell(Bottom).IsFree());
            Assert.AreEqual(2, Count(Neighbour));
            timeline.Advance(_lifetime, 22, Detonate);
            Assert.AreEqual(1, Count(Neighbour));
            Assert.IsTrue(Cell(Spill).IsTaken());
            timeline.Advance(_lifetime, 37, Detonate);
            Assert.IsTrue(Cell(Spill).IsTaken());
            Assert.AreEqual(1, _sounds);
        }

        [TestCase(false)]
        [TestCase(true)]
        public void Cascade_AwaitsOneOutlineBeforeStandardOpen_OrCancels(bool cancel)
        {
            var timeline = Cross(duplicateSpill: true);
            timeline.Advance(_lifetime, BloodhoundTimeline.CascadeStart, Detonate);
            var animator = new Wave(_board);
            var play = timeline.RevealCascade(_lifetime, animator);

            Assert.AreEqual(1, animator.Outlines);
            CollectionAssert.AreEqual(new[] { Spill }, animator.Positions);
            Assert.AreEqual(0, animator.Opens);
            Assert.IsTrue(Cell(Spill).IsTaken());

            if (cancel)
                _lifetime.Terminate();

            animator.FinishOutline();

            if (cancel)
            {
                Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
                Assert.AreEqual(0, animator.Opens);
                Assert.IsTrue(Cell(Spill).IsTaken());
                return;
            }

            play.GetAwaiter().GetResult();
            Assert.AreEqual(1, animator.Opens);
            Assert.AreEqual(3, Count(Spill));
            Assert.AreEqual(1, Cell(Spill).AnimatedOpens);
            Assert.AreEqual(0, Cell(Middle).AnimatedOpens);
        }

        [TestCase(3, 5, 0)]
        [TestCase(4, 12, 3)]
        public void SkippedFrames_OnlyConfirmedMinesSound_NoSecondAnimation(int size, int count, int mines)
        {
            var cells = new List<IBoardCell>();
            new CardBloodhoundAction.Pattern(_board, size).GetDropData(new Vector2Int(8, 8), cells);
            var targets = cells.Select(cell => cell.BoardPosition.ToPosition()).ToArray();
            Assert.AreEqual(count, targets.Length);
            var opened = targets.Select(position => new OpenedCell { Position = position, MinesAround = 2 }).ToArray();
            var payload = new CardActionSnapshot.Bloodhound
            {
                TargetPlayer = Guid.NewGuid(),
                TargetCells = targets,
                OpenedCells = opened,
                ExplodedCells = targets.Take(mines).ToArray(),
                UpdatedFreeCells = opened
            };

            var timeline = new BloodhoundTimeline(_board, payload);
            Assert.AreEqual(count, timeline.Targets.Count);
            Assert.AreEqual(mines, timeline.Mines.Count);
            Assert.IsEmpty(timeline.Changes);
            timeline.Advance(_lifetime, 37, Detonate);
            timeline.Advance(_lifetime, 37, Detonate);

            var animator = new Wave(_board);
            timeline.RevealCascade(_lifetime, animator).GetAwaiter().GetResult();
            Assert.AreEqual(0, animator.Outlines);
            Assert.AreEqual(0, animator.Opens);
            Assert.AreEqual(mines, _sounds);
            foreach (var target in targets)
            {
                Assert.AreEqual(2, Count(target));
                Assert.AreEqual(0, Cell(target).AnimatedOpens);
                Assert.IsNull(Cell(target).Exploded);
            }
        }

        [TestCase(0, 0)]
        [TestCase(17, 1)]
        public void CancelBeforeCounts_NoLaterWrites(int frame, int sounds)
        {
            var timeline = Cross();
            timeline.Advance(_lifetime, frame, Detonate);
            _lifetime.Terminate();
            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, 37, Detonate));
            Assert.AreEqual(sounds, _sounds);
            Assert.IsTrue(Cell(Bottom).IsTaken());
            Assert.IsTrue(Cell(Spill).IsTaken());
            Assert.AreEqual(2, Count(Neighbour));
        }

        [Test]
        public void ClippedFootprint_SingleCellOpensWithoutTouchingBlockedNeighbour()
        {
            var opened = new[] { new OpenedCell { Position = new Position(0, 0) } };
            var timeline = new BloodhoundTimeline(_board, new CardActionSnapshot.Bloodhound
            {
                TargetPlayer = Guid.NewGuid(),
                TargetCells = new[] { opened[0].Position },
                OpenedCells = opened,
                ExplodedCells = Array.Empty<Position>(),
                UpdatedFreeCells = opened
            });

            Assert.AreEqual(0, timeline.Targets[0].Strike);
            timeline.Advance(_lifetime, 17, Detonate);
            Assert.IsTrue(_board.Cell(0, 0).IsFree());
            Assert.IsTrue(_board.Cell(1, 0).IsTaken());
            Assert.AreEqual(0, _sounds);
        }

        private BloodhoundTimeline Cross(bool duplicateSpill = false)
        {
            Cell(Neighbour).EnsureFree().OnMinesUpdated(2);
            var targets = new[] { Bottom, Left, Middle, Right, Top };
            var opened = targets.Select(position => new OpenedCell { Position = position }).ToList();
            opened.Add(new OpenedCell { Position = Spill, MinesAround = 3 });
            if (duplicateSpill)
                opened.Add(new OpenedCell { Position = Spill, MinesAround = 3 });

            var updated = new List<OpenedCell>(opened) { new() { Position = Neighbour, MinesAround = 1 } };
            return new BloodhoundTimeline(_board, new CardActionSnapshot.Bloodhound
            {
                TargetPlayer = Guid.NewGuid(),
                TargetCells = targets,
                OpenedCells = opened,
                ExplodedCells = new[] { Top },
                UpdatedFreeCells = updated
            });
        }

        private void Detonate() => _sounds++;
        private FakeCell Cell(Position position) => _board.Cell(position.x, position.y);
        private int Count(Position position) => ((ICellFreeState)Cell(position).State.Value).MinesAround.Value;

        private sealed class Wave : IBoardCellsAnimator
        {
            public Wave(FakeBoard board)
            {
                _board = board;
            }

            private readonly FakeBoard _board;
            private readonly UniTaskCompletionSource _outline = new();
            private Guid _player;

            public int Outlines { get; private set; }
            public int Opens { get; private set; }
            public IReadOnlyList<Position> Positions { get; private set; }

            public void FinishOutline() => _outline.TrySetResult();

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                Outlines++;
                Positions = positions;
                _player = targetPlayer;
                return _outline.Task;
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Opens++;
                Assert.AreEqual(_player, targetPlayer);
                CollectionAssert.AreEqual(Positions, cells.Select(cell => cell.Position));
                var context = new FakeGameContext(new FakePlayer(_player, _board), new FakePlayer(Guid.NewGuid(), null));
                return new BoardCellsAnimator(context, new SilentAudioPlayer()).OpenCells(lifetime, targetPlayer, cells);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
                => throw new NotSupportedException();

            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type)
                => throw new NotSupportedException();

            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position)
                => throw new NotSupportedException();

            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
        }
    }
}
