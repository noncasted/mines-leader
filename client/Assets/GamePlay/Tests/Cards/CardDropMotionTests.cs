using System;
using System.Collections.Generic;
using Cysharp.Threading.Tasks;
using GamePlay.Cards;
using GamePlay.UI;
using Internal;
using NUnit.Framework;
using UnityEngine;

namespace GamePlay.Tests
{
    public class CardDropMotionTests
    {
        private Lifetime _lifetime;
        private FakeUpdater _updater;
        private FakeCardTransform _transform;
        private FakeCardRenderer _renderer;
        private FakeCardDropShadow _shadow;
        private TestDropOptions _options;

        [SetUp]
        public void SetUp()
        {
            _lifetime = new Lifetime();
            _updater = new FakeUpdater();
            _transform = new FakeCardTransform { Position = new Vector2(0f, -6f), Scale = Vector2.one };
            _renderer = new FakeCardRenderer();
            _shadow = new FakeCardDropShadow();
            _options = new TestDropOptions();
        }

        [TearDown]
        public void TearDown()
        {
            _lifetime.Terminate();
        }

        [Test]
        public void Play_RunsAnticipationArcSlamAndSettle_WithSingleImpact()
        {
            var slot = new CardDropSlot(new Vector2(0f, 1f), 105);
            var impacts = 0;

            var task = CardDropMotion.Play(
                _updater,
                _lifetime,
                _transform,
                _renderer,
                _shadow,
                slot,
                -2f,
                _options,
                null,
                () => impacts++);

            Assert.AreEqual(CardSorting.OverlayLayer, _renderer.SortingLayer);
            Assert.AreEqual(105, _renderer.SortingOrder);

            // Anticipation beat (t ~ 0.06)
            _updater.Step(0.037f);
            Assert.Less(_transform.Position.y, -6f, "Anticipation should pull back before launch");
            Assert.AreEqual(0, impacts);
            Assert.IsTrue(_shadow.Visible);

            // Arc apex (t ~ 0.45)
            _updater.Step(0.242f);
            Assert.Greater(_transform.Scale.x, 1.1f, "Card should scale up during arc");
            Assert.Less(_shadow.Position.y, _transform.Position.y - 0.5f, "Shadow should offset below card at height");
            Assert.AreEqual(0, impacts);

            // Impact moment (t ~ 0.70)
            _updater.Step(0.155f);
            Assert.AreEqual(1, impacts, "Impact callback must fire once at slam");
            Assert.Greater(_transform.Scale.x, 1.01f, "Squash X should widen on impact");
            Assert.Less(_transform.Scale.y, 0.99f, "Squash Y should compress on impact");

            // Complete settle (t = 1.0)
            _updater.Step(0.25f);
            Assert.AreEqual(UniTaskStatus.Succeeded, task.Status);
            Assert.AreEqual(1, impacts, "Impact callback must still have fired only once");
            Assert.That(Vector2.Distance(_transform.Position, slot.Position), Is.LessThan(0.001f));
            Assert.That(Vector2.Distance(_transform.Scale, Vector2.one), Is.LessThan(0.001f));
            Assert.That(Mathf.DeltaAngle(_transform.Rotation, -2f), Is.LessThan(0.01f));
            Assert.AreEqual(Color.white, _renderer.SpritesColor, "Impact flash must restore original sprite color");
        }

        private sealed class FakeUpdater : IUpdater
        {
            private readonly List<IUpdatable> _updatables = new();
            private readonly ViewableProperty<float> _speed = new(1f);

            public IViewableProperty<float> Speed => _speed;

            public void SetSpeed(float speed) => _speed.Set(speed);
            public void Pause() => _speed.Set(0f);
            public void Continue() => _speed.Set(1f);

            public void Add(IReadOnlyLifetime lifetime, IUpdatable updatable)
            {
                _updatables.Add(updatable);
                lifetime.Listen(() => _updatables.Remove(updatable));
            }

            public void Add(IReadOnlyLifetime lifetime, IPreUpdatable updatable) { }
            public void Add(IReadOnlyLifetime lifetime, IPostUpdatable updatable) { }
            public void Add(IReadOnlyLifetime lifetime, ILateUpdatable updatable) { }
            public void Add(IReadOnlyLifetime lifetime, IFixedUpdatable updatable) { }
            public void Add(IReadOnlyLifetime lifetime, IPreFixedUpdatable updatable) { }
            public void Add(IReadOnlyLifetime lifetime, IPostFixedUpdatable updatable) { }
            public void Add(IReadOnlyLifetime lifetime, IGizmosUpdatable updatable) { }

            public void Step(float delta)
            {
                foreach (var updatable in _updatables.ToArray())
                    updatable.OnUpdate(delta);
            }
        }

        private sealed class FakeCardTransform : ICardTransform
        {
            public Vector2 Position { get; set; }
            public Vector2 Scale { get; set; } = Vector2.one;
            public float HandForce { get; private set; }
            public float Rotation { get; private set; }

            public void SetPosition(Vector2 position) => Position = position;
            public void SetScale(Vector2 scale) => Scale = scale;
            public void SetRotation(float angle) => Rotation = angle;
            public void SetHandForce(float force) => HandForce = force;
        }

        private sealed class FakeCardRenderer : ICardRenderer
        {
            public string SortingLayer { get; private set; }
            public int SortingOrder { get; private set; }
            public Color SpritesColor { get; private set; } = Color.white;
            public Color NameTextColor { get; private set; } = Color.white;
            public Color DescriptionTextColor { get; private set; } = Color.white;

            public void SetSortingLayer(string layer) => SortingLayer = layer;
            public void SetSortingOrder(int order) => SortingOrder = order;
            public void SetAllColor(Color color) => SpritesColor = color;
            public void SetNameTextColor(Color color) => NameTextColor = color;
            public void SetDescriptionTextColor(Color color) => DescriptionTextColor = color;

            public void OverrideColors(Color sprites, Color name, Color description)
            {
                SpritesColor = sprites;
                NameTextColor = name;
                DescriptionTextColor = description;
            }
        }

        private sealed class FakeCardDropShadow : ICardDropShadow
        {
            public bool Visible { get; private set; }
            public Vector2 Position { get; private set; }

            public void Set(Vector2 position, float rotation, Vector2 scale, float alpha)
            {
                Visible = true;
                Position = position;
            }

            public void Hide() => Visible = false;
        }

        private sealed class TestDropOptions : ICardDropOptions
        {
            public float Time => 0.62f;
            public float AnticipationEnd => 0.12f;
            public float ArcEnd => 0.56f;
            public float SlamEnd => 0.68f;
            public float SettleEnd => 0.86f;
            public float AnticipationOffset => 0.42f;
            public float AnticipationAngle => -7f;
            public float LiftHeight => 1.15f;
            public float ArcSideOffset => 1.6f;
            public float PeakScale => 1.3f;
            public float BankAngle => 10f;
            public Vector2 LandAngleRange => new(-3f, -1f);
            public Vector2 SquashScale => new(1.14f, 0.90f);
            public Vector2 RestShadowOffset => new(0.17f, -0.25f);
            public Vector2 PeakShadowOffset => new(0.92f, -1.60f);
            public float ShakeTime => 0.09f;
            public float ShakeIntensity => 0.11f;
            public Color ImpactFlashColor => Color.white;
            public CardSlamDustView SlamDustPrefab => null;
        }
    }
}
