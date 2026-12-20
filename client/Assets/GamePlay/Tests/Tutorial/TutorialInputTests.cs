using GamePlay.Boards;
using GamePlay.Tutorial;
using Internal;
using NUnit.Framework;
using UnityEngine;

namespace GamePlay.Tests
{
    public sealed class TutorialInputTests
    {
        private TutorialGestures _gestures;
        private Lifetime _lifetime;
        private IBoardCell _first;
        private IBoardCell _second;
        private IBoardCell _opened;
        private IBoardCell _flagged;
        private int _flags;
        private int _opens;

        [SetUp]
        public void SetUp()
        {
            var board = FakeBoard.Match(Vector2.zero);
            _first = board.Cell(4, 4);
            _second = board.Cell(3, 7);
            _gestures = new TutorialGestures();
            _lifetime = new Lifetime();
            _opens = _flags = 0;
            _gestures.Open.AdviseTrue(_lifetime, () => {
                _opened = _gestures.Selected.Value;
                _opens++;
            });
            _gestures.Flag.AdviseTrue(_lifetime, () => {
                _flagged = _gestures.Selected.Value;
                _flags++;
            });
        }

        [TearDown]
        public void TearDown()
        {
            _lifetime.Terminate();
        }

        [Test]
        public void MousePressUsesCurrentCellBeforeNotifyingActions()
        {
            _gestures.Mouse(_second, false, false);
            _gestures.Mouse(_first, true, false);
            _gestures.Mouse(_second, false, true);
            Assert.That(_opened, Is.SameAs(_first));
            Assert.That(_flagged, Is.SameAs(_second));
        }

        [Test]
        public void TapOpensOnRelease()
        {
            _gestures.Touch(_first, TouchPhase.Began, 0);
            Assert.That(_opens, Is.Zero);
            _gestures.Touch(_first, TouchPhase.Ended, 0.1f);
            Assert.That(_opens, Is.EqualTo(1));
            Assert.That(_opened, Is.SameAs(_first));
            Assert.That(_flags, Is.Zero);
        }

        [Test]
        public void HoldingFlagsOnceWithoutOpeningOnRelease()
        {
            _gestures.Touch(_second, TouchPhase.Began, 0);
            _gestures.Touch(_second, TouchPhase.Stationary, 0.6f);
            _gestures.Touch(_second, TouchPhase.Stationary, 0.8f);
            _gestures.Touch(_second, TouchPhase.Ended, 1f);
            Assert.That(_flags, Is.EqualTo(1));
            Assert.That(_flagged, Is.SameAs(_second));
            Assert.That(_opens, Is.Zero);
        }

        [Test]
        public void CancelOrMovingAcrossCellsDoesNotAct()
        {
            _gestures.Touch(_first, TouchPhase.Began, 0);
            _gestures.Touch(_first, TouchPhase.Canceled, 1f);
            _gestures.Touch(_first, TouchPhase.Began, 2f);
            _gestures.Touch(_second, TouchPhase.Moved, 2.2f);
            _gestures.Touch(_first, TouchPhase.Ended, 3f);
            Assert.That(_flags, Is.Zero);
            Assert.That(_opens, Is.Zero);
        }

        [TestCase(TouchPhase.Canceled)]
        [TestCase(TouchPhase.Ended)]
        public void CardDragKeepsPressAndNeverOpensOrFlagsTheTarget(TouchPhase release)
        {
            _gestures.Touch(null, TouchPhase.Began, 0);
            Assert.That(_gestures.Open.Value, Is.True);
            _gestures.Touch(_first, TouchPhase.Moved, 1f);
            Assert.That(_gestures.Open.Value, Is.True);
            _gestures.Touch(_first, release, 2f);
            Assert.That(_gestures.Open.Value, Is.False);
            Assert.That(_gestures.Selected.Value, Is.SameAs(release == TouchPhase.Canceled ? null : _first));
            Assert.That(_opens, Is.EqualTo(1));
            Assert.That(_opened, Is.Null);
            Assert.That(_flags, Is.Zero);
        }
    }
}
