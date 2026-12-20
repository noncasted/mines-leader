using Global.Audio;
using Internal;

namespace GamePlay.Cards
{
    public sealed class BloodhoundFeedback : IBloodhoundFeedback
    {
        public BloodhoundFeedback(IAudioPlayer audio)
        {
            _audio = audio;
        }

        private readonly IAudioPlayer _audio;

        public void Detonate() => _audio.PlayRandomFromGroup(GamePlayAudio.GameMineNormal);
    }
}
