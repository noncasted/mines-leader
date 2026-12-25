using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Boards;
using GamePlay.Cards;
using Internal;
using NUnit.Framework;
using Shared;

namespace GamePlay.Tests
{
    public sealed class ZipZapPlaybackTests
    {
        private Lifetime _lifetime;
        private Probe _probe;
        private CardActionSnapshot.ZipZap _payload;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _probe = new Probe();
            var targets = new[] { new Position(4, 2), new Position(2, 1), new Position(3, 2) };
            var direct = Array.ConvertAll(targets, position => new OpenedCell { Position = position });
            _payload = new CardActionSnapshot.ZipZap
            {
                TargetPlayer = Guid.NewGuid(),
                TargetCells = targets,
                OpenedCells = direct,
                UpdatedFreeCells = direct
            };
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [TestCase(1)]
        [TestCase(3)]
        [TestCase(6)]
        public void SkippedFrames_EachContactOnceAndOneSharedDischarge(int count)
        {
            var timeline = new ZipZapTimeline(count, 7, 7, _probe);
            timeline.Advance(6);
            Assert.AreEqual(0, _probe.Impacts);
            timeline.Advance(7);
            Assert.AreEqual(1, _probe.Impacts);
            timeline.Advance(7 * count + 3);
            Assert.AreEqual(count, _probe.Impacts);
            Assert.AreEqual(0, _probe.Discharges);
            timeline.Advance(7 * count + 4);
            timeline.Advance(7 * count + 11);
            Assert.AreEqual(count, _probe.Impacts);
            Assert.AreEqual(1, _probe.Discharges);
        }

        [Test]
        public void RouteInSnapshotOrder_ThenSingleUpdate()
        {
            var play = Start();
            Assert.AreEqual(_payload.TargetPlayer, _probe.Player);
            CollectionAssert.AreEqual(_payload.TargetCells, _probe.Route);
            Assert.AreEqual(0, _probe.Opens);

            _probe.Finish();
            play.GetAwaiter().GetResult();

            Assert.AreEqual(1, _probe.Opens);
            Assert.AreEqual(0, _probe.Waves);
            Assert.AreSame(_payload.UpdatedFreeCells, _probe.Opened);
        }

        [TestCase(false)]
        [TestCase(true)]
        public void AfterDischarge_OutlineOnlyNewCellsBeforeOpening(bool cancelDuringOutline)
        {
            var first = new OpenedCell { Position = new Position(4, 1) };
            var second = new OpenedCell { Position = new Position(3, 1) };
            var neighbour = new OpenedCell { Position = new Position(2, 2), MinesAround = 2 };
            var direct = _payload.OpenedCells;
            _payload = new CardActionSnapshot.ZipZap
            {
                TargetPlayer = _payload.TargetPlayer,
                TargetCells = _payload.TargetCells,
                OpenedCells = new[] { first, direct[0], second, direct[1], first, direct[2] },
                UpdatedFreeCells = new[] { direct[0], direct[1], direct[2], first, second, neighbour }
            };

            var play = Start();
            Assert.AreEqual(0, _probe.Waves);
            _probe.Finish();
            Assert.AreEqual(1, _probe.Waves);
            CollectionAssert.AreEqual(new[] { first.Position, second.Position }, _probe.Cascade);
            Assert.AreEqual(0, _probe.Opens);

            if (cancelDuringOutline)
                _lifetime.Terminate();

            _probe.FinishWave();
            if (cancelDuringOutline)
            {
                Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
                Assert.AreEqual(0, _probe.Opens);
                return;
            }

            play.GetAwaiter().GetResult();
            Assert.AreEqual(1, _probe.Opens);
            Assert.AreSame(_payload.UpdatedFreeCells, _probe.Opened);
        }

        [Test]
        public void CancelBeforeDischarge_NoUpdateEvenIfAnimationCompletes()
        {
            var play = Start();
            _lifetime.Terminate();
            _probe.Finish();

            Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
            Assert.AreEqual(0, _probe.Opens);
        }

        [Test]
        public void CancelBeforeUse_NoAnimation()
        {
            _lifetime.Terminate();
            Assert.Throws<OperationCanceledException>(() => Start().GetAwaiter().GetResult());
            Assert.IsNull(_probe.Route);
            Assert.AreEqual(0, _probe.Opens);
        }

        private UniTask Start() => new CardZipZapAction.Snapshot(_probe, _probe).Sync(_lifetime, _payload);

        private sealed class Probe : IZipZapAnimation, IZipZapFeedback, IBoardCellsAnimator
        {
            private readonly UniTaskCompletionSource _end = new();
            private readonly UniTaskCompletionSource _wave = new();

            public Guid Player { get; private set; }
            public IReadOnlyList<Position> Route { get; private set; }
            public IReadOnlyList<Position> Cascade { get; private set; }
            public int Waves { get; private set; }
            public IReadOnlyList<OpenedCell> Opened { get; private set; }
            public int Opens { get; private set; }
            public int Impacts { get; private set; }
            public int Discharges { get; private set; }

            public UniTask Play(IReadOnlyLifetime lifetime, Guid player, IReadOnlyList<Position> targets)
            {
                Player = player;
                Route = targets;
                return _end.Task;
            }

            public void Finish() => _end.TrySetResult();
            public void FinishWave() => _wave.TrySetResult();
            public void Impact() => Impacts++;
            public void Discharge() => Discharges++;

            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells)
            {
                Assert.AreEqual(Player, targetPlayer);
                Opens++;
                Opened = cells;
                return UniTask.CompletedTask;
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
                => throw new NotSupportedException();

            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions)
            {
                Assert.AreEqual(Player, targetPlayer);
                Waves++;
                Cascade = positions;
                return _wave.Task;
            }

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
