using GamePlay.Boards;
using GamePlay.Loop;
using GamePlay.Services;
using Global.Cameras;
using Internal;
using UnityEngine;

namespace GamePlay.Tutorial
{
    public sealed class TutorialInput : IGameInput, ICellsSelection, IPreUpdatable
    {
        public TutorialInput(IUpdater updater, ICameraUtils camera, IGameContext context)
        {
            _updater = updater;
            _camera = camera;
            _context = context;
        }

        private readonly IUpdater _updater;
        private readonly ICameraUtils _camera;
        private readonly IGameContext _context;
        private readonly TutorialGestures _gestures = new();
        private int? _finger;

        public IViewableProperty<bool> Flag => _gestures.Flag;
        public IViewableProperty<bool> Open => _gestures.Open;
        public IViewableProperty<IBoardCell> Selected => _gestures.Selected;
        public IViewableDelegate Cheats { get; } = new ViewableDelegate();
        public Vector2 World { get; private set; }
        public Vector2 Screen { get; private set; }

        public void Start(IReadOnlyLifetime lifetime)
        {
            _updater.Add(lifetime, this);
        }

        public void OnPreUpdate(float delta)
        {
            if (Input.touchCount > 0)
            {
                UpdateTouch();
                return;
            }

            _finger = null;
            _gestures.Mouse(Point(Input.mousePosition), Input.GetMouseButton(0), Input.GetMouseButton(1));
        }

        private void UpdateTouch()
        {
            for (var index = 0; index < Input.touchCount; index++)
            {
                var touch = Input.GetTouch(index);
                if (_finger == null && touch.phase == TouchPhase.Began)
                    _finger = touch.fingerId;

                if (_finger != touch.fingerId)
                    continue;

                _gestures.Touch(Point(touch.position), touch.phase, Time.unscaledTime);

                if (touch.phase is TouchPhase.Ended or TouchPhase.Canceled)
                    _finger = null;

                return;
            }
        }

        private IBoardCell Point(Vector2 screen)
        {
            Screen = screen;
            World = _camera.ScreenToWorld(screen);

            if (_context.Self.Board.TryGetCellAt(World, out var cell))
                return cell;

            if (_context.Other != null && _context.Other.Board.IsGenerated.Value &&
                _context.Other.Board.TryGetCellAt(World, out cell))
                return cell;

            return null;
        }
    }
}
