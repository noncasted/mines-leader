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
    public sealed class TrebuchetTests
    {
        private Lifetime _lifetime;
        private Probe _probe;
        private CardActionSnapshot.Trebuchet _payload;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _probe = new Probe();
            var cells = new[] { new Position(0, 3), new Position(1, 3), new Position(0, 4), new Position(2, 4) };
            _payload = new CardActionSnapshot.Trebuchet
            {
                TargetPlayer = Guid.NewGuid(),
                TakenCells = cells,
                TargetCells = cells,
                UpdatedFreeCells = new[] { new OpenedCell { Position = new Position(1, 4), MinesAround = 3 } }
            };
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [TestCase(2, 4)]
        [TestCase(3, 12)]
        public void Diamond_InnerCellsSinkTwoFramesBeforeEdge(int radius, int innerCount)
        {
            var cells = new List<Position>();
            for (var x = -radius; x < radius; x++)
            {
                for (var y = -radius; y < radius; y++)
                {
                    if (Math.Abs(x + 0.5f) + Math.Abs(y + 0.5f) <= radius)
                        cells.Add(new Position(x + 7, y + 9));
                }
            }

            var timeline = new TrebuchetTimeline(cells);
            Assert.AreEqual(new Vector2(6.5f, 8.5f), timeline.Center);
            var closed = new HashSet<int>();
            timeline.Advance(8, Close);
            Assert.IsEmpty(closed);
            timeline.Advance(9, Close);
            Assert.AreEqual(innerCount, closed.Count);
            timeline.Advance(11, Close);
            timeline.Advance(12, Close);
            Assert.AreEqual(cells.Count, closed.Count);

            void Close(int index) => Assert.IsTrue(closed.Add(index));
        }

        [Test]
        public void SingleTarget_SinksInFirstWave()
        {
            var timeline = new TrebuchetTimeline(new[] { new Position(0, 9) });
            Assert.AreEqual(new Vector2(0, 9), timeline.Center);
            Assert.AreEqual(0, timeline.SinkAge(0, 6));
            var closed = new List<int>();
            timeline.Advance(9, closed.Add);
            CollectionAssert.AreEqual(new[] { 0 }, closed);
        }

        [Test]
        public void ClippedFootprint_SkippedFramesCloseOnlyReportedCellsThenUpdateOnce()
        {
            var play = Start();
            Assert.IsEmpty(_probe.Closed);
            _probe.Land();
            play.GetAwaiter().GetResult();

            Assert.AreEqual(_payload.TargetPlayer, _probe.Player);
            var cells = _payload.TakenCells;
            CollectionAssert.AreEqual(new[] { cells[1], cells[0], cells[2], cells[3] }, _probe.Closed);
            Assert.AreSame(_payload.UpdatedFreeCells, _probe.Counts);
            Assert.AreEqual(1, _probe.Updates);
        }

        [Test]
        public void InterruptedPreview_LateLandingCannotMutateBoard()
        {
            var play = Start();
            _lifetime.Terminate();
            _probe.Land();
            Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
            Assert.IsEmpty(_probe.Closed);
            Assert.AreEqual(0, _probe.Updates);
        }

        [Test]
        public void CancelAfterClosing_NoCountUpdate()
        {
            _probe.AfterClose(() => _lifetime.Terminate());
            var play = Start();
            _probe.Land();
            Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
            Assert.AreEqual(_payload.TakenCells.Count, _probe.Closed.Count);
            Assert.AreEqual(0, _probe.Updates);
        }

        private UniTask Start() => new CardTrebuchetAction.Snapshot(_probe, _probe).Sync(_lifetime, _payload);

        private sealed class Probe : ITrebuchetAnimation, IBoardCellsAnimator
        {
            private readonly UniTaskCompletionSource _landing = new();
            private readonly List<Position> _closed = new();

            public Guid Player { get; private set; }
            public IReadOnlyList<Position> Closed => _closed;
            public IReadOnlyList<OpenedCell> Counts { get; private set; }
            public int Updates { get; private set; }
            private Action _onClosed;

            public void AfterClose(Action action) => _onClosed = action;

            public void Land() => _landing.TrySetResult();

            public async UniTask Play(
                IReadOnlyLifetime lifetime,
                CardActionSnapshot.Trebuchet payload,
                Action<int> close,
                Func<UniTask> updateCounts)
            {
                var timeline = new TrebuchetTimeline(payload.TakenCells);
                await _landing.Task;
                timeline.Advance(TrebuchetTimeline.CountStart, close);
                _onClosed?.Invoke();
                await updateCounts();
            }

            public void EnsureTaken(Guid targetPlayer, Position position)
            {
                Assert.AreEqual(0, Updates);
                Player = targetPlayer;
                _closed.Add(position);
            }

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Assert.AreEqual(Player, targetPlayer);
                Counts = cells;
                Updates++;
                return UniTask.CompletedTask;
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
                => throw new NotSupportedException();

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
                => throw new NotSupportedException();

            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type)
                => throw new NotSupportedException();

            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position)
                => throw new NotSupportedException();

            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
        }
    }
}
