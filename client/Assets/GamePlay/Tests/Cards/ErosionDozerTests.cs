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
    public sealed class ErosionDozerTests
    {
        private static readonly Position First = new(9, 9);
        private static readonly Position Second = new(9, 8);
        private static readonly Position Mine = new(8, 9);
        private static readonly Position Spill = new(8, 8);
        private static readonly Position Neighbour = new(8, 10);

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
        public void Soil_FollowsSelectionOrder_OnlyConfirmedMineDetonates_ThenOutlineAndRupture()
        {
            var timeline = Cross();
            timeline.Select(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(new[] { First, Second, Mine }, _probe.Selected);
            Assert.AreEqual(26, timeline.Detonation);
            Assert.AreEqual(1, timeline.Mines.Count);
            Assert.AreEqual(10, timeline.Mines[0].Start);
            Assert.AreSame(Cell(Mine), timeline.Mines[0].Cell);

            timeline.Advance(_lifetime, 0);
            Assert.IsTrue(Cell(First).IsFree());
            timeline.Advance(_lifetime, 4);
            Assert.IsTrue(Cell(Second).IsTaken());
            timeline.Advance(_lifetime, 5);
            Assert.IsTrue(Cell(Second).IsFree());
            timeline.Advance(_lifetime, 26);
            Assert.IsTrue(Cell(Mine).IsTaken());
            Assert.AreEqual(0, Cell(First).AnimatedOpens);
            Assert.AreEqual(0, Cell(Second).AnimatedOpens);

            timeline.Explode(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(new[] { Mine }, _probe.Explosions);
            Assert.AreEqual(CellExplosionType.Mine, Cell(Mine).Exploded);
            Assert.AreEqual(1, timeline.Changes.Count);
            Assert.AreSame(Cell(Neighbour), timeline.Changes[0].Cell);

            var reveal = timeline.Reveal(_lifetime);
            CollectionAssert.AreEqual(new[] { Spill }, _probe.Outlined);
            Assert.IsTrue(Cell(Spill).IsTaken());
            Assert.AreEqual(2, Count(Neighbour));
            Assert.AreEqual(0, _probe.Updates);

            _probe.Finish();
            reveal.GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.Updates);
            Assert.AreEqual(1, Cell(Spill).AnimatedOpens);
            Assert.AreEqual(0, Cell(Neighbour).AnimatedOpens);
            Assert.AreEqual(1, Count(Neighbour));
            Assert.AreEqual(3, Count(First));
        }

        [TestCase(1, 0)]
        [TestCase(1, 1)]
        [TestCase(3, 0)]
        [TestCase(5, 3)]
        public void NoSpill_SkippedFramesOpenExactFootprint_NoSecondaryOutline(int size, int mines)
        {
            var positions = Enumerable.Range(0, size).Select(i => new Position(i, 0)).ToArray();
            var updates = positions.Select(p => new OpenedCell { Position = p, MinesAround = 2 }).ToArray();
            var payload = new CardActionSnapshot.ErosionDozer
            {
                TargetPlayer = _player,
                TargetCells = positions,
                ExplodedCells = positions.Take(mines).ToArray(),
                OpenedCells = updates,
                UpdatedFreeCells = updates
            };

            var timeline = new ErosionDozerTimeline(_board, _probe, payload);
            timeline.Select(_lifetime).GetAwaiter().GetResult();
            timeline.Advance(_lifetime, timeline.Detonation);
            timeline.Advance(_lifetime, timeline.Detonation);
            Assert.AreEqual(mines, timeline.Mines.Count);
            Assert.AreEqual(mines, positions.Count(p => Cell(p).IsTaken()));
            timeline.Explode(_lifetime).GetAwaiter().GetResult();
            timeline.Reveal(_lifetime).GetAwaiter().GetResult();

            Assert.AreEqual(1, _probe.Updates);
            Assert.IsNull(_probe.Outlined);
            Assert.IsEmpty(timeline.Changes);
            CollectionAssert.AreEqual(payload.ExplodedCells, _probe.Explosions);
            Assert.IsTrue(positions.All(p => Count(p) == 2));
            Assert.IsTrue(_board.Cell(size, 0).IsTaken());
        }

        [Test]
        public void CancelBeforeBlast_NoDetonationOrResult()
        {
            var timeline = Cross();
            timeline.Advance(_lifetime, 4);
            _lifetime.Terminate();

            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, timeline.Detonation));
            Assert.Throws<OperationCanceledException>(() => timeline.Explode(_lifetime).GetAwaiter().GetResult());
            Assert.IsTrue(Cell(Second).IsTaken());
            Assert.IsTrue(Cell(Mine).IsTaken());
            Assert.IsEmpty(_probe.Explosions);
            Assert.AreEqual(0, _probe.Updates);
        }

        [Test]
        public void CancelDuringOutline_NoStandardOpenOrCountChange()
        {
            var timeline = Cross();
            timeline.Advance(_lifetime, timeline.Detonation);
            timeline.Explode(_lifetime).GetAwaiter().GetResult();
            var reveal = timeline.Reveal(_lifetime);
            _lifetime.Terminate();
            _probe.Finish();

            Assert.Throws<OperationCanceledException>(() => reveal.GetAwaiter().GetResult());
            Assert.IsTrue(Cell(Spill).IsTaken());
            Assert.AreEqual(2, Count(Neighbour));
            Assert.AreEqual(0, _probe.Updates);
        }

        private ErosionDozerTimeline Cross()
        {
            Cell(Neighbour).EnsureFree(animate: false).OnMinesUpdated(2);
            var positions = new[] { First, Second, Mine };
            var opened = new[] { Spill, Mine, First, Second }
                .Select(p => new OpenedCell { Position = p, MinesAround = 3 }).ToArray();
            var updates = new List<OpenedCell>(opened) { new() { Position = Neighbour, MinesAround = 1 } };
            return new ErosionDozerTimeline(_board, _probe, new CardActionSnapshot.ErosionDozer
            {
                TargetPlayer = _player,
                TargetCells = positions,
                ExplodedCells = new[] { Mine },
                OpenedCells = opened,
                UpdatedFreeCells = updates
            });
        }

        private FakeCell Cell(Position position) => _board.Cell(position.x, position.y);
        private int Count(Position position) => ((ICellFreeState)Cell(position).State.Value).MinesAround.Value;

        private sealed class Probe : IBoardCellsAnimator
        {
            public Probe(FakeBoard board, Guid player)
            {
                _board = board;
                _player = player;
                var context = new FakeGameContext(new FakePlayer(player, board), new FakePlayer(Guid.NewGuid(), null));
                _animator = new BoardCellsAnimator(context, new SilentAudioPlayer());
            }

            private readonly FakeBoard _board;
            private readonly Guid _player;
            private readonly BoardCellsAnimator _animator;
            private readonly UniTaskCompletionSource _outline = new();
            private readonly List<Position> _explosions = new();

            public IReadOnlyList<Position> Selected { get; private set; }
            public IReadOnlyList<Position> Outlined { get; private set; }
            public IReadOnlyList<Position> Explosions => _explosions;
            public int Updates { get; private set; }

            public void Finish() => _outline.TrySetResult();

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                Assert.AreEqual(_player, targetPlayer);
                Assert.IsNull(Selected);
                Selected = positions;
                return UniTask.CompletedTask;
            }

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                Assert.AreEqual(_player, targetPlayer);
                Assert.IsNull(Outlined);
                Outlined = positions;
                return _outline.Task;
            }

            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type)
            {
                Assert.AreEqual(_player, targetPlayer);
                _explosions.Add(position);
                return _board.GetSyncedCell(targetPlayer, position).Explode(type);
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Updates++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position)
                => throw new NotSupportedException();

            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
        }
    }
}
