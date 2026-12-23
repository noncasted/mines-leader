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
    public sealed class SonarTests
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
        public void RadarSweep_FlagsMinesInClockwiseOrderFromNorth_ThenUpdatesNeighbourCounts()
        {
            // Center of bbox is (5, 5):
            //   east  (7, 5) -> 90 deg (3 o'clock)
            //   south (5, 3) -> 180 deg (6 o'clock)
            //   nw    (3, 7) -> 315 deg (~10:30)
            var east = new Position(7, 5);
            var south = new Position(5, 3);
            var northWest = new Position(3, 7);
            var neighbour = new Position(6, 5);
            Cell(neighbour).EnsureFree(animate: false).OnMinesUpdated(2);

            var payload = new CardActionSnapshot.Sonar
            {
                TargetPlayer = _player,
                TargetCells = new[] { northWest, south, east },
                FlaggedCells = new[] { northWest, south, east },
                UpdatedFreeCells = new[] { new OpenedCell { Position = neighbour, MinesAround = 1 } }
            };

            var timeline = new SonarTimeline(_board, _probe, payload);
            CollectionAssert.AreEqual(new[] { east, south, northWest }, timeline.Mines.Select(m => m.Position));
            Assert.Greater(timeline.Mines[1].TriggerFrame, timeline.Mines[0].TriggerFrame);
            Assert.Greater(timeline.Mines[2].TriggerFrame, timeline.Mines[1].TriggerFrame);

            timeline.Advance(_lifetime, timeline.Mines[0].TriggerFrame);
            CollectionAssert.AreEqual(new[] { east }, _probe.Flagged);

            timeline.Advance(_lifetime, timeline.Mines[1].TriggerFrame);
            CollectionAssert.AreEqual(new[] { east, south }, _probe.Flagged);

            timeline.Advance(_lifetime, timeline.End);
            CollectionAssert.AreEqual(new[] { east, south, northWest }, _probe.Flagged);
            Assert.AreEqual(0, _probe.Updates);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.Updates);
            Assert.AreEqual(1, Count(neighbour));
            Assert.IsTrue(Cell(east).IsTaken());
            Assert.IsTrue(Cell(south).IsTaken());
            Assert.IsTrue(Cell(northWest).IsTaken());
        }

        [Test]
        public void SingleMine_CentersOnMineAndFlagsCleanly()
        {
            var mine = new Position(4, 4);
            var payload = new CardActionSnapshot.Sonar
            {
                TargetPlayer = _player,
                TargetCells = new[] { mine },
                FlaggedCells = new[] { mine },
                UpdatedFreeCells = Array.Empty<OpenedCell>()
            };

            var timeline = new SonarTimeline(_board, _probe, payload);
            Assert.AreEqual(Cell(mine).WorldPosition, timeline.CenterWorld);
            Assert.AreEqual(SonarTimeline.SweepStartFrame, timeline.Mines[0].TriggerFrame);
            Assert.GreaterOrEqual(timeline.RadarScale, 0.72f);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            CollectionAssert.AreEqual(new[] { mine }, _probe.Flagged);
        }

        [Test]
        public void CancelMidSweep_StopsRemainingFlagsAndCountUpdates()
        {
            var east = new Position(7, 5);
            var northWest = new Position(3, 7);
            var payload = new CardActionSnapshot.Sonar
            {
                TargetPlayer = _player,
                TargetCells = new[] { northWest, east },
                FlaggedCells = new[] { northWest, east },
                UpdatedFreeCells = Array.Empty<OpenedCell>()
            };

            var timeline = new SonarTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, timeline.Mines[0].TriggerFrame);
            CollectionAssert.AreEqual(new[] { east }, _probe.Flagged);

            _lifetime.Terminate();
            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, timeline.End));
            Assert.Throws<OperationCanceledException>(() => timeline.Finish(_lifetime).GetAwaiter().GetResult());
            CollectionAssert.AreEqual(new[] { east }, _probe.Flagged);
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
            private readonly List<Position> _flagged = new();

            public IReadOnlyList<Position> Flagged => _flagged;
            public int Updates { get; private set; }

            public void FlagCell(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _flagged.Add(position);
                _animator.FlagCell(targetPlayer, position);
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Updates++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
                => throw new NotSupportedException();
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
                => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
