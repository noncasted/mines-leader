using System;
using System.Collections.Generic;
using GamePlay.Background;
using GamePlay.Boards;
using GamePlay.Loop;
using GamePlay.Players;
using GamePlay.Services;
using Internal;
using NUnit.Framework;
using UnityEngine;
using Object = UnityEngine.Object;

namespace GamePlay.Tests
{
    public class GameBackgroundReactionsTests
    {
        private Lifetime _lifetime;
        private FakeBoard _selfBoard;
        private FakeBoard _opponentBoard;
        private PlayerHealth _selfHealth;
        private PlayerHealth _opponentHealth;
        private FakePlayer _self;
        private FakePlayer _opponent;
        private FakeGameContext _context;
        private RecordingBackground _background;
        private GameObject _cameraObject;
        private StubGameCamera _camera;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _selfBoard = FakeBoard.Match(new Vector2(6f, 0f));
            _opponentBoard = FakeBoard.Match(new Vector2(-6f, 0f));
            _selfHealth = new PlayerHealth();
            _opponentHealth = new PlayerHealth();
            _self = new FakePlayer(Guid.NewGuid(), _selfBoard, _selfHealth);
            _opponent = new FakePlayer(Guid.NewGuid(), _opponentBoard, _opponentHealth);
            _context = new FakeGameContext(_self, _opponent);
            _background = new RecordingBackground();

            _cameraObject = new GameObject("TestGameCamera");
            var unityCamera = _cameraObject.AddComponent<Camera>();
            unityCamera.orthographic = true;
            unityCamera.orthographicSize = 12f;
            unityCamera.transform.position = new Vector3(0f, 0f, -10f);
            _camera = new StubGameCamera(unityCamera);
        }

        [TearDown]
        public void TearDown()
        {
            _lifetime.Terminate();
            Object.DestroyImmediate(_cameraObject);
        }

        [Test]
        public void TurnReaction_MapsSelfOpponentNullAndMatchCompletion()
        {
            var reaction = new GameBackgroundTurnReaction(_background, _context);

            reaction.OnRoundChanged(_lifetime, _self);
            reaction.OnRoundChanged(_lifetime, _opponent);
            reaction.OnRoundChanged(_lifetime, null);
            reaction.OnRoundChanged(_lifetime, _self);
            reaction.OnMatchCompleted(_lifetime, MatchCompletedData.WithoutResults(MatchResultType.Win));

            CollectionAssert.AreEqual(
                new[]
                {
                    GameBackgroundSide.Self,
                    GameBackgroundSide.Opponent,
                    GameBackgroundSide.None,
                    GameBackgroundSide.Self,
                    GameBackgroundSide.None
                },
                _background.Turns);
        }

        [Test]
        public void TutorialTurnReaction_HighlightsSelfOnLocalPlayer()
        {
            var reaction = new TutorialBackgroundTurnReaction(_background);

            reaction.OnLocalPlayer(_lifetime, _self);

            CollectionAssert.AreEqual(new[] { GameBackgroundSide.Self }, _background.Turns);
        }

        [Test]
        public void HealthReaction_TriggersOnlyOnDecrease_IgnoresInitialSyncAndHeal()
        {
            var reaction = new GameBackgroundHealthReaction(_background);
            reaction.OnLocalPlayer(_lifetime, _self);
            reaction.OnRemotePlayer(_lifetime, _opponent);

            // Initial sync must not flash damage.
            _selfHealth.Set(3, 3, 3);
            _opponentHealth.Set(3, 3, 3);
            Assert.IsEmpty(_background.Damages);

            // HP drop triggers damage on the matching side.
            _selfHealth.Set(2, 3, 3);
            _opponentHealth.Set(2, 3, 3);

            // Heal (e.g. Medic) must not trigger damage.
            _selfHealth.Set(3, 3, 3);

            // Dropping to 0 still triggers damage.
            _opponentHealth.Set(0, 3, 3);

            CollectionAssert.AreEqual(
                new[]
                {
                    GameBackgroundSide.Self,
                    GameBackgroundSide.Opponent,
                    GameBackgroundSide.Opponent
                },
                _background.Damages);
        }

        [Test]
        public void ExplosionReaction_ForwardsMineAndZipZapWithViewportPosition()
        {
            var reaction = new GameBackgroundExplosionReaction(_background, _camera);
            reaction.OnLocalPlayer(_lifetime, _self);
            reaction.OnRemotePlayer(_lifetime, _opponent);

            var selfCell = _selfBoard.Cell(8, 8);
            var opponentCell = _opponentBoard.Cell(4, 4);

            selfCell.Explode(CellExplosionType.Mine);
            opponentCell.Explode(CellExplosionType.ZipZap);

            Assert.AreEqual(2, _background.Explosions.Count);

            var first = _background.Explosions[0];
            Assert.AreEqual(GameBackgroundSide.Self, first.Side);
            Assert.AreEqual(CellExplosionType.Mine, first.Type);
            Assert.Greater(first.Uv.x, 0.5f);

            var second = _background.Explosions[1];
            Assert.AreEqual(GameBackgroundSide.Opponent, second.Side);
            Assert.AreEqual(CellExplosionType.ZipZap, second.Type);
            Assert.Less(second.Uv.x, 0.5f);
        }

        private sealed class RecordingBackground : IGameBackground
        {
            public readonly List<GameBackgroundSide> Turns = new();
            public readonly List<GameBackgroundSide> Damages = new();
            public readonly List<(GameBackgroundSide Side, Vector2 Uv, CellExplosionType Type)> Explosions = new();

            public void SetActiveTurn(GameBackgroundSide side) => Turns.Add(side);
            public void TriggerDamage(GameBackgroundSide side) => Damages.Add(side);

            public void TriggerExplosion(GameBackgroundSide side, Vector2 screenUv, CellExplosionType type)
            {
                Explosions.Add((side, screenUv, type));
            }
        }

        private sealed class StubGameCamera : IGameCamera
        {
            public StubGameCamera(Camera camera)
            {
                Camera = camera;
            }

            public Camera Camera { get; }

            public void Enable() { }
            public void Shake(float time, float intensity) { }
        }
    }
}
