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
    public sealed class MineClusterTests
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
        public void ClusterMortar_ClosesCenterFirst_ThenArmsOutwardByRing()
        {
            var center = new Position(4, 4);
            var arm1 = new Position(5, 4);
            var arm2 = new Position(6, 4);
            var up1 = new Position(4, 5);

            var payload = new CardActionSnapshot.MineCluster
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { arm2, up1, center, arm1 },
                TakenCells = new List<Position> { arm2, up1, center, arm1 },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new MineClusterTimeline(_board, _probe, payload);
            Assert.AreEqual(center, timeline.CenterGrid);
            Assert.AreEqual(center, timeline.Targets[0].Position);
            Assert.AreEqual(arm2, timeline.Targets.Last().Position);

            timeline.Advance(_lifetime, MineClusterTimeline.ShellImpactFrame);
            CollectionAssert.AreEqual(new[] { center }, _probe.Taken);

            timeline.Advance(_lifetime, MineClusterTimeline.ShellImpactFrame + MineClusterTimeline.FramesPerRing);
            Assert.AreEqual(3, _probe.Taken.Count);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(4, _probe.Taken.Count);
            Assert.AreEqual(1, _probe.Updates);
        }

        [Test]
        public void MissingCenter_StillResolvesCenterAndClosesArmCells()
        {
            var left = new Position(3, 4);
            var right = new Position(5, 4);
            var up = new Position(4, 5);
            var down = new Position(4, 3);

            var payload = new CardActionSnapshot.MineCluster
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { left, right, up, down },
                TakenCells = new List<Position> { left, right, up, down },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new MineClusterTimeline(_board, _probe, payload);
            Assert.AreEqual(new Position(4, 4), timeline.CenterGrid);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(4, _probe.Taken.Count);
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
            private readonly List<Position> _taken = new();

            public IReadOnlyList<Position> Taken => _taken;
            public int Updates { get; private set; }

            public void EnsureTaken(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _taken.Add(position);
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Updates++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
