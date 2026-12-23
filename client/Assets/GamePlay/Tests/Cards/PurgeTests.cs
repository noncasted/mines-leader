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
    public sealed class PurgeTests
    {
        private Lifetime _lifetime;
        private FakeBoard _board;
        private BoardCellsAnimator _animator;
        private Probe _probe;
        private Guid _player;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _player = Guid.NewGuid();
            _board = FakeBoard.Match(Vector2.zero);
            var context = new FakeGameContext(new FakePlayer(_player, _board), new FakePlayer(Guid.NewGuid(), null));
            _animator = new BoardCellsAnimator(context, new SilentAudioPlayer());
            _probe = new Probe();
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [Test]
        public void EmeraldCleanse_CollectsOnlyAffectedCellsAndOrdersOutward()
        {
            var center = new Position(4, 4);
            var far = new Position(6, 4);
            var effectId = Guid.NewGuid();
            _animator.AddEffect(effectId, CellEffectType.Smoke, _player, center);
            _animator.AddEffect(effectId, CellEffectType.Frost, _player, far);

            var payload = new CardActionSnapshot.Purge { TargetPlayer = _player };
            var timeline = new PurgeTimeline(_board, _probe, payload);

            Assert.AreEqual(2, timeline.Positions.Count);
            Assert.AreEqual(2, timeline.Cells.Count);
            Assert.Greater(timeline.End, 0);

            timeline.Select(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(2, _probe.SelectedCount);
        }

        [Test]
        public void NoActiveEffects_StillPlaysCleansePulseOverBoardCenter()
        {
            var payload = new CardActionSnapshot.Purge { TargetPlayer = _player };
            var timeline = new PurgeTimeline(_board, _probe, payload);

            Assert.AreEqual(0, timeline.Positions.Count);
            Assert.Greater(timeline.End, 0);
        }

        private sealed class Probe : IBoardCellsAnimator
        {
            public int SelectedCount { get; private set; }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                SelectedCount = positions.Count;
                return UniTask.CompletedTask;
            }

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells) => throw new NotSupportedException();
            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
