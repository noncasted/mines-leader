using GamePlay.Boards;
using Internal;
using UnityEngine;

namespace GamePlay.Tutorial
{
    // Resolve the cell before publishing the gesture, including the first tap after the pointer moved.
    public sealed class TutorialGestures
    {
        private const float HoldSeconds = 0.45f;
        private readonly ViewableProperty<bool> _flag = new();
        private readonly ViewableProperty<bool> _open = new();
        private readonly ViewableProperty<IBoardCell> _selected = new();
        private IBoardCell _pressedCell;
        private float _pressedAt;

        public IViewableProperty<bool> Flag => _flag;
        public IViewableProperty<bool> Open => _open;
        public IViewableProperty<IBoardCell> Selected => _selected;

        public void Mouse(IBoardCell cell, bool open, bool flag)
        {
            _selected.Set(cell);
            _flag.Set(flag);
            _open.Set(open);
        }

        public void Touch(IBoardCell cell, TouchPhase phase, float time)
        {
            _selected.Set(phase == TouchPhase.Canceled ? null : cell);
            _flag.Set(false);

            if (phase == TouchPhase.Began)
            {
                _pressedCell = cell;
                _pressedAt = time;
                // Cards use the regular press-and-drag gesture from the hand.
                _open.Set(cell == null);
                return;
            }

            if (phase == TouchPhase.Canceled)
            {
                _pressedCell = null;
                _open.Set(false);
                return;
            }

            if (cell != _pressedCell)
                _pressedCell = null;

            if (_pressedCell != null && time - _pressedAt >= HoldSeconds)
            {
                _flag.Set(true);
                _pressedCell = null;
            }

            if (phase == TouchPhase.Ended)
            {
                _open.Set(_pressedCell != null);
                _pressedCell = null;
            }
        }
    }
}
