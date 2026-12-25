using GamePlay.Players;
using GamePlay.Services;
using GamePlay.UI;
using Global.Cameras;
using Global.UI;

namespace GamePlay.Tutorial
{
    public sealed class TutorialOverlay
    {
        public TutorialOverlay(
            IGameCamera camera,
            IGlobalCamera globalCamera,
            ILoadingScreen loading,
            PlayersOverlayUIBindings players,
            RoundOverlayUIBindings round,
            RemotePlayerView remote)
        {
            _camera = camera;
            _globalCamera = globalCamera;
            _loading = loading;
            _players = players;
            _round = round;
            _remote = remote;
        }

        private readonly IGameCamera _camera;
        private readonly IGlobalCamera _globalCamera;
        private readonly ILoadingScreen _loading;
        private readonly PlayersOverlayUIBindings _players;
        private readonly RoundOverlayUIBindings _round;
        private readonly RemotePlayerView _remote;

        public void Show()
        {
            _players.Canvas.worldCamera = _camera.Camera;
            _players.Opponent.GameObject.SetActive(false);
            _players.GameObject.SetActive(true);

            _round.Canvas.worldCamera = _camera.Camera;
            _round.Center.GameObject.SetActive(false);
            _round.PauseButton.GameObject.SetActive(false);
            _round.Card.Image.enabled = false;
            _round.GameObject.SetActive(true);

            _camera.Enable();

            // Both the lesson and the board live in world space. Keep the full authored width on narrow screens.
            var camera = _camera.Camera;
            var resolution = _players.CanvasScaler.referenceResolution;
            var referenceAspect = resolution.x / resolution.y;
            if (camera.aspect < referenceAspect)
                camera.orthographicSize *= referenceAspect / camera.aspect;

            _globalCamera.Disable();
            _loading.Hide();
        }

        public void ShowOpponent()
        {
            _remote.gameObject.SetActive(true);
            _players.Opponent.GameObject.SetActive(true);
            _round.Center.GameObject.SetActive(true);
        }
    }
}
