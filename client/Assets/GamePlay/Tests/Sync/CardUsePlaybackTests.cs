using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Cards;
using GamePlay.Services;
using Internal;
using NUnit.Framework;
using Shared;
using UnityEngine;

namespace GamePlay.Tests
{
    public class CardUsePlaybackTests
    {
        private Lifetime _match;
        private Lifetime _card;
        private CardTable _table;
        private PlaybackProbe _probe;

        [SetUp]
        public void SetUp()
        {
            _match = new Lifetime();
            // The match can end before the card is disposed.
            _card = new Lifetime();
            _table = new CardTable();
            _probe = new PlaybackProbe();
        }

        [TearDown]
        public void TearDown()
        {
            _match.Terminate();
            _card.Terminate();
        }

        [Test]
        public void Remote_RevealBeforeFlight_OneActionThenTable()
        {
            var play = StartRemote();
            CollectionAssert.AreEqual(new[] { "reveal", "flight" }, _probe.Events);

            _probe.Flight.TrySetResult();
            CollectionAssert.AreEqual(new[] { "reveal", "flight", "action" }, _probe.Events);
            Assert.IsEmpty(_table.Entries);

            _probe.Action.TrySetResult();
            play.GetAwaiter().GetResult();

            Assert.AreEqual(1, _table.Entries.Count);
            CollectionAssert.AreEqual(new[] { "reveal", "flight", "action", "dropped" }, _probe.Events);
        }

        [Test]
        public void Local_InterruptedFlight_StillPlaysConfirmedActionOnce()
        {
            var card = new LocalCard(Guid.NewGuid(), CardType.ManaSurge, _card, null, null, _probe, null,
                _probe, null, null, null, new FakeLog<LocalCard>());
            var play = Start(card);

            _probe.Flight.TrySetCanceled();
            _probe.Action.TrySetResult();
            play.GetAwaiter().GetResult();

            Assert.AreSame(card, _table.Entries[0]);
            CollectionAssert.AreEqual(new[] { "flight", "action", "dropped" }, _probe.Events);
        }

        [Test]
        public void MatchEndsDuringFlight_NoActionOrTable()
        {
            var play = StartRemote();

            _match.Terminate();
            _probe.Flight.TrySetCanceled();

            Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
            Assert.IsEmpty(_table.Entries);
            CollectionAssert.AreEqual(new[] { "reveal", "flight" }, _probe.Events);
        }

        [Test]
        public void MatchEndsDuringAction_NoTableEvenIfActionCompletes()
        {
            var play = StartRemote();
            _probe.Flight.TrySetResult();

            _match.Terminate();
            _probe.Action.TrySetResult();

            Assert.Throws<OperationCanceledException>(() => play.GetAwaiter().GetResult());
            Assert.IsEmpty(_table.Entries);
            CollectionAssert.AreEqual(new[] { "reveal", "flight", "action" }, _probe.Events);
        }

        private UniTask StartRemote()
        {
            var card = new RemoteCard(Guid.NewGuid(), null, _card, CardType.ManaSurge, null, null, _probe,
                null, _probe, null, _probe, new FakeLog<RemoteCard>());
            return Start(card);
        }

        private UniTask Start(ICard card)
        {
            var record = new PlayerSnapshotRecord.CardUse
            {
                CardId = card.Id,
                Data = new CardActionSnapshot.ManaSurge()
            };

            return CardUsePlayback.Play(_match, record, card, _table, _probe);
        }

        private sealed class PlaybackProbe : ICardRevealView, ICardLocalDrop, ICardRemoteDrop, ICardActionSyncDispatcher, ICardDropped
        {
            private readonly List<string> _events = new();

            public IReadOnlyList<string> Events => _events;
            public UniTaskCompletionSource Flight { get; } = new();
            public UniTaskCompletionSource Action { get; } = new();

            public void Reveal() => _events.Add("reveal");

            public UniTask Enter(Vector2? dropPosition)
            {
                _events.Add("flight");
                return Flight.Task;
            }

            public UniTask Dispatch(IReadOnlyLifetime lifetime, ICardActionData data)
            {
                _events.Add("action");
                return Action.Task;
            }

            public UniTask Enter(IReadOnlyLifetime lifetime)
            {
                _events.Add("dropped");
                return UniTask.CompletedTask;
            }
        }
    }
}
