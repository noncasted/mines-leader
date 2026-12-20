using System.Linq;
using Cysharp.Threading.Tasks;
using GamePlay.Cards;
using GamePlay.Loop;
using Global.Audio;
using Internal;
using Shared;

namespace GamePlay.Services
{
    public class CardActionSnapshotHandler : ISnapshotHandler<PlayerSnapshotRecord.CardUse>
    {
        public CardActionSnapshotHandler(
            IReadOnlyLifetime lifetime,
            IGameContext gameContext,
            IAudioPlayer audioPlayer,
            ICardActionSyncDispatcher actionSync,
            ILog<CardActionSnapshotHandler> log)
        {
            _log = log;
            _lifetime = lifetime;
            _gameContext = gameContext;
            _audioPlayer = audioPlayer;
            _actionSync = actionSync;
        }

        private readonly ILog _log;
        private readonly IReadOnlyLifetime _lifetime;
        private readonly IGameContext _gameContext;
        private readonly IAudioPlayer _audioPlayer;
        private readonly ICardActionSyncDispatcher _actionSync;

        public UniTask Handle(PlayerSnapshotRecord.CardUse record)
        {
            var player = _gameContext.GetPlayer(record.PlayerId);
            var card = player.Hand.Entries.First(t => t.Id == record.CardId)!;

            _log.Debug("Handling card action snapshot for player {PlayerId}, card {CardId}, data {Data}",
                record.PlayerId, record.CardId, record.Data);

            card.Hand.Remove(card);
            _audioPlayer.PlayRandomFromGroup(GamePlayAudio.GameCardUse);

            return CardUsePlayback.Play(_lifetime, record, card, player.Table, _actionSync);
        }
    }
}
