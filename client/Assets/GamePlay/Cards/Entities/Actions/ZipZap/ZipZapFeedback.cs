using GamePlay.Services;
using Global.Audio;
using Internal;

namespace GamePlay.Cards
{
    public sealed class ZipZapFeedback : IZipZapFeedback
    {
        public ZipZapFeedback(IAudioPlayer audio, IGameCamera camera)
        {
            _audio = audio;
            _camera = camera;
        }

        private readonly IAudioPlayer _audio;
        private readonly IGameCamera _camera;

        public void Impact() => _audio.PlayRandomFromGroup(GamePlayAudio.GameMineElectric);
        public void Discharge() => _camera.BaseShake();
    }
}
