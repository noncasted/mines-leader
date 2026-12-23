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
    public sealed class OpponentFlagReshuffleTests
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
        public void DustTwister_UnflagsFirst_ThenFlagsNewPositions_ThenUpdatesFreeCells()
        {
            var oldFlag = new Position(3, 4);
            var newFlag = new Position(5, 4);

            var payload = new CardActionSnapshot.OpponentFlagReshuffle
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { oldFlag, newFlag },
                UnflaggedCells = new List<Position> { oldFlag },
                FlaggedCells = new List<Position> { newFlag },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new OpponentFlagReshuffleTimeline(_board, _probe, payload);

            timeline.Advance(_lifetime, OpponentFlagReshuffleTimeline.UnflagFrame);
            CollectionAssert.AreEqual(new[] { oldFlag }, _probe.Unflagged);
            Assert.AreEqual(0, _probe.Flagged.Count);

            timeline.Advance(_lifetime, OpponentFlagReshuffleTimeline.FlagFrame);
            CollectionAssert.AreEqual(new[] { newFlag }, _probe.Flagged);

            timeline.Finish(_lifetime).GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.Updates);
        }

        [Test]
        public void CancelAfterUnflag_StopsFlagPlacement()
        {
            var oldFlag = new Position(3, 4);
            var newFlag = new Position(5, 4);
            var payload = new CardActionSnapshot.OpponentFlagReshuffle
            {
                TargetPlayer = _player,
                TargetCells = new List<Position> { oldFlag, newFlag },
                UnflaggedCells = new List<Position> { oldFlag },
                FlaggedCells = new List<Position> { newFlag },
                UpdatedFreeCells = new List<OpenedCell>()
            };

            var timeline = new OpponentFlagReshuffleTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, OpponentFlagReshuffleTimeline.UnflagFrame);
            _lifetime.Terminate();

            Assert.Throws<OperationCanceledException>(() => timeline.Advance(_lifetime, OpponentFlagReshuffleTimeline.FlagFrame));
            Assert.AreEqual(0, _probe.Flagged.Count);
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
            private readonly List<Position> _flagged = new();

            public IReadOnlyList<Position> Unflagged => _unflagged;
            public IReadOnlyList<Position> Flagged => _flagged;
            public int Updates { get; private set; }

            public void UnflagCell(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _unflagged.Add(position);
            }

            public void FlagCell(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                _flagged.Add(position);
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Updates++;
                return _animator.OpenCells(lifetime, targetPlayer, cells);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
