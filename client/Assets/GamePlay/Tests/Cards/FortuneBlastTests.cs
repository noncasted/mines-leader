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
    public sealed class FortuneBlastTests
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
        public void JackpotCoins_ClosesCellsOnImpact_ThenUpdatesFreeCells()
        {
            var c1 = new Position(4, 4);
            var c2 = new Position(5, 4);
            var c3 = new Position(4, 5);

            var payload = new CardActionSnapshot.FortuneBlast
            {
                TargetPlayer = _player,
                ActualSize = 2,
                TargetCells = new List<Position> { c1, c2, c3 },
                TakenCells = new List<Position> { c1, c2, c3 },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new FortuneBlastTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, FortuneBlastTimeline.FallFrames - 1);
            Assert.AreEqual(0, _probe.Taken.Count);

            timeline.Advance(_lifetime, timeline.Drops[0].ImpactFrame);
            Assert.GreaterOrEqual(_probe.Taken.Count, 1);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(3, _probe.Taken.Count);
            Assert.AreEqual(1, _probe.Updates);
        }

        [Test]
        public void CancelMidDrop_StopsRemainingClosures()
        {
            var c1 = new Position(4, 4);
            var c2 = new Position(5, 4);

            var payload = new CardActionSnapshot.FortuneBlast
            {
                TargetPlayer = _player,
                ActualSize = 2,
                TargetCells = new List<Position> { c1, c2 },
                TakenCells = new List<Position> { c1, c2 },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new FortuneBlastTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, timeline.Drops[0].ImpactFrame);
            _lifetime.Terminate();

            Assert.Throws<OperationCanceledException>(() => timeline.Finish(_lifetime).GetAwaiter().GetResult());
            Assert.AreEqual(1, _probe.Taken.Count);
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
