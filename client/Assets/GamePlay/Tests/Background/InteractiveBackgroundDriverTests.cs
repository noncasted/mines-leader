using System;
using Global.Background;
using Internal;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.UI;
using Object = UnityEngine.Object;

namespace GamePlay.Tests
{
    public class InteractiveBackgroundDriverTests
    {
        private Lifetime _lifetime;
        private StubUpdater _updater;
        private InteractiveBackgroundDriver _driver;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _updater = new StubUpdater();
            _driver = new InteractiveBackgroundDriver(_updater);
        }

        [TearDown]
        public void TearDown()
        {
            _lifetime.Terminate();
        }

        [Test]
        public void Tick_AdvancesPrimaryAndSecondaryPhasesContinuouslyAcrossSpeedChanges()
        {
            _driver.SetPhaseSpeeds(1.0f, 2.0f);
            _driver.Tick(0.5f);

            Assert.AreEqual(0.5f, _driver.Phase, 1e-4f);
            Assert.AreEqual(1.0f, _driver.SecondaryPhase, 1e-4f);

            _driver.SetPhaseSpeeds(2.0f, 0.5f);
            _driver.Tick(0.5f);

            Assert.AreEqual(1.5f, _driver.Phase, 1e-4f);
            Assert.AreEqual(1.25f, _driver.SecondaryPhase, 1e-4f);
        }

        [Test]
        public void TriggerPulse_SupportsFourConcurrentPulsesAndReplacesOldestWhenFull()
        {
            _driver.TriggerPulse(new BackgroundPulse { OriginUv = new Vector2(0.1f, 0.1f), Color = Color.red, Radius = 1.0f, Duration = 1.0f });
            _driver.Tick(0.2f);
            _driver.TriggerPulse(new BackgroundPulse { OriginUv = new Vector2(0.2f, 0.2f), Color = Color.green, Radius = 1.0f, Duration = 1.0f });
            _driver.Tick(0.2f);
            _driver.TriggerPulse(new BackgroundPulse { OriginUv = new Vector2(0.3f, 0.3f), Color = Color.blue, Radius = 1.0f, Duration = 1.0f });
            _driver.Tick(0.2f);
            _driver.TriggerPulse(new BackgroundPulse { OriginUv = new Vector2(0.4f, 0.4f), Color = Color.yellow, Radius = 1.0f, Duration = 1.0f });

            Assert.AreEqual(4, _driver.Pulses.Count);
            Assert.IsTrue(_driver.Pulses[0].IsActive);
            Assert.IsTrue(_driver.Pulses[1].IsActive);
            Assert.IsTrue(_driver.Pulses[2].IsActive);
            Assert.IsTrue(_driver.Pulses[3].IsActive);

            // Slot 0 is oldest (progress 0.6); a 5th pulse replaces slot 0.
            _driver.TriggerPulse(new BackgroundPulse { OriginUv = new Vector2(0.9f, 0.9f), Color = Color.cyan, Radius = 1.2f, Duration = 0.5f });

            Assert.AreEqual(new Vector2(0.9f, 0.9f), _driver.Pulses[0].OriginUv);
            Assert.AreEqual(Color.cyan, _driver.Pulses[0].Color);
            Assert.AreEqual(0.001f, _driver.Pulses[0].Progress, 1e-4f);
        }

        [Test]
        public void TriggerPulse_AdvancesProgressAndDeactivatesAfterDuration()
        {
            _driver.TriggerPulse(new BackgroundPulse { OriginUv = new Vector2(0.5f, 0.5f), Color = Color.white, Radius = 1.0f, Duration = 0.5f });

            _driver.Tick(0.25f);
            Assert.IsTrue(_driver.Pulses[0].IsActive);
            Assert.AreEqual(0.501f, _driver.Pulses[0].Progress, 1e-4f);

            _driver.Tick(0.30f);
            Assert.IsFalse(_driver.Pulses[0].IsActive);
            Assert.AreEqual(0f, _driver.Pulses[0].Progress, 1e-4f);
        }

        [Test]
        public void Setup_ThrowsWhenTargetsEmpty()
        {
            Assert.Throws<InvalidOperationException>(() =>
                _driver.Setup(_lifetime, Array.Empty<Image>(), Shader.PropertyToID("_Color"), _ => { }));
        }

        [Test]
        public void Setup_ThrowsWhenMaterialLacksRequiredProperty()
        {
            var go = new GameObject("TestBgImage");

            try
            {
                var image = go.AddComponent<Image>();
                var missingId = Shader.PropertyToID("_NonExistentInteractiveBackgroundProperty");

                Assert.Throws<InvalidOperationException>(() =>
                    _driver.Setup(_lifetime, new[] { image }, missingId, _ => { }));
            }
            finally
            {
                Object.DestroyImmediate(go);
            }
        }

        private sealed class StubUpdater : IUpdater
        {
            private readonly ViewableProperty<float> _speed = new(1f);

            public IViewableProperty<float> Speed => _speed;

            public void SetSpeed(float speed) => _speed.Set(speed);
            public void Pause() { }
            public void Continue() { }
            public void Add(IReadOnlyLifetime l, IUpdatable u) { }
            public void Add(IReadOnlyLifetime l, IPreUpdatable updatable) { }
            public void Add(IReadOnlyLifetime l, IPreFixedUpdatable u) { }
            public void Add(IReadOnlyLifetime l, IFixedUpdatable u) { }
            public void Add(IReadOnlyLifetime l, IPostFixedUpdatable updatable) { }
            public void Add(IReadOnlyLifetime l, IGizmosUpdatable updatable) { }
            public void Add(IReadOnlyLifetime l, IPostUpdatable updatable) { }
            public void Add(IReadOnlyLifetime l, ILateUpdatable updatable) { }
        }
    }
}
