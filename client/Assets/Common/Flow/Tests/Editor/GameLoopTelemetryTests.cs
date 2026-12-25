using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using Flow.Loop;
using GamePlay.Loop;
using Global.Cameras;
using Global.Telemetry;
using Global.UI;
using Internal;
using Menu.Common;
using Meta;
using NUnit.Framework;
using Shared;
using UnityEngine;

namespace Flow.Tests
{
    // Every part of the game loop writes into its own session of the telemetry, opened before its scope is loaded; the first
    // menu session waits for the authorization of the meta socket.
    public class GameLoopTelemetryTests
    {
        private readonly List<string> _events = new();

        [SetUp]
        public void SetUp()
        {
            _events.Clear();
        }

        [Test]
        public void TheFirstMenuSessionOpensOnTheAuthorization()
        {
            var meta = new FakeMetaState();

            CreateLoop(meta, new FakeMenuLoader(_events)).Start(new Lifetime());

            Assert.That(_events, Is.EqualTo(new[] { "load menu" }));

            meta.SetAuthorized();

            Assert.That(_events, Is.EqualTo(new[] { "load menu", "session menu" }));
        }

        [Test]
        public void EveryPartOpensItsSessionBeforeItsLoad()
        {
            var meta = new FakeMetaState();
            meta.SetAuthorized();

            CreateLoop(meta, new FakeMenuLoader(_events, Match())).Start(new Lifetime());

            Assert.That(_events, Is.EqualTo(new[]
            {
                "session menu", "load menu",
                "session match", "load match",
                // The rematch.
                "session match", "load match",
                "session menu", "load menu"
            }));
        }

        [Test]
        public void TutorialCanBeRepeatedBeforeStartingAMatch()
        {
            var meta = new FakeMetaState();
            meta.SetAuthorized();
            var menu = new FakeMenuLoader(_events, new GameLoadData.Tutorial(), new GameLoadData.Tutorial(), Match());

            CreateLoop(meta, menu).Start(new Lifetime());

            Assert.That(_events, Is.EqualTo(new[]
            {
                "session menu", "load menu",
                "session tutorial", "load tutorial",
                "session menu", "load menu",
                "session tutorial", "load tutorial",
                "session menu", "load menu",
                "session match", "load match",
                "session match", "load match",
                "session menu", "load menu"
            }));
        }

        private static GameLoadData.Match Match()
        {
            return new GameLoadData.Match(new SharedMatchmaking.MatchResult { Type = GameMatchType.LastManStandingTurnBased });
        }

        private GameLoop CreateLoop(IMetaState meta, IMenuLoader menuLoader)
        {
            return new GameLoop(
                menuLoader,
                new FakeGamePlayLoader(_events),
                new FakeLoadingScreen(),
                new FakeGlobalCamera(),
                meta,
                new FakeTelemetry(_events));
        }

        private class FakeTelemetry : IClientTelemetry
        {
            public FakeTelemetry(List<string> events)
            {
                _events = events;
            }

            private readonly List<string> _events;

            public void StartSession(IReadOnlyLifetime lifetime, params string[] tags)
            {
                _events.Add("session " + string.Join(",", tags));
            }

            public void Mark(string name) => throw new InvalidOperationException();
            public void AddCollector(IReadOnlyLifetime lifetime, ITelemetryCollector collector) => throw new InvalidOperationException();
            public void SendStartupTrace() => throw new InvalidOperationException();
        }

        private class FakeMenuLoader : IMenuLoader
        {
            public FakeMenuLoader(List<string> events, params GameLoadData[] choices)
            {
                _events = events;
                _choices = new Queue<GameLoadData>(choices);
            }

            private readonly List<string> _events;
            private readonly Queue<GameLoadData> _choices;

            public UniTask<GameLoadData> Load()
            {
                _events.Add("load menu");

                if (_choices.Count > 0)
                    return UniTask.FromResult(_choices.Dequeue());

                return new UniTaskCompletionSource<GameLoadData>().Task;
            }
        }

        // The first match ends with a rematch, the next one with the exit to the menu.
        private class FakeGamePlayLoader : IGamePlayLoader
        {
            public FakeGamePlayLoader(List<string> events)
            {
                _events = events;
            }

            private readonly List<string> _events;
            private int _loads;

            public UniTask LoadTutorial()
            {
                _events.Add("load tutorial");
                return UniTask.CompletedTask;
            }

            public UniTask<IGameEndTransition> LoadMatch(SharedMatchmaking.MatchResult session)
            {
                _events.Add("load match");
                _loads++;

                if (_loads == 1)
                {
                    var rematch = new GameEndTransition.Rematch(new SessionData
                    {
                        ServerUrl = "url",
                        SessionId = Guid.NewGuid(),
                        Ticket = "ticket"
                    });
                    return UniTask.FromResult<IGameEndTransition>(rematch);
                }

                return UniTask.FromResult<IGameEndTransition>(new GameEndTransition.Exit());
            }
        }

        private class FakeLoadingScreen : ILoadingScreen
        {
            public UniTask Show() => UniTask.CompletedTask;
            public void ShowInstantly() => throw new InvalidOperationException();
            public void Hide() => throw new InvalidOperationException();
            public UniTask WaitHidden(IReadOnlyLifetime lifetime) => throw new InvalidOperationException();
        }

        private class FakeGlobalCamera : IGlobalCamera
        {
            public Camera Camera => throw new InvalidOperationException();

            public void Enable()
            {
            }

            public void Disable() => throw new InvalidOperationException();
        }

        private class FakeMetaState : IMetaState
        {
            private readonly ViewableProperty<bool> _isAuthorized = new(false);

            public IViewableProperty<bool> IsAuthorized => _isAuthorized;
            public IViewableProperty<bool> IsProjectionsReceived => throw new InvalidOperationException();
            public IViewableProperty<bool> IsRegistriesLoaded => throw new InvalidOperationException();
            public IViewableProperty<bool> IsReady => throw new InvalidOperationException();

            public void SetAuthorized() => _isAuthorized.Set(true);
            public void SetRegistriesLoaded() => throw new InvalidOperationException();
        }
    }
}
