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
    public sealed class ThermalVisionTests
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
            _probe = new Probe(_player);
        }

        [TearDown]
        public void TearDown() => _lifetime.Terminate();

        [Test]
        public void ThermalScan_AppliesMineHighlightsTopToBottom()
        {
            var top = new Position(4, 6);
            var mid = new Position(5, 4);
            var bot = new Position(4, 2);
            var effectId = Guid.NewGuid();

            var payload = new CardActionSnapshot.ThermalVision
            {
                TargetPlayer = _player,
                EffectId = effectId,
                TargetCells = new[] { bot, top, mid },
                AffectedCells = new[] { bot, top, mid },
                HighlightedMines = new List<Position> { bot, top, mid }
            };

            var timeline = new ThermalVisionTimeline(_board, _probe, payload);
            CollectionAssert.AreEqual(new[] { top, mid, bot }, timeline.Mines.Select(m => m.Position));
            Assert.Greater(timeline.Mines[1].TriggerFrame, timeline.Mines[0].TriggerFrame);
            Assert.Greater(timeline.Mines[2].TriggerFrame, timeline.Mines[1].TriggerFrame);

            timeline.Advance(_lifetime, timeline.Mines[0].TriggerFrame);
            CollectionAssert.AreEqual(new[] { top }, _probe.Applied);

            timeline.Finish(_lifetime);
            CollectionAssert.AreEqual(new[] { top, mid, bot }, _probe.Applied);
        }

        [Test]
        public void NoMinesInZone_StillPlaysScanSweepWithoutApplyingEffects()
        {
            var payload = new CardActionSnapshot.ThermalVision
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new[] { new Position(4, 4), new Position(5, 4) },
                AffectedCells = Array.Empty<Position>(),
                HighlightedMines = new List<Position>()
            };

            var timeline = new ThermalVisionTimeline(_board, _probe, payload);
            Assert.Greater(timeline.End, 0);
            Assert.AreEqual(0, timeline.Mines.Count);

            timeline.Finish(_lifetime);
            Assert.AreEqual(0, _probe.Applied.Count);
        }

        [Test]
        public void CancelMidScan_StopsRemainingHighlights()
        {
            var top = new Position(4, 6);
            var bot = new Position(4, 2);
            var payload = new CardActionSnapshot.ThermalVision
            {
                TargetPlayer = _player,
                EffectId = Guid.NewGuid(),
                TargetCells = new[] { top, bot },
                AffectedCells = new[] { top, bot },
                HighlightedMines = new List<Position> { top, bot }
            };

            var timeline = new ThermalVisionTimeline(_board, _probe, payload);
            timeline.Advance(_lifetime, timeline.Mines[0].TriggerFrame);
            CollectionAssert.AreEqual(new[] { top }, _probe.Applied);

            _lifetime.Terminate();
            Assert.Throws<OperationCanceledException>(() => timeline.Finish(_lifetime));
            CollectionAssert.AreEqual(new[] { top }, _probe.Applied);
        }

        private sealed class Probe : IBoardCellsAnimator
        {
            public Probe(Guid player) => _player = player;

            private readonly Guid _player;
            private readonly List<Position> _applied = new();

            public IReadOnlyList<Position> Applied => _applied;

            public void AddEffect(Guid effectId, CellEffectType type, Guid targetPlayer, Position position)
            {
                Assert.AreEqual(_player, targetPlayer);
                Assert.AreEqual(CellEffectType.MineHighlight, type);
                _applied.Add(position);
            }

            public UniTask PlayTargetAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => UniTask.CompletedTask;
            public UniTask PlayActionAnimation(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<Position> positions) => throw new NotSupportedException();
            public UniTask OpenCells(IReadOnlyLifetime lifetime, Guid targetPlayer, IReadOnlyList<OpenedCell> cells) => throw new NotSupportedException();
            public void FlagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void UnflagCell(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public void EnsureTaken(Guid targetPlayer, Position position) => throw new NotSupportedException();
            public UniTask ExplodeCell(Guid targetPlayer, Position position, CellExplosionType type) => throw new NotSupportedException();
        }
    }
}
